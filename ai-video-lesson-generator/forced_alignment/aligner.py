"""
AI Video Lesson Generator - Forced Alignment System
===================================================

Main integrated class for easy-to-use forced alignment functionality
Combines WhisperX transcription, Pyannote diarization, and subtitle generation
"""

import asyncio
import logging
from pathlib import Path
from typing import Dict, Any, Optional, Union, List, Tuple
from dataclasses import dataclass

from .config_manager import ConfigManager, AlignmentBackend
from .whisperx_integration.whisperx_aligner import WhisperXAligner
from .whisperx_integration.audio_processor import AudioProcessor
from .whisperx_integration.subtitle_processor import SubtitleProcessor, SubtitleSegment

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class AlignmentResult:
    """Container for alignment results"""
    transcription: str
    segments: List[SubtitleSegment]
    speakers: Optional[List[str]] = None
    language: Optional[str] = None
    confidence: Optional[float] = None
    processing_time: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class VideoLessonAligner:
    """
    Main class for AI Video Lesson Generator forced alignment
    
    Features:
    - Easy-to-use interface for video/audio processing
    - Automatic transcription with WhisperX
    - Speaker diarization with Pyannote
    - Professional subtitle generation
    - Multiple output formats
    - Batch processing support
    """
    
    def __init__(
        self,
        config_file: Optional[Union[str, Path]] = None,
        backend: Union[str, AlignmentBackend] = AlignmentBackend.WHISPERX,
        language: Optional[str] = None,
        device: Optional[str] = None
    ):
        """
        Initialize Video Lesson Aligner
        
        Args:
            config_file: Path to configuration file
            backend: Primary alignment backend to use
            language: Audio language (auto-detect if None)
            device: Computation device (auto-detect if None)
        """
        # Initialize configuration
        self.config = ConfigManager(config_file)
        
        # Override settings if provided
        if language:
            self.config.whisperx_config.language = language
        if device:
            self.config.whisperx_config.device = device
            self.config.pyannote_config.device = device
        
        # Set backend
        if isinstance(backend, str):
            backend = AlignmentBackend(backend.lower())
        self.backend = backend
        
        # Initialize components
        self.audio_processor = None
        self.whisperx_aligner = None
        self.subtitle_processor = None
        
        # Component initialization flags
        self._whisperx_initialized = False
        self._pyannote_initialized = False
        
        logger.info(f"VideoLessonAligner initialized with {backend.value} backend")
    
    async def initialize(self):
        """Initialize alignment components"""
        try:
            # Initialize audio processor
            self.audio_processor = AudioProcessor(
                **self.config.get_audio_kwargs()
            )
            
            # Initialize subtitle processor
            self.subtitle_processor = SubtitleProcessor(
                language=self.config.whisperx_config.language or "en",
                **{k: v for k, v in self.config.get_subtitle_kwargs().items() 
                   if k not in ['format_type', 'include_speaker_labels']}
            )
            
            # Initialize WhisperX if needed
            if self.backend == AlignmentBackend.WHISPERX:
                await self._initialize_whisperx()
            
            logger.info("VideoLessonAligner components initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize components: {e}")
            raise
    
    async def _initialize_whisperx(self):
        """Initialize WhisperX components"""
        if self._whisperx_initialized:
            return
        
        try:
            self.whisperx_aligner = WhisperXAligner(
                **self.config.get_whisperx_kwargs()
            )
            await self.whisperx_aligner.initialize()
            self._whisperx_initialized = True
            logger.info("WhisperX components initialized")
        except Exception as e:
            logger.error(f"Failed to initialize WhisperX: {e}")
            raise
    
    async def align_audio(
        self,
        audio_path: Union[str, Path],
        output_dir: Optional[Union[str, Path]] = None,
        subtitle_formats: List[str] = None,
        include_speakers: bool = False,
        advanced_splitting: bool = True
    ) -> AlignmentResult:
        """
        Perform forced alignment on audio file
        
        Args:
            audio_path: Path to audio/video file
            output_dir: Output directory for results
            subtitle_formats: List of subtitle formats to generate ['srt', 'vtt']
            include_speakers: Whether to perform speaker diarization
            advanced_splitting: Use advanced text splitting
            
        Returns:
            AlignmentResult with transcription and segments
        """
        import time
        start_time = time.time()
        
        try:
            # Ensure components are initialized
            if not self.audio_processor:
                await self.initialize()
            
            audio_path = Path(audio_path)
            if not audio_path.exists():
                raise FileNotFoundError(f"Audio file not found: {audio_path}")
            
            output_dir = Path(output_dir or self.config.system_config.output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Default formats
            if subtitle_formats is None:
                subtitle_formats = ["srt"]
            
            logger.info(f"Starting alignment for: {audio_path}")
            
            # Process audio
            processed_audio = await self.audio_processor.load_and_process(str(audio_path))
            logger.info("Audio processing completed")
            
            # Perform transcription and alignment
            if self.backend == AlignmentBackend.WHISPERX:
                alignment_result = await self._align_with_whisperx(
                    processed_audio, include_speakers, advanced_splitting
                )
            else:
                raise NotImplementedError(f"Backend {self.backend.value} not implemented")
            
            # Generate and save subtitles
            await self._generate_subtitles(
                alignment_result.segments,
                audio_path.stem,
                output_dir,
                subtitle_formats,
                include_speakers
            )
            
            # Save transcription
            transcript_path = output_dir / f"{audio_path.stem}_transcript.txt"
            with open(transcript_path, 'w', encoding='utf-8') as f:
                f.write(alignment_result.transcription)
            
            processing_time = time.time() - start_time
            alignment_result.processing_time = processing_time
            
            logger.info(f"Alignment completed in {processing_time:.2f} seconds")
            logger.info(f"Generated {len(alignment_result.segments)} subtitle segments")
            
            return alignment_result
            
        except Exception as e:
            logger.error(f"Alignment failed: {e}")
            raise
    
    async def _align_with_whisperx(
        self,
        audio_data: Union[str, Dict[str, Any]],
        include_speakers: bool,
        advanced_splitting: bool
    ) -> AlignmentResult:
        """Perform alignment using WhisperX"""
        if not self._whisperx_initialized:
            await self._initialize_whisperx()
        
        # Transcription
        transcription_result = await self.whisperx_aligner.transcribe(audio_data)
        full_transcription = " ".join([seg["text"] for seg in transcription_result.get("segments", [])])
        
        # Word-level alignment
        aligned_result = await self.whisperx_aligner.align(audio_data, transcription_result)
        
        # Speaker diarization (optional)
        if include_speakers:
            try:
                diarized_result = await self.whisperx_aligner.diarize(audio_data, aligned_result)
                speakers = list(set(seg.get("speaker") for seg in diarized_result.get("segments", []) if seg.get("speaker")))
            except Exception as e:
                logger.warning(f"Speaker diarization failed: {e}")
                diarized_result = aligned_result
                speakers = None
        else:
            diarized_result = aligned_result
            speakers = None
        
        # Generate subtitle segments
        segments = self.subtitle_processor.process_transcription(
            diarized_result, advanced_splitting
        )
        
        return AlignmentResult(
            transcription=full_transcription,
            segments=segments,
            speakers=speakers,
            language=diarized_result.get("language"),
            confidence=self._calculate_average_confidence(diarized_result)
        )
    
    async def _generate_subtitles(
        self,
        segments: List[SubtitleSegment],
        file_stem: str,
        output_dir: Path,
        formats: List[str],
        include_speakers: bool
    ):
        """Generate subtitle files in requested formats"""
        for format_type in formats:
            output_path = output_dir / f"{file_stem}.{format_type.lower()}"
            
            success = self.subtitle_processor.save_subtitles(
                segments=segments,
                output_path=output_path,
                format_type=format_type,
                include_speaker_labels=include_speakers
            )
            
            if success:
                logger.info(f"Generated {format_type.upper()}: {output_path}")
            else:
                logger.error(f"Failed to generate {format_type.upper()}")
    
    def _calculate_average_confidence(self, result: Dict[str, Any]) -> Optional[float]:
        """Calculate average confidence score"""
        segments = result.get("segments", [])
        if not segments:
            return None
        
        total_confidence = 0.0
        total_words = 0
        
        for segment in segments:
            words = segment.get("words", [])
            for word in words:
                if "score" in word:
                    total_confidence += word["score"]
                    total_words += 1
        
        return total_confidence / total_words if total_words > 0 else None
    
    async def batch_align(
        self,
        audio_files: List[Union[str, Path]],
        output_dir: Optional[Union[str, Path]] = None,
        **kwargs
    ) -> List[AlignmentResult]:
        """
        Perform batch alignment on multiple files
        
        Args:
            audio_files: List of audio file paths
            output_dir: Output directory
            **kwargs: Additional arguments for align_audio
            
        Returns:
            List of alignment results
        """
        results = []
        
        for i, audio_file in enumerate(audio_files):
            logger.info(f"Processing file {i+1}/{len(audio_files)}: {audio_file}")
            
            try:
                result = await self.align_audio(
                    audio_path=audio_file,
                    output_dir=output_dir,
                    **kwargs
                )
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to process {audio_file}: {e}")
                # Create error result
                error_result = AlignmentResult(
                    transcription="",
                    segments=[],
                    metadata={"error": str(e), "file": str(audio_file)}
                )
                results.append(error_result)
        
        return results
    
    def get_supported_formats(self) -> Dict[str, List[str]]:
        """Get supported input and output formats"""
        return {
            "input_audio": [".wav", ".mp3", ".m4a", ".flac", ".ogg"],
            "input_video": [".mp4", ".avi", ".mov", ".mkv", ".webm"],
            "output_subtitles": ["srt", "vtt", "ass"],
            "output_transcripts": ["txt", "json"]
        }
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information and configuration"""
        return {
            "backend": self.backend.value,
            "device": self.config.get_device(),
            "whisperx_model": self.config.whisperx_config.model_size,
            "language": self.config.whisperx_config.language or "auto",
            "memory_info": self.config.get_memory_info(),
            "configuration": str(self.config)
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.whisperx_aligner:
            await self.whisperx_aligner.cleanup()
        
        logger.info("VideoLessonAligner cleanup completed")


# Convenience function for simple usage
async def align_video_lesson(
    audio_path: Union[str, Path],
    output_dir: Optional[Union[str, Path]] = None,
    language: Optional[str] = None,
    include_speakers: bool = False,
    subtitle_formats: List[str] = None
) -> AlignmentResult:
    """
    Convenience function for simple forced alignment
    
    Args:
        audio_path: Path to audio/video file
        output_dir: Output directory
        language: Audio language
        include_speakers: Include speaker diarization
        subtitle_formats: Subtitle formats to generate
        
    Returns:
        AlignmentResult
    """
    aligner = VideoLessonAligner(language=language)
    
    try:
        await aligner.initialize()
        result = await aligner.align_audio(
            audio_path=audio_path,
            output_dir=output_dir,
            subtitle_formats=subtitle_formats or ["srt"],
            include_speakers=include_speakers
        )
        return result
    finally:
        await aligner.cleanup()
