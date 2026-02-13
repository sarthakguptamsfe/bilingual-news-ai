"""
Text-to-Speech using ElevenLabs or Google Cloud TTS.
Supports English and Hindi voice output.
"""

import io
from typing import Optional
from elevenlabs import ElevenLabs, VoiceSettings

from ..config import settings, LANGUAGE_CONFIG


class TextToSpeech:
    """
    Handles text-to-speech conversion.
    Primary: ElevenLabs (better quality)
    Fallback: Google Cloud TTS (free tier)
    """

    def __init__(self):
        self._language = settings.default_language
        self._use_google = settings.google_tts_enabled

        # Initialize ElevenLabs if available
        if settings.elevenlabs_api_key and not self._use_google:
            self.elevenlabs_client = ElevenLabs(api_key=settings.elevenlabs_api_key)
        else:
            self.elevenlabs_client = None

        # Initialize Google TTS if enabled
        if self._use_google:
            try:
                from google.cloud import texttospeech
                self.google_client = texttospeech.TextToSpeechClient()
            except Exception:
                self.google_client = None
        else:
            self.google_client = None

    @property
    def language(self) -> str:
        return self._language

    @language.setter
    def language(self, value: str):
        if value not in LANGUAGE_CONFIG:
            raise ValueError(f"Unsupported language: {value}. Use 'en' or 'hi'.")
        self._language = value

    def synthesize(
        self,
        text: str,
        language: Optional[str] = None,
        voice_id: Optional[str] = None
    ) -> bytes:
        """
        Convert text to speech audio.

        Args:
            text: Text to convert to speech
            language: Language code ('en' or 'hi')
            voice_id: Specific voice ID (ElevenLabs only)

        Returns:
            Audio data as bytes (MP3 format)
        """
        lang = language or self._language

        if self.elevenlabs_client and not self._use_google:
            return self._synthesize_elevenlabs(text, lang, voice_id)
        elif self.google_client:
            return self._synthesize_google(text, lang)
        else:
            raise RuntimeError(
                "No TTS service available. Configure ElevenLabs or Google TTS."
            )

    def _synthesize_elevenlabs(
        self,
        text: str,
        language: str,
        voice_id: Optional[str] = None
    ) -> bytes:
        """
        Synthesize speech using ElevenLabs.

        Args:
            text: Text to speak
            language: Language code
            voice_id: Optional voice ID override

        Returns:
            MP3 audio bytes
        """
        lang_config = LANGUAGE_CONFIG.get(language, LANGUAGE_CONFIG["en"])

        # Use provided voice_id or get from config
        vid = voice_id or lang_config.get("elevenlabs_voice_id")

        if not vid:
            # Fallback to default English voice
            vid = "21m00Tcm4TlvDq8ikWAM"

        # Configure voice settings for more natural speech
        voice_settings = VoiceSettings(
            stability=0.5,
            similarity_boost=0.75,
            style=0.0,
            use_speaker_boost=True
        )

        # Generate audio
        audio_generator = self.elevenlabs_client.text_to_speech.convert(
            voice_id=vid,
            text=text,
            model_id="eleven_multilingual_v2",  # Best for Hindi
            voice_settings=voice_settings
        )

        # Collect all audio chunks
        audio_chunks = []
        for chunk in audio_generator:
            audio_chunks.append(chunk)

        return b"".join(audio_chunks)

    def _synthesize_google(self, text: str, language: str) -> bytes:
        """
        Synthesize speech using Google Cloud TTS.

        Args:
            text: Text to speak
            language: Language code

        Returns:
            MP3 audio bytes
        """
        from google.cloud import texttospeech

        lang_config = LANGUAGE_CONFIG.get(language, LANGUAGE_CONFIG["en"])

        # Set language code for Google
        language_code = "en-US" if language == "en" else "hi-IN"

        synthesis_input = texttospeech.SynthesisInput(text=text)

        voice = texttospeech.VoiceSelectionParams(
            language_code=language_code,
            name=lang_config.get("google_voice", language_code + "-Neural2-A")
        )

        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=1.0,
            pitch=0.0
        )

        response = self.google_client.synthesize_speech(
            input=synthesis_input,
            voice=voice,
            audio_config=audio_config
        )

        return response.audio_content

    def synthesize_to_file(
        self,
        text: str,
        output_path: str,
        language: Optional[str] = None
    ) -> str:
        """
        Convert text to speech and save to file.

        Args:
            text: Text to convert
            output_path: Path to save audio file
            language: Language code

        Returns:
            Path to saved file
        """
        audio_data = self.synthesize(text, language)

        with open(output_path, "wb") as f:
            f.write(audio_data)

        return output_path

    def synthesize_to_stream(
        self,
        text: str,
        language: Optional[str] = None
    ) -> io.BytesIO:
        """
        Convert text to speech and return as stream.

        Args:
            text: Text to convert
            language: Language code

        Returns:
            BytesIO stream containing audio
        """
        audio_data = self.synthesize(text, language)
        return io.BytesIO(audio_data)


# Convenience function
def speak(text: str, language: str = "en") -> bytes:
    """
    Quick text-to-speech function.

    Args:
        text: Text to convert to speech
        language: 'en' or 'hi'

    Returns:
        Audio bytes (MP3)
    """
    tts = TextToSpeech()
    return tts.synthesize(text, language=language)
