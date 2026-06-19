"""
voice_output.py — Spoken response generator module.

Converts structured text responses (English/Urdu) into spoken MP3 files.
Primary: ElevenLabs API (high-quality). Fallback: Google Text-to-Speech (gTTS).
"""

import os
import requests
from gtts import gTTS
from dotenv import load_dotenv

load_dotenv()

# ElevenLabs config
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = "EXAVITQu4vr4xnSDxMaL"  # "Bella" — natural English voice


def speak_response(text: str, language: str = "en") -> str:
    """
    Converts a text string into a spoken audio MP3 file.

    Primary: ElevenLabs text-to-speech (English only, requires ELEVENLABS_API_KEY).
    Fallback: gTTS (supports Urdu and English).

    :param text: The text to be converted to speech
    :param language: Language code, e.g. "en" (English) or "ur" (Urdu)
    :return: Path to the generated MP3 file, or "" on failure
    """
    output_dir = "outputs/reports"
    output_file = os.path.join(output_dir, "output_audio.mp3")

    try:
        os.makedirs(output_dir, exist_ok=True)
    except Exception as e:
        print(f"Error creating output directory: {e}")
        return ""

    # Primary: ElevenLabs (English only)
    if ELEVENLABS_API_KEY and language.lower() == "en":
        try:
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
            headers = {
                "xi-api-key": ELEVENLABS_API_KEY,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg"
            }
            payload = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75
                }
            }
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            if response.status_code == 200:
                with open(output_file, "wb") as f:
                    f.write(response.content)
                return output_file
            else:
                print(f"ElevenLabs TTS returned status {response.status_code}. Falling back to gTTS.")
        except Exception as e:
            print(f"ElevenLabs TTS failed: {e}. Falling back to gTTS.")

    # Fallback: gTTS
    try:
        lang_code = "ur" if language.lower() == "ur" else "en"
        tts = gTTS(text=text, lang=lang_code, slow=False)
        tts.save(output_file)
        return output_file
    except Exception as e:
        print(f"Error generating spoken audio response via gTTS: {e}")
        return ""


if __name__ == "__main__":
    test_text = "Verification complete. Security system online."
    print(f"Testing TTS output for text: '{test_text}'")
    file_path = speak_response(test_text, language="en")
    print(f"Saved audio file to: {file_path}")
