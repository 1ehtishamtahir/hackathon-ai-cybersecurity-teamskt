"""
listener.py — Voice input module for AI Cybersecurity Guardian.

Captures microphone audio and transcribes spoken commands via SpeechRecognition.
"""

import speech_recognition as sr


class VoiceListener:
    """
    Captures audio from the microphone and transcribes it using
    Google Speech Recognition (free tier).
    """

    def __init__(self, language: str = "en-US", timeout: int = 5, phrase_limit: int = 15):
        """
        :param language: BCP-47 language code (e.g. "en-US", "ur-PK")
        :param timeout: Seconds to wait for speech before giving up
        :param phrase_limit: Max seconds to record per phrase
        """
        self.language = language
        self.timeout = timeout
        self.phrase_limit = phrase_limit
        self.recognizer = sr.Recognizer()

    def listen(self) -> str:
        """
        Listens for a spoken phrase and returns the transcription.

        :return: Transcribed text string, or "" on failure
        """
        with sr.Microphone() as source:
            print("Adjusting for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("Listening... (speak now)")
            try:
                audio = self.recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=self.phrase_limit
                )
            except sr.WaitTimeoutError:
                print("No speech detected within timeout.")
                return ""

        try:
            text = self.recognizer.recognize_google(audio, language=self.language)
            return text.strip()
        except sr.UnknownValueError:
            print("Speech recognition could not understand audio.")
            return ""
        except sr.RequestError as e:
            print(f"Speech recognition service error: {e}")
            return ""


def listen_once(language: str = "en-US") -> str:
    """Convenience function: record one phrase and return the transcription."""
    listener = VoiceListener(language=language)
    return listener.listen()
