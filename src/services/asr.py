import whisper
import os
from src.config import WHISPER_MODEL_SIZE, WHISPER_DEVICE


class ASRService:
    def __init__(self):
        print(f"Loading Whisper model: {WHISPER_MODEL_SIZE} on {WHISPER_DEVICE}...")
        self.model = whisper.load_model(WHISPER_MODEL_SIZE, device=WHISPER_DEVICE)
        print("Whisper model loaded successfully.")

    def transcribe(self, audio_path: str) -> dict:
        """
        Transcribe audio file to text.
        Returns a dictionary containing the text and language.
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        # Transcribe
        result = self.model.transcribe(audio_path)

        return {
            "text": result["text"],
            "language": result["language"],
            "segments": result["segments"]  # Contains timestamps
        }
