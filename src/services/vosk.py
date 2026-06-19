from vosk import Model, KaldiRecognizer
import json
import os


class VoskRealtimeService:
    def __init__(self, model_path=None):
        """
        Initialize Vosk real-time recognition service

        Args:
            model_path: Path to Vosk model directory. If None, uses default path.

        Raises:
            FileNotFoundError: If model path doesn't exist
            RuntimeError: If model fails to load
        """
        # Set default model path if not provided
        if model_path is None:
            model_path = os.path.join("models", "vosk-model-cn-0.22")

        # Validate model path exists
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Vosk model not found at: {model_path}\n"
                f"Please ensure the model is extracted to the 'models' directory."
            )

        # Load model with error handling
        try:
            self.model = Model(model_path)
            self.sample_rate = 16000
        except Exception as e:
            raise RuntimeError(f"Failed to load Vosk model from {model_path}: {str(e)}")

    def create_recognizer(self):
        """Create a new recognizer instance"""
        return KaldiRecognizer(self.model, self.sample_rate)

    def process_audio_stream(self, recognizer, audio_data):
        """
        Process audio data chunk

        Args:
            recognizer: KaldiRecognizer instance
            audio_data: Audio data bytes

        Returns:
            Partial or final recognition result
        """
        if recognizer.AcceptWaveform(audio_data):
            # Final result
            result = json.loads(recognizer.Result())
            return result.get("text", ""), True
        else:
            # Partial result
            partial = json.loads(recognizer.PartialResult())
            return partial.get("partial", ""), False

    def finalize(self, recognizer):
        """Get final result from recognizer"""
        result = json.loads(recognizer.FinalResult())
        return result.get("text", "")
