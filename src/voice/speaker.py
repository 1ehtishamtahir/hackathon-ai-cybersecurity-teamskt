"""
speaker.py — Voice output module for AI Cybersecurity Guardian.

Converts text responses and alerts into spoken audio via TTS.
Delegates to voice_output.speak_response which handles ElevenLabs/gTTS.
"""

from voice_output import speak_response


class VoiceSpeaker:
    """
    Converts text to speech and plays or saves the resulting audio.
    """

    def __init__(self, language: str = "en"):
        """
        :param language: Language code — "en" (English) or "ur" (Urdu)
        """
        self.language = language

    def speak(self, text: str) -> str:
        """
        Generates an audio file from the given text.

        :param text: Text to synthesize
        :return: Path to the generated MP3 file, or "" on failure
        """
        return speak_response(text, language=self.language)


def say(text: str, language: str = "en") -> str:
    """Convenience function: convert text to speech and return audio file path."""
    speaker = VoiceSpeaker(language=language)
    return speaker.speak(text)
