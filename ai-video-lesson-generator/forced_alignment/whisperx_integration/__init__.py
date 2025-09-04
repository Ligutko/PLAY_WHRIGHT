"""
WhisperX Integration for AI Video Lesson Generator
=================================================

This module integrates WhisperX for high-quality forced alignment
with word-level timestamps and speaker diarization.

Based on: https://github.com/m-bain/whisperX
License: BSD 2-Clause (compatible with commercial use)
"""

from .whisperx_aligner import WhisperXAligner
from .audio_processor import AudioProcessor
from .subtitle_processor import SubtitleProcessor

__all__ = [
    'WhisperXAligner',
    'AudioProcessor', 
    'SubtitleProcessor'
]

__version__ = "1.0.0"
__author__ = "AI Video Lesson Generator Team"
