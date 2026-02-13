"""
Speech-to-Text using Deepgram API.
Supports English and Hindi transcription.
"""

import io
from typing import Optional
from deepgram import DeepgramClient, PrerecordedOptions, FileSource

from ..config import settings, LANGUAGE_CONFIG


class SpeechToText:
    """
    Handles speech-to-text conversion using Deepgram.
    Supports English and Hindi.
    """

    def __init__(self):
        if not settings.deepgram_api_key:
            raise ValueError("Deepgram API key not configured. Check your .env file.")

        self.client = DeepgramClient(settings.deepgram_api_key)
        self._language = settings.default_language

    @property
    def language(self) -> str:
        return self._language

    @language.setter
    def language(self, value: str):
        if value not in LANGUAGE_CONFIG:
            raise ValueError(f"Unsupported language: {value}. Use 'en' or 'hi'.")
        self._language = value

    def transcribe_audio(
        self,
        audio_data: bytes,
        language: Optional[str] = None,
        detect_language: bool = False
    ) -> dict:
        """
        Transcribe audio data to text.

        Args:
            audio_data: Raw audio bytes (WAV, MP3, etc.)
            language: Language code ('en' or 'hi'). Uses default if not specified.
            detect_language: If True, auto-detect language.

        Returns:
            dict with keys:
                - text: Transcribed text
                - language: Detected/used language
                - confidence: Transcription confidence score
        """
        lang = language or self._language
        lang_config = LANGUAGE_CONFIG.get(lang, LANGUAGE_CONFIG["en"])

        # Configure Deepgram options
        options = PrerecordedOptions(
            model=lang_config["deepgram_model"],
            language=lang_config["deepgram_language"] if not detect_language else None,
            detect_language=detect_language,
            smart_format=True,
            punctuate=True,
        )

        # Prepare audio source
        source: FileSource = {
            "buffer": audio_data,
        }

        # Transcribe
        response = self.client.listen.prerecorded.v("1").transcribe_file(
            source, options
        )

        # Extract results
        result = response.results
        if not result or not result.channels:
            return {
                "text": "",
                "language": lang,
                "confidence": 0.0,
                "error": "No transcription result"
            }

        channel = result.channels[0]
        if not channel.alternatives:
            return {
                "text": "",
                "language": lang,
                "confidence": 0.0,
                "error": "No alternatives found"
            }

        transcript = channel.alternatives[0]
        detected_lang = (
            result.channels[0].detected_language
            if detect_language and hasattr(channel, "detected_language")
            else lang
        )

        return {
            "text": transcript.transcript,
            "language": detected_lang,
            "confidence": transcript.confidence,
            "words": [
                {
                    "word": w.word,
                    "start": w.start,
                    "end": w.end,
                    "confidence": w.confidence
                }
                for w in (transcript.words or [])
            ]
        }

    def transcribe_file(
        self,
        file_path: str,
        language: Optional[str] = None,
        detect_language: bool = False
    ) -> dict:
        """
        Transcribe audio from a file path.

        Args:
            file_path: Path to audio file
            language: Language code ('en' or 'hi')
            detect_language: If True, auto-detect language

        Returns:
            Transcription result dict
        """
        with open(file_path, "rb") as f:
            audio_data = f.read()

        return self.transcribe_audio(audio_data, language, detect_language)

    def transcribe_stream(self, audio_stream: io.BytesIO, **kwargs) -> dict:
        """
        Transcribe audio from a stream/buffer.

        Args:
            audio_stream: BytesIO stream containing audio data
            **kwargs: Additional arguments passed to transcribe_audio

        Returns:
            Transcription result dict
        """
        audio_data = audio_stream.read()
        return self.transcribe_audio(audio_data, **kwargs)


# Convenience function
def transcribe(audio_data: bytes, language: str = "en") -> str:
    """
    Quick transcription function.

    Args:
        audio_data: Raw audio bytes
        language: 'en' or 'hi'

    Returns:
        Transcribed text string
    """
    stt = SpeechToText()
    result = stt.transcribe_audio(audio_data, language=language)
    return result.get("text", "")
