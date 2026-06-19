import os
import pandas as pd
from src.services.asr import ASRService
from tqdm import tqdm


class BatchService:
    def __init__(self, asr_service: ASRService):
        self.asr_service = asr_service

    def process_directory(self, input_dir: str, output_csv: str):
        """
        Process all audio files in a directory and save results to CSV.
        """
        results = []
        valid_extensions = ('.wav', '.mp3', '.m4a', '.flac')

        files = [f for f in os.listdir(input_dir) if f.lower().endswith(valid_extensions)]

        if not files:
            return 0, "No audio files found in directory."

        print(f"Found {len(files)} audio files. Starting batch processing...")

        for filename in tqdm(files, desc="Processing"):
            file_path = os.path.join(input_dir, filename)
            try:
                # Transcribe
                transcription = self.asr_service.transcribe(file_path)
                results.append({
                    "filename": filename,
                    "text": transcription["text"],
                    "language": transcription["language"],
                    "status": "success"
                })
            except Exception as e:
                results.append({
                    "filename": filename,
                    "text": "",
                    "language": "",
                    "status": f"error: {str(e)}"
                })

        # Save to CSV
        df = pd.DataFrame(results)
        df.to_csv(output_csv, index=False, encoding='utf-8-sig')

        return len(results), f"Processed {len(results)} files. Results saved to {output_csv}"
