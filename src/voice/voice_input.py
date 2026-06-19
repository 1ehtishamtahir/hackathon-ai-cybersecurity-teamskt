"""
voice_input.py — Voice transcription module.

Provides audio transcription capabilities using Google Speech Recognition as primary provider,
with a fallback to Google Gemini's native audio-to-text translation capabilities.
"""

import os
import tempfile
from dotenv import load_dotenv
import speech_recognition as sr
from pydub import AudioSegment
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configure OpenAI API
api_key = os.getenv("OPENAI_API_KEY")


def transcribe_audio(audio_file_path: str, language: str = "ur") -> str:
    """
    Transcribes a given audio file into text.
    
    1. Converts audio to WAV using pydub if it isn't already WAV.
    2. Primary: Uses SpeechRecognition recognize_google.
    3. Fallback: Uses Google Gemini multimodal API.

    :param audio_file_path: Absolute or relative path to the input audio file
    :param language: Language code, e.g. "ur" (Urdu) or "en" (English)
    :return: Transcribed text string
    """
    # Map language codes
    lang_map = {
        "ur": "ur-PK",
        "en": "en-US"
    }
    lang_code = lang_map.get(language.lower(), language)
    
    temp_wav_path = None
    original_path_is_wav = audio_file_path.lower().endswith(".wav")

    # If the file is not WAV, convert it using pydub
    if not original_path_is_wav:
        try:
            # Create a temporary file to hold the converted wav
            temp_wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            temp_wav_path = temp_wav.name
            temp_wav.close()

            # Load original audio and export to WAV
            sound = AudioSegment.from_file(audio_file_path)
            sound.export(temp_wav_path, format="wav")
            active_audio_path = temp_wav_path
        except Exception as e:
            print(f"Error converting audio to WAV via pydub: {e}")
            # If conversion fails, attempt using original file directly in SpeechRecognition
            active_audio_path = audio_file_path
    else:
        active_audio_path = audio_file_path

    # Primary Path: SpeechRecognition
    r = sr.Recognizer()
    transcription = ""

    try:
        with sr.AudioFile(active_audio_path) as source:
            audio_data = r.record(source)
        
        # Call Google Speech Recognition
        transcription = r.recognize_google(audio_data, language=lang_code).strip()
        if transcription:
            # Clean up temp file if created
            if temp_wav_path and os.path.exists(temp_wav_path):
                os.remove(temp_wav_path)
            return transcription
            
    except (sr.UnknownValueError, sr.RequestError, Exception) as e:
        print(f"SpeechRecognition path failed or returned empty: {e}. Falling back to Gemini...")

    # Clean up temporary WAV path if it exists before fallback
    if temp_wav_path and os.path.exists(temp_wav_path):
        try:
            os.remove(temp_wav_path)
        except Exception:
            pass

    # Fallback Path: OpenAI Whisper
    if not api_key:
        print("OpenAI API key not configured, cannot run transcription fallback.")
        return ""

    try:
        client = OpenAI(api_key=api_key)
        with open(audio_file_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="ur" if language.lower() == "ur" else "en"
            )
        return transcription.text.strip()
        
    except Exception as openai_err:
        print(f"OpenAI transcription fallback failed: {openai_err}")
        return ""


if __name__ == "__main__":
    # Test script - expects a dummy or real audio file path
    # If no file exists, it will print a load error instead of crashing.
    import sys
    
    test_file = "test_audio.wav"
    if not os.path.exists(test_file):
        # Create a tiny mock wav file if possible, or print instruction
        print(f"To test, place an audio file at '{test_file}' and run this file directly.")
    else:
        print(f"Attempting to transcribe '{test_file}'...")
        result = transcribe_audio(test_file, language="en")
        print(f"Result: {result}")
