import matplotlib.pyplot as plt
import librosa
import librosa.display
import numpy as np
import os
from src.config import TEMP_DIR
import uuid


class AudioVisualizationService:
    @staticmethod
    def generate_waveform(audio_path, output_filename=None):
        """Generate waveform visualization"""
        if output_filename is None:
            output_filename = f"waveform_{uuid.uuid4()}.png"

        output_path = os.path.join(TEMP_DIR, output_filename)

        # Load audio
        y, sr = librosa.load(audio_path, sr=None)

        # Create figure
        plt.figure(figsize=(12, 4))
        librosa.display.waveshow(y, sr=sr, alpha=0.8)
        plt.title('音频波形图 (Waveform)', fontsize=14, fontproperties='SimHei')
        plt.xlabel('时间 (秒)', fontproperties='SimHei')
        plt.ylabel('振幅', fontproperties='SimHei')
        plt.tight_layout()
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()

        return output_path

    @staticmethod
    def generate_spectrogram(audio_path, output_filename=None):
        """Generate spectrogram visualization"""
        if output_filename is None:
            output_filename = f"spectrogram_{uuid.uuid4()}.png"

        output_path = os.path.join(TEMP_DIR, output_filename)

        # Load audio
        y, sr = librosa.load(audio_path, sr=None)

        # Compute spectrogram
        D = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)

        # Create figure
        plt.figure(figsize=(12, 6))
        librosa.display.specshow(D, sr=sr, x_axis='time', y_axis='hz', cmap='viridis')
        plt.colorbar(format='%+2.0f dB')
        plt.title('频谱图 (Spectrogram)', fontsize=14, fontproperties='SimHei')
        plt.xlabel('时间 (秒)', fontproperties='SimHei')
        plt.ylabel('频率 (Hz)', fontproperties='SimHei')
        plt.tight_layout()
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()

        return output_path

    @staticmethod
    def generate_mfcc(audio_path, output_filename=None):
        """Generate MFCC visualization"""
        if output_filename is None:
            output_filename = f"mfcc_{uuid.uuid4()}.png"

        output_path = os.path.join(TEMP_DIR, output_filename)

        # Load audio
        y, sr = librosa.load(audio_path, sr=None)

        # Compute MFCCs
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)

        # Create figure
        plt.figure(figsize=(12, 6))
        librosa.display.specshow(mfccs, x_axis='time', sr=sr, cmap='coolwarm')
        plt.colorbar(format='%+2.0f dB')
        plt.title('MFCC 特征图 (Mel-frequency cepstral coefficients)', fontsize=14, fontproperties='SimHei')
        plt.xlabel('时间 (秒)', fontproperties='SimHei')
        plt.ylabel('MFCC 系数', fontproperties='SimHei')
        plt.tight_layout()
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        plt.close()

        return output_path
