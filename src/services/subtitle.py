import os
from src.config import TEMP_DIR


class SubtitleService:
    @staticmethod
    def generate_srt(segments, output_filename="subtitles.srt"):
        """
        Generate SRT subtitle file from Whisper segments.

        Args:
            segments: List of segments from Whisper transcription
            output_filename: Output SRT filename

        Returns:
            Path to the generated SRT file
        """
        output_path = os.path.join(TEMP_DIR, output_filename)

        with open(output_path, 'w', encoding='utf-8') as f:
            for i, segment in enumerate(segments, start=1):
                start_time = SubtitleService._format_timestamp(segment['start'])
                end_time = SubtitleService._format_timestamp(segment['end'])
                text = segment['text'].strip()

                f.write(f"{i}\n")
                f.write(f"{start_time} --> {end_time}\n")
                f.write(f"{text}\n\n")

        return output_path

    @staticmethod
    def _format_timestamp(seconds):
        """
        Convert seconds to SRT timestamp format (HH:MM:SS,mmm)
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)

        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
