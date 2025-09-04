"""
Audio Processing Utilities
==========================

Professional audio processing components based on WhisperX and pyannote-audio
Handles audio loading, preprocessing, and format conversion
"""

import logging
import warnings
from pathlib import Path
from typing import Union, Tuple, Optional, Dict, Any
import numpy as np
import torch
import torchaudio
from io import BytesIO

try:
    import whisperx
    WHISPERX_AVAILABLE = True
except ImportError:
    WHISPERX_AVAILABLE = False

try:
    import librosa
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False

logger = logging.getLogger(__name__)


class AudioProcessor:
    """
    Professional audio processing for forced alignment
    
    Features:
    - Multi-format audio loading
    - Audio resampling and normalization
    - Voice Activity Detection (VAD)
    - Audio chunking for batch processing
    - Memory-efficient processing
    """
    
    def __init__(
        self,
        target_sample_rate: int = 16000,
        device: str = "auto"
    ):
        """
        Initialize Audio Processor
        
        Args:
            target_sample_rate: Target sample rate for processing
            device: Device for audio processing ('cpu', 'cuda', 'auto')
        """
        self.target_sample_rate = target_sample_rate
        self.device = self._setup_device(device)
        
        logger.info(f"AudioProcessor initialized with sample_rate={target_sample_rate}, device={self.device}")
    
    def _setup_device(self, device: str) -> str:
        """Setup compute device"""
        if device == "auto":
            if torch.cuda.is_available():
                return "cuda"
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                return "mps"
            else:
                return "cpu"
        return device
    
    def load_audio(
        self,
        audio_path: Union[str, Path, BytesIO],
        offset: float = 0.0,
        duration: Optional[float] = None
    ) -> Tuple[np.ndarray, int]:
        """
        Load audio file with multiple backend support
        
        Args:
            audio_path: Path to audio file or BytesIO object
            offset: Start time in seconds
            duration: Duration to load in seconds
            
        Returns:
            Tuple of (audio_array, sample_rate)
        """
        if WHISPERX_AVAILABLE:
            return self._load_with_whisperx(audio_path, offset, duration)
        elif LIBROSA_AVAILABLE:
            return self._load_with_librosa(audio_path, offset, duration)
        else:
            return self._load_with_torchaudio(audio_path, offset, duration)
    
    def _load_with_whisperx(
        self,
        audio_path: Union[str, Path, BytesIO],
        offset: float = 0.0,
        duration: Optional[float] = None
    ) -> Tuple[np.ndarray, int]:
        """Load audio using WhisperX backend"""
        try:
            audio = whisperx.load_audio(str(audio_path))
            
            # Apply offset and duration
            if offset > 0 or duration is not None:
                start_sample = int(offset * self.target_sample_rate)
                if duration is not None:
                    end_sample = start_sample + int(duration * self.target_sample_rate)
                    audio = audio[start_sample:end_sample]
                else:
                    audio = audio[start_sample:]
            
            return audio, self.target_sample_rate
        except Exception as e:
            logger.warning(f"WhisperX audio loading failed: {e}, falling back to torchaudio")
            return self._load_with_torchaudio(audio_path, offset, duration)
    
    def _load_with_librosa(
        self,
        audio_path: Union[str, Path, BytesIO],
        offset: float = 0.0,
        duration: Optional[float] = None
    ) -> Tuple[np.ndarray, int]:
        """Load audio using librosa backend"""
        try:
            audio, sr = librosa.load(
                str(audio_path),
                sr=self.target_sample_rate,
                offset=offset,
                duration=duration,
                mono=True
            )
            return audio, sr
        except Exception as e:
            logger.warning(f"Librosa audio loading failed: {e}, falling back to torchaudio")
            return self._load_with_torchaudio(audio_path, offset, duration)
    
    def _load_with_torchaudio(
        self,
        audio_path: Union[str, Path, BytesIO],
        offset: float = 0.0,
        duration: Optional[float] = None
    ) -> Tuple[np.ndarray, int]:
        """Load audio using torchaudio backend"""
        try:
            # Load audio file
            waveform, sample_rate = torchaudio.load(str(audio_path))
            
            # Convert to mono if needed
            if waveform.shape[0] > 1:
                waveform = torch.mean(waveform, dim=0, keepdim=True)
            
            # Resample if needed
            if sample_rate != self.target_sample_rate:
                resampler = torchaudio.transforms.Resample(
                    orig_freq=sample_rate,
                    new_freq=self.target_sample_rate
                )
                waveform = resampler(waveform)
            
            # Apply offset and duration
            if offset > 0 or duration is not None:
                start_sample = int(offset * self.target_sample_rate)
                if duration is not None:
                    end_sample = start_sample + int(duration * self.target_sample_rate)
                    waveform = waveform[:, start_sample:end_sample]
                else:
                    waveform = waveform[:, start_sample:]
            
            # Convert to numpy
            audio = waveform.squeeze().numpy()
            
            return audio, self.target_sample_rate
        except Exception as e:
            logger.error(f"All audio loading backends failed: {e}")
            raise
    
    def normalize_audio(
        self,
        audio: np.ndarray,
        target_lufs: float = -23.0
    ) -> np.ndarray:
        """
        Normalize audio to target LUFS level
        
        Args:
            audio: Input audio array
            target_lufs: Target LUFS level
            
        Returns:
            Normalized audio array
        """
        # Simple RMS-based normalization (professional LUFS would require pyloudnorm)
        rms = np.sqrt(np.mean(audio ** 2))
        if rms > 0:
            # Convert target LUFS to linear scale (approximation)
            target_rms = 10 ** (target_lufs / 20)
            scaling_factor = target_rms / rms
            audio = audio * scaling_factor
        
        # Prevent clipping
        max_val = np.max(np.abs(audio))
        if max_val > 1.0:
            audio = audio / max_val
        
        return audio
    
    def detect_voice_activity(
        self,
        audio: np.ndarray,
        frame_duration: float = 0.025,
        hop_duration: float = 0.010,
        energy_threshold: float = 0.01
    ) -> np.ndarray:
        """
        Simple Voice Activity Detection
        
        Args:
            audio: Input audio array
            frame_duration: Frame duration in seconds
            hop_duration: Hop duration in seconds
            energy_threshold: Energy threshold for voice detection
            
        Returns:
            Boolean array indicating voice activity
        """
        frame_length = int(frame_duration * self.target_sample_rate)
        hop_length = int(hop_duration * self.target_sample_rate)
        
        # Calculate frame energy
        frames = []
        for i in range(0, len(audio) - frame_length + 1, hop_length):
            frame = audio[i:i + frame_length]
            energy = np.sum(frame ** 2) / len(frame)
            frames.append(energy > energy_threshold)
        
        return np.array(frames)
    
    def chunk_audio(
        self,
        audio: np.ndarray,
        chunk_duration: float = 30.0,
        overlap_duration: float = 1.0
    ) -> list:
        """
        Split audio into overlapping chunks for batch processing
        
        Args:
            audio: Input audio array
            chunk_duration: Duration of each chunk in seconds
            overlap_duration: Overlap between chunks in seconds
            
        Returns:
            List of audio chunks with metadata
        """
        chunk_samples = int(chunk_duration * self.target_sample_rate)
        overlap_samples = int(overlap_duration * self.target_sample_rate)
        step_samples = chunk_samples - overlap_samples
        
        chunks = []
        for i in range(0, len(audio), step_samples):
            chunk_audio = audio[i:i + chunk_samples]
            if len(chunk_audio) < chunk_samples // 2:  # Skip very short chunks
                break
            
            chunk_info = {
                'audio': chunk_audio,
                'start_time': i / self.target_sample_rate,
                'end_time': min(i + len(chunk_audio), len(audio)) / self.target_sample_rate,
                'duration': len(chunk_audio) / self.target_sample_rate
            }
            chunks.append(chunk_info)
        
        logger.info(f"Split audio into {len(chunks)} chunks")
        return chunks
    
    def save_audio(
        self,
        audio: np.ndarray,
        output_path: Union[str, Path],
        sample_rate: Optional[int] = None
    ) -> None:
        """
        Save audio to file
        
        Args:
            audio: Audio array to save
            output_path: Output file path
            sample_rate: Sample rate (uses target_sample_rate if None)
        """
        if sample_rate is None:
            sample_rate = self.target_sample_rate
        
        # Convert to tensor and add channel dimension
        audio_tensor = torch.from_numpy(audio).unsqueeze(0)
        
        # Save with torchaudio
        torchaudio.save(str(output_path), audio_tensor, sample_rate)
        logger.info(f"Audio saved to: {output_path}")
    
    def get_audio_info(
        self,
        audio_path: Union[str, Path]
    ) -> Dict[str, Any]:
        """
        Get audio file information
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with audio information
        """
        try:
            info = torchaudio.info(str(audio_path))
            return {
                'sample_rate': info.sample_rate,
                'num_frames': info.num_frames,
                'num_channels': info.num_channels,
                'duration': info.num_frames / info.sample_rate,
                'encoding': info.encoding,
                'bits_per_sample': info.bits_per_sample
            }
        except Exception as e:
            logger.error(f"Failed to get audio info: {e}")
            return {}
    
    def convert_format(
        self,
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        target_format: str = "wav",
        target_sample_rate: Optional[int] = None
    ) -> bool:
        """
        Convert audio file to different format
        
        Args:
            input_path: Input audio file path
            output_path: Output audio file path
            target_format: Target audio format
            target_sample_rate: Target sample rate
            
        Returns:
            True if conversion successful
        """
        try:
            audio, sr = self.load_audio(input_path)
            
            if target_sample_rate and target_sample_rate != sr:
                # Resample
                audio_tensor = torch.from_numpy(audio).unsqueeze(0)
                resampler = torchaudio.transforms.Resample(sr, target_sample_rate)
                audio_tensor = resampler(audio_tensor)
                audio = audio_tensor.squeeze().numpy()
                sr = target_sample_rate
            
            self.save_audio(audio, output_path, sr)
            return True
        except Exception as e:
            logger.error(f"Audio conversion failed: {e}")
            return False
