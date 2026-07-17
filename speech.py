"""
speech.py
---------
Handles everything related to VOICE:
 1. Text-to-Speech (TTS)  -> Jarvis speaking back to the user (pyttsx3 = 100% offline & free)
 2. Speech-to-Text (STT)  -> Listening to the microphone and turning speech into text
                             (SpeechRecognition library, using Google's FREE web recognizer,
                              which does not need any paid API key)

Both are wrapped in classes so gui.py / main.py can use them very easily.
"""

import speech_recognition as sr
import pyttsx3
from utils import log
import config


class TextToSpeech:
    """Wrapper around pyttsx3 so speaking is a single easy function call."""

    def __init__(self):
        # Initialize the offline TTS engine once (re-creating it every time is slow)
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", config.VOICE_RATE)
        self.engine.setProperty("volume", config.VOICE_VOLUME)

        # Try to select a specific system voice (falls back silently if not available)
        voices = self.engine.getProperty("voices")
        if voices and len(voices) > config.VOICE_INDEX:
            self.engine.setProperty("voice", voices[config.VOICE_INDEX].id)

    def speak(self, text: str):
        """Speak the given text out loud AND print it to the console."""
        if not text:
            return
        log(f"JARVIS SAYS: {text}")
        self.engine.say(text)
        self.engine.runAndWait()


class SpeechListener:
    """Wrapper around SpeechRecognition for listening to the microphone."""

    def __init__(self):
        self.recognizer = sr.Recognizer()

        # config.MIC_DEVICE_INDEX = None -> uses the system default microphone.
        # Set it to a specific number in config.py if Jarvis picks the wrong mic.
        self.microphone = sr.Microphone(device_index=config.MIC_DEVICE_INDEX)

        # Reduce false triggers from background noise
        self.recognizer.energy_threshold = config.ENERGY_THRESHOLD
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8

        # Print all available microphones once at startup - helpful for debugging
        # if Jarvis isn't picking up your voice (check the terminal output).
        try:
            mic_list = sr.Microphone.list_microphone_names()
            log(f"Available microphones: {list(enumerate(mic_list))}")
        except Exception as error:
            log(f"Could not list microphones: {error}")

        # Calibrate microphone for ambient (background) noise once at startup
        try:
            with self.microphone as source:
                log("Calibrating microphone for ambient noise... please stay quiet for 1 second.")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                log(f"Calibration done. Energy threshold set to: {self.recognizer.energy_threshold}")
        except Exception as error:
            log(f"Microphone calibration warning: {error}")

    def listen_once(self, timeout=5, phrase_time_limit=8):
        """
        Listens to the microphone ONE time and converts speech to text.
        Returns:
            - lowercase recognized text (string) on success
            - "" (empty string) if nothing was understood or on timeout/error
        """
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source, timeout=timeout, phrase_time_limit=phrase_time_limit
                )

            # Uses Google's free web speech API through the SpeechRecognition library.
            # This does NOT require any API key or payment.
            text = self.recognizer.recognize_google(audio)
            log(f"USER SAID: {text}")
            return text.lower()

        except sr.WaitTimeoutError:
            # No speech detected within the timeout window - this is normal, not an error
            return ""
        except sr.UnknownValueError:
            # Speech was detected but could not be understood
            return ""
        except sr.RequestError as error:
            log(f"Speech recognition service error (check internet): {error}")
            return ""
        except Exception as error:
            log(f"Unexpected listening error: {error}")
            return ""
