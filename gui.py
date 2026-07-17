"""
gui.py
------
The visual interface for Jarvis - an Iron-Man style animated "arc reactor"
HUD (heads-up display) built with plain tkinter Canvas (for the animation)
combined with customtkinter (for the modern dark chat panel and buttons).

Everything here is 100% free/offline graphics - no image files, no paid
assets. All rings, glows, and text are drawn live with Canvas shapes.

Features:
 - Animated rotating rings ("arc reactor") that pulse while Jarvis listens/speaks
 - Black + cyan/blue "hacker" theme with a faint scanning grid background
 - Glowing "J A R V I S" title
 - Scrollable chat history panel
 - Start / Stop listening button (also: click the reactor core itself)

The actual voice listening happens on a BACKGROUND THREAD so the window
and its animation never freeze. Thread-safe communication with the GUI
is done through a queue.Queue, polled every 100ms via `.after()`.
"""

import math
import queue
import threading
import time

import customtkinter as ctk
import tkinter as tk

import config
from utils import session, log
from speech import TextToSpeech, SpeechListener
from commands import process_command

# Use the dark theme as our base look
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class JarvisGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        # ---------------- Window setup ----------------
        self.title(config.APP_TITLE)
        self.geometry(f"{config.APP_WIDTH}x{config.APP_HEIGHT}")
        self.configure(fg_color=config.COLOR_BG)
        self.minsize(820, 600)

        # ---------------- Engine setup ----------------
        self.tts = TextToSpeech()
        self.listener = SpeechListener()

        # Thread-safe queue: background thread -> GUI messages
        self.message_queue = queue.Queue()

        # Controls whether the background listening loop keeps running
        self.listening_active = threading.Event()
        self.worker_thread = None

        # Animation state
        self.hud_angle = 0.0          # current rotation angle of the rings
        self.pulse_t = 0.0            # timer used for the pulsing core effect
        self.current_state = "idle"   # idle | listening | speaking
        self.status_color = config.COLOR_MIC_IDLE

        self._build_layout()
        self._animate_hud()  # kick off the animation loop (runs forever on main thread)

        # Start polling the queue for messages from the background thread
        self.after(100, self._process_queue)

        # Greet the user once the window opens
        self._add_chat_message("JARVIS", "Systems online. Click START to begin voice interface.")

    # =========================================================
    # LAYOUT
    # =========================================================
    def _build_layout(self):
        """Builds the HUD canvas (animated reactor) + chat panel + controls."""

        # ---- Canvas: full-window animated background + reactor ----
        self.canvas = tk.Canvas(
            self, bg=config.COLOR_BG, highlightthickness=0, bd=0
        )
        self.canvas.pack(side="top", fill="both", expand=True)

        # Redraw the static grid whenever the window is resized
        self.canvas.bind("<Configure>", self._on_resize)

        # Clicking the reactor core also toggles listening (fun + functional)
        self.canvas.tag_bind("core_click_zone", "<Button-1>", lambda e: self.toggle_listening())

        # ---- Chat panel (overlaid near the bottom of the canvas) ----
        self.chat_frame = ctk.CTkFrame(
            self.canvas,
            fg_color=config.COLOR_PANEL,
            border_width=1,
            border_color=config.COLOR_ACCENT_DARK,
            corner_radius=14,
        )

        self.chat_box = ctk.CTkTextbox(
            self.chat_frame,
            fg_color="transparent",
            text_color=config.COLOR_TEXT,
            font=ctk.CTkFont(family="Consolas", size=12),
            corner_radius=0,
            wrap="word",
        )
        self.chat_box.pack(fill="both", expand=True, padx=10, pady=10)
        self.chat_box.configure(state="disabled")

        # ---- Control bar: status text + Start/Stop button ----
        self.control_frame = ctk.CTkFrame(self.canvas, fg_color="transparent")

        self.status_label = ctk.CTkLabel(
            self.control_frame,
            text="● SYSTEM IDLE",
            font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
            text_color=config.COLOR_MIC_IDLE,
        )
        self.status_label.pack(side="left", padx=(0, 20))

        self.toggle_button = ctk.CTkButton(
            self.control_frame,
            text="▶  START",
            width=160,
            height=38,
            corner_radius=19,
            fg_color=config.COLOR_ACCENT,
            hover_color=config.COLOR_ACCENT_DARK,
            text_color="#00121a",
            font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
            command=self.toggle_listening,
        )
        self.toggle_button.pack(side="left")

        # Place the overlay widgets on the canvas using actual pixel coordinates.
        # (canvas.create_window does NOT support relwidth/relheight like place() does,
        # so we compute pixel positions ourselves and update them on every resize.)
        self.chat_window_id = self.canvas.create_window(
            0, 0, window=self.chat_frame, anchor="n", tags="chat_window"
        )
        self.control_window_id = self.canvas.create_window(
            0, 0, window=self.control_frame, anchor="s", tags="control_window"
        )

        # Position everything correctly now that the widgets exist
        self.after(50, self._reposition_overlays)

    def _reposition_overlays(self):
        """Recomputes pixel positions/sizes for the chat panel and control bar."""
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            self.after(50, self._reposition_overlays)
            return

        chat_w, chat_h = int(w * 0.86), int(h * 0.30)
        self.canvas.coords(self.chat_window_id, w / 2, h * 0.72)
        self.canvas.itemconfig(self.chat_window_id, width=chat_w, height=chat_h)

        self.canvas.coords(self.control_window_id, w / 2, h * 0.97)

    def _on_resize(self, event):
        """Redraw the static background grid and reposition overlays to fit the new window size."""
        self._draw_grid()
        self._reposition_overlays()

    # =========================================================
    # HUD DRAWING HELPERS
    # =========================================================
    def _draw_grid(self):
        """Draws a faint 'hacker' grid across the background (static, low cost)."""
        self.canvas.delete("grid")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            return
        step = 40
        for x in range(0, w, step):
            self.canvas.create_line(x, 0, x, h, fill=config.COLOR_GRID, tags="grid")
        for y in range(0, h, step):
            self.canvas.create_line(0, y, w, y, fill=config.COLOR_GRID, tags="grid")
        # Push the grid behind everything else
        self.canvas.tag_lower("grid")

    def _draw_reactor(self):
        """Draws the animated rotating 'arc reactor' rings + glowing core + title."""
        self.canvas.delete("reactor")

        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            return

        cx, cy = w / 2, h * 0.34   # center of the reactor (upper-middle area)
        base_radius = min(w, h) * 0.20

        # --- Outer decorative ring with tick marks (slow rotation) ---
        outer_r = base_radius * 1.55
        self.canvas.create_oval(
            cx - outer_r, cy - outer_r, cx + outer_r, cy + outer_r,
            outline=config.COLOR_ACCENT_DARK, width=1, tags="reactor"
        )
        tick_count = 36
        for i in range(tick_count):
            angle = math.radians(i * (360 / tick_count) + self.hud_angle * 0.3)
            inner = outer_r - (10 if i % 3 == 0 else 5)
            x1, y1 = cx + inner * math.cos(angle), cy + inner * math.sin(angle)
            x2, y2 = cx + outer_r * math.cos(angle), cy + outer_r * math.sin(angle)
            self.canvas.create_line(x1, y1, x2, y2, fill=config.COLOR_ACCENT_DARK, tags="reactor")

        # --- Rotating colored arcs (multiple rings, different speeds/directions) ---
        ring_specs = [
            (base_radius * 1.30, 110, 1.0, config.HUD_RING_COLORS[0]),
            (base_radius * 1.05, 160, -1.6, config.HUD_RING_COLORS[1]),
            (base_radius * 0.85, 70, 2.2, config.HUD_RING_COLORS[2]),
        ]
        for radius, extent, speed, color in ring_specs:
            start_angle = (self.hud_angle * speed) % 360
            self.canvas.create_arc(
                cx - radius, cy - radius, cx + radius, cy + radius,
                start=start_angle, extent=extent,
                style="arc", outline=color, width=3, tags="reactor"
            )

        # --- Pulsing glowing core (color reflects current status) ---
        pulse = (math.sin(self.pulse_t) + 1) / 2  # 0..1 smooth pulse
        core_r = base_radius * 0.42 + (base_radius * 0.06 * pulse)

        # Soft glow effect = a few translucent-looking rings drawn behind the solid core
        for i, glow_r in enumerate([core_r * 1.6, core_r * 1.3]):
            self.canvas.create_oval(
                cx - glow_r, cy - glow_r, cx + glow_r, cy + glow_r,
                outline=self.status_color, width=1, tags="reactor"
            )

        core = self.canvas.create_oval(
            cx - core_r, cy - core_r, cx + core_r, cy + core_r,
            fill=self.status_color, outline=config.COLOR_TEXT, width=1,
            tags=("reactor", "core_click_zone")
        )
        # Mic icon in the center of the core
        self.canvas.create_text(
            cx, cy, text="🎤", font=("Segoe UI Emoji", int(core_r * 0.7)),
            fill="#00121a", tags=("reactor", "core_click_zone")
        )

        # --- Glowing title "J A R V I S" below the reactor ---
        title_y = cy + outer_r + 34
        title_text = "  ".join(list("JARVIS"))
        # Faint glow layers behind the main text
        for offset, alpha_color in [(2, config.COLOR_ACCENT_DARK), (1, config.COLOR_ACCENT_DARK)]:
            self.canvas.create_text(
                cx + offset, title_y + offset, text=title_text,
                font=("Consolas", 26, "bold"), fill=alpha_color, tags="reactor"
            )
        self.canvas.create_text(
            cx, title_y, text=title_text,
            font=("Consolas", 26, "bold"), fill=config.COLOR_ACCENT, tags="reactor"
        )

        # Small subtitle under the title
        self.canvas.create_text(
            cx, title_y + 26, text=f"AI DESKTOP ASSISTANT  •  {self._state_label()}",
            font=("Consolas", 11), fill=config.COLOR_SUBTEXT, tags="reactor"
        )

        self.canvas.tag_raise("reactor")
        self.canvas.tag_raise("chat_window")
        self.canvas.tag_raise("control_window")

    def _state_label(self) -> str:
        return {
            "idle": "STANDBY",
            "listening": "LISTENING",
            "speaking": "SPEAKING",
        }.get(self.current_state, "STANDBY")

    def _animate_hud(self):
        """Called repeatedly (every HUD_FPS_MS) to advance and redraw the animation."""
        self.hud_angle = (self.hud_angle + 2.2) % 360
        # Pulse speed depends on state: faster pulse while listening/speaking
        pulse_speed = 0.25 if self.current_state == "idle" else 0.55
        self.pulse_t += pulse_speed

        self._draw_reactor()
        self.after(config.HUD_FPS_MS, self._animate_hud)

    # =========================================================
    # CHAT HELPERS
    # =========================================================
    def _add_chat_message(self, sender: str, message: str):
        """Adds a line to the chat history box. Safe to call only from the MAIN thread."""
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", f"{sender} > {message}\n\n")
        self.chat_box.see("end")  # auto-scroll to the latest message
        self.chat_box.configure(state="disabled")

    def _set_status(self, text: str, color: str, state: str):
        """Updates the status label and reactor glow color. Main thread only."""
        self.status_label.configure(text=text, text_color=color)
        self.status_color = color
        self.current_state = state

    # =========================================================
    # QUEUE PROCESSING (bridges background thread -> GUI thread)
    # =========================================================
    def _process_queue(self):
        """
        Runs every 100ms on the main thread.
        Reads any pending messages from the background thread and safely
        updates the GUI (tkinter widgets must only be touched from the main thread).
        """
        try:
            while True:
                kind, payload = self.message_queue.get_nowait()

                if kind == "chat":
                    sender, message = payload
                    self._add_chat_message(sender, message)
                elif kind == "status":
                    text, color, state = payload
                    self._set_status(text, color, state)

        except queue.Empty:
            pass

        self.after(100, self._process_queue)

    # =========================================================
    # START / STOP LISTENING
    # =========================================================
    def toggle_listening(self):
        """Called when the user clicks the reactor core or the Start/Stop button."""
        if self.listening_active.is_set():
            self._stop_listening()
        else:
            self._start_listening()

    def _start_listening(self):
        self.listening_active.set()
        self.toggle_button.configure(text="■  STOP")
        self.message_queue.put(("status", ("● LISTENING", config.COLOR_MIC_LISTENING, "listening")))
        self.message_queue.put(("chat", ("JARVIS", "Voice interface active. Say 'Jarvis' to give a command.")))

        # Start the background thread that does the continuous listening loop
        self.worker_thread = threading.Thread(target=self._listening_loop, daemon=True)
        self.worker_thread.start()

    def _stop_listening(self):
        self.listening_active.clear()
        self.toggle_button.configure(text="▶  START")
        self.message_queue.put(("status", ("● SYSTEM IDLE", config.COLOR_MIC_IDLE, "idle")))
        self.message_queue.put(("chat", ("JARVIS", "Voice interface stopped.")))

    # =========================================================
    # BACKGROUND THREAD: continuous wake-word + command loop
    # =========================================================
    def _listening_loop(self):
        """
        Runs on a background thread FOREVER (while listening_active is set):
          1. Wait for the wake word "Jarvis".
          2. Once heard, listen for the actual command.
          3. Process the command and speak the response.
        """
        while self.listening_active.is_set():
            # Step 1: listen for the wake word (phrase_time_limit is generous so a full
            # sentence like "jarvis open notepad" can be captured in a single breath)
            heard_text = self.listener.listen_once(
                timeout=config.WAKE_WORD_TIMEOUT, phrase_time_limit=6
            )

            if not self.listening_active.is_set():
                break

            if config.WAKE_WORD in heard_text:
                self.message_queue.put(("status", ("● WAKE WORD DETECTED", config.COLOR_ACCENT, "listening")))
                self.message_queue.put(("chat", ("You", heard_text)))

                # If the user said the command in the same sentence as "jarvis", use the rest of it
                remainder = heard_text.replace(config.WAKE_WORD, "", 1).strip()

                if not remainder:
                    self._speak("Yes? I'm listening.")
                    self.message_queue.put(("status", ("● LISTENING FOR COMMAND", config.COLOR_MIC_LISTENING, "listening")))
                    remainder = self.listener.listen_once(
                        timeout=config.COMMAND_TIMEOUT, phrase_time_limit=config.PHRASE_TIME_LIMIT
                    )
                    if remainder:
                        self.message_queue.put(("chat", ("You", remainder)))

                if remainder:
                    self._handle_command(remainder)
                else:
                    self._speak("I didn't catch a command. Please try again.")
                    self.message_queue.put(("chat", ("JARVIS", "I didn't catch a command. Please try again.")))

                if self.listening_active.is_set():
                    self.message_queue.put(("status", ("● LISTENING", config.COLOR_MIC_LISTENING, "listening")))

            # Tiny sleep to avoid hammering the CPU in a tight loop
            time.sleep(0.1)

    def _speak(self, text: str):
        """Speaks text and briefly marks the HUD as 'speaking' for the pulse animation."""
        self.message_queue.put(("status", ("● SPEAKING", config.COLOR_ACCENT, "speaking")))
        self.tts.speak(text)
        if self.listening_active.is_set():
            self.message_queue.put(("status", ("● LISTENING", config.COLOR_MIC_LISTENING, "listening")))

    def _handle_command(self, command_text: str):
        """Processes a recognized command and speaks/displays the response."""
        response = process_command(command_text)

        if response == "__EXIT__":
            self.message_queue.put(("chat", ("JARVIS", "Goodbye! Stopping listening now.")))
            self._speak("Goodbye!")
            self.listening_active.clear()
            self.message_queue.put(("status", ("● SYSTEM IDLE", config.COLOR_MIC_IDLE, "idle")))
            return

        self.message_queue.put(("chat", ("JARVIS", response)))
        self._speak(response)