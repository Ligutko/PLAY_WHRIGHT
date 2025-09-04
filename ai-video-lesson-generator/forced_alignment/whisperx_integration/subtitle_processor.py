"""
Subtitle Processing and Generation
=================================

Professional subtitle generation based on WhisperX SubtitlesProcessor
Advanced text splitting, timing optimization, and format support
"""

import re
import math
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
from datetime import timedelta

logger = logging.getLogger(__name__)


@dataclass
class SubtitleSegment:
    """Data class for subtitle segment"""
    start: float
    end: float
    text: str
    speaker: Optional[str] = None
    confidence: Optional[float] = None
    words: Optional[List[Dict]] = None


class SubtitleProcessor:
    """
    Professional subtitle processor based on WhisperX implementation
    
    Features:
    - Advanced text splitting with linguistic rules
    - Multiple output formats (SRT, VTT, ASS)
    - Speaker-aware subtitle generation
    - Configurable line length and timing constraints
    - Word-level highlighting support
    """
    
    def __init__(
        self,
        language: str = "en",
        max_line_length: int = 45,
        min_char_length_splitter: int = 30,
        max_line_count: int = 2,
        min_segment_duration: float = 0.5,
        max_segment_duration: float = 6.0
    ):
        """
        Initialize Subtitle Processor
        
        Args:
            language: Language code for linguistic rules
            max_line_length: Maximum characters per line
            min_char_length_splitter: Minimum characters before allowing split
            max_line_count: Maximum lines per subtitle
            min_segment_duration: Minimum segment duration in seconds
            max_segment_duration: Maximum segment duration in seconds
        """
        self.language = language
        self.max_line_length = max_line_length
        self.min_char_length_splitter = min_char_length_splitter
        self.max_line_count = max_line_count
        self.min_segment_duration = min_segment_duration
        self.max_segment_duration = max_segment_duration
        
        # Language-specific settings
        self.comma = self._get_comma(language)
        self.conjunctions = set(self._get_conjunctions(language))
        
        # Adjust for complex script languages
        complex_script_languages = [
            'th', 'lo', 'my', 'km', 'am', 'ko', 'ja', 'zh', 
            'ti', 'ta', 'te', 'kn', 'ml', 'hi', 'ne', 'mr', 
            'ar', 'fa', 'ur', 'ka'
        ]
        if self.language in complex_script_languages:
            self.max_line_length = 30
            self.min_char_length_splitter = 20
        
        logger.info(f"SubtitleProcessor initialized for language: {language}")
    
    def _get_comma(self, language: str) -> str:
        """Get comma character for language"""
        # Language-specific comma rules could be expanded
        return "，" if language in ["zh", "ja"] else ","
    
    def _get_conjunctions(self, language: str) -> List[str]:
        """Get conjunction words for language"""
        conjunctions_map = {
            "en": ["and", "or", "but", "so", "yet", "for", "nor", "because", "since", "although"],
            "es": ["y", "o", "pero", "así", "sin embargo", "porque", "desde", "aunque"],
            "fr": ["et", "ou", "mais", "donc", "cependant", "parce que", "depuis", "bien que"],
            "de": ["und", "oder", "aber", "so", "jedoch", "weil", "seit", "obwohl"],
            "it": ["e", "o", "ma", "così", "tuttavia", "perché", "da", "anche se"],
            "pt": ["e", "ou", "mas", "então", "no entanto", "porque", "desde", "embora"],
            "ru": ["и", "или", "но", "так", "однако", "потому что", "с", "хотя"],
            "ja": ["と", "か", "でも", "だから", "しかし", "ので", "から", "けれど"],
            "zh": ["和", "或", "但是", "所以", "然而", "因为", "从", "虽然"]
        }
        return conjunctions_map.get(language, conjunctions_map["en"])
    
    def process_transcription(
        self,
        transcription_result: Dict[str, Any],
        advanced_splitting: bool = True
    ) -> List[SubtitleSegment]:
        """
        Process transcription result into subtitle segments
        
        Args:
            transcription_result: Result from WhisperX alignment
            advanced_splitting: Whether to use advanced text splitting
            
        Returns:
            List of subtitle segments
        """
        segments = transcription_result.get("segments", [])
        if not segments:
            logger.warning("No segments found in transcription result")
            return []
        
        subtitle_segments = []
        
        for i, segment in enumerate(segments):
            next_segment_start = segments[i + 1]["start"] if i + 1 < len(segments) else None
            
            if advanced_splitting:
                split_segments = self._apply_advanced_splitting(segment, next_segment_start)
                subtitle_segments.extend(split_segments)
            else:
                # Simple processing without splitting
                subtitle_seg = SubtitleSegment(
                    start=segment["start"],
                    end=segment["end"],
                    text=segment["text"].strip(),
                    speaker=segment.get("speaker"),
                    words=segment.get("words", [])
                )
                subtitle_segments.append(subtitle_seg)
        
        # Post-process segments
        subtitle_segments = self._optimize_timing(subtitle_segments)
        
        logger.info(f"Generated {len(subtitle_segments)} subtitle segments")
        return subtitle_segments
    
    def _apply_advanced_splitting(
        self,
        segment: Dict[str, Any],
        next_segment_start: Optional[float] = None
    ) -> List[SubtitleSegment]:
        """Apply advanced text splitting with linguistic rules"""
        words = segment.get("words", [])
        if not words:
            # Fallback to simple word splitting
            words = [{"word": w, "start": None, "end": None} 
                    for w in segment["text"].split()]
        
        # Ensure words have timing information
        words = self._estimate_word_timings(words, segment, next_segment_start)
        
        # Find split points
        split_points = self._determine_split_points(words, next_segment_start)
        
        # Generate subtitle segments from split points
        return self._generate_segments_from_splits(words, split_points, segment)
    
    def _estimate_word_timings(
        self,
        words: List[Dict],
        segment: Dict[str, Any],
        next_segment_start: Optional[float] = None
    ) -> List[Dict]:
        """Estimate word timings for words without timestamps"""
        total_chars = sum(len(word.get("word", "")) for word in words)
        segment_duration = segment["end"] - segment["start"]
        
        current_time = segment["start"]
        
        for i, word in enumerate(words):
            if "start" not in word or word["start"] is None:
                # Estimate timing based on character count
                word_chars = len(word.get("word", ""))
                if total_chars > 0:
                    word_duration = (word_chars / total_chars) * segment_duration
                else:
                    word_duration = segment_duration / len(words)
                
                word["start"] = current_time
                word["end"] = current_time + word_duration
                current_time += word_duration
            else:
                current_time = word["end"]
        
        return words
    
    def _determine_split_points(
        self,
        words: List[Dict],
        next_segment_start: Optional[float] = None
    ) -> List[int]:
        """Determine optimal split points in word sequence"""
        split_points = []
        last_split_point = 0
        char_count = 0
        
        add_space = 0 if self.language in ['zh', 'ja'] else 1
        total_char_count = sum(len(word.get("word", "")) + add_space for word in words)
        
        for i, word in enumerate(words):
            word_text = word.get("word", "")
            word_length = len(word_text) + add_space
            char_count += word_length
            
            char_count_before = char_count - word_length
            char_count_after = total_char_count - char_count
            
            # Check for natural break points
            if char_count >= self.max_line_length:
                # Find nearest sentence boundary
                if (word_text.endswith(('.', '!', '?')) and 
                    char_count_before >= self.min_char_length_splitter):
                    split_points.append(i)
                    last_split_point = i + 1
                    char_count = 0
                # Check for comma break
                elif (word_text.endswith(self.comma) and 
                      char_count_before >= self.min_char_length_splitter and 
                      char_count_after >= self.min_char_length_splitter):
                    split_points.append(i)
                    last_split_point = i + 1
                    char_count = 0
                # Check for conjunction break
                elif (word_text.lower() in self.conjunctions and 
                      char_count_before >= self.min_char_length_splitter and 
                      char_count_after >= self.min_char_length_splitter):
                    split_points.append(i - 1)
                    last_split_point = i
                    char_count = word_length
                # Force break at midpoint if no natural break found
                else:
                    midpoint = (last_split_point + i) // 2
                    if char_count_before >= self.min_char_length_splitter:
                        split_points.append(midpoint)
                        last_split_point = midpoint + 1
                        char_count = sum(len(words[j].get("word", "")) + add_space 
                                       for j in range(last_split_point, i + 1))
        
        return split_points
    
    def _generate_segments_from_splits(
        self,
        words: List[Dict],
        split_points: List[int],
        original_segment: Dict[str, Any]
    ) -> List[SubtitleSegment]:
        """Generate subtitle segments from split points"""
        segments = []
        start_idx = 0
        
        # Add final split point
        split_points.append(len(words) - 1)
        
        for split_point in split_points:
            if start_idx <= split_point:
                segment_words = words[start_idx:split_point + 1]
                
                if segment_words:
                    text = " ".join(word.get("word", "") for word in segment_words).strip()
                    if self.language in ['zh', 'ja']:
                        text = "".join(word.get("word", "") for word in segment_words)
                    
                    start_time = segment_words[0].get("start", original_segment["start"])
                    end_time = segment_words[-1].get("end", original_segment["end"])
                    
                    segments.append(SubtitleSegment(
                        start=start_time,
                        end=end_time,
                        text=text,
                        speaker=original_segment.get("speaker"),
                        words=segment_words
                    ))
                
                start_idx = split_point + 1
        
        return segments
    
    def _optimize_timing(self, segments: List[SubtitleSegment]) -> List[SubtitleSegment]:
        """Optimize segment timing for better readability"""
        optimized_segments = []
        
        for i, segment in enumerate(segments):
            # Ensure minimum duration
            duration = segment.end - segment.start
            if duration < self.min_segment_duration:
                # Extend end time
                segment.end = segment.start + self.min_segment_duration
                
                # Adjust next segment if needed
                if i + 1 < len(segments):
                    next_segment = segments[i + 1]
                    if segment.end > next_segment.start:
                        next_segment.start = segment.end
            
            # Ensure maximum duration
            if duration > self.max_segment_duration:
                # This should be handled by splitting, but as fallback
                segment.end = segment.start + self.max_segment_duration
            
            optimized_segments.append(segment)
        
        return optimized_segments
    
    def generate_srt(
        self,
        segments: List[SubtitleSegment],
        include_speaker_labels: bool = False
    ) -> str:
        """Generate SRT format subtitles"""
        srt_content = []
        
        for i, segment in enumerate(segments, 1):
            start_time = self._format_timestamp(segment.start, srt_format=True)
            end_time = self._format_timestamp(segment.end, srt_format=True)
            
            text = segment.text
            if include_speaker_labels and segment.speaker:
                text = f"[{segment.speaker}]: {text}"
            
            srt_content.extend([
                str(i),
                f"{start_time} --> {end_time}",
                text,
                ""
            ])
        
        return "\n".join(srt_content)
    
    def generate_vtt(
        self,
        segments: List[SubtitleSegment],
        include_speaker_labels: bool = False
    ) -> str:
        """Generate WebVTT format subtitles"""
        vtt_content = ["WEBVTT", ""]
        
        for segment in segments:
            start_time = self._format_timestamp(segment.start, vtt_format=True)
            end_time = self._format_timestamp(segment.end, vtt_format=True)
            
            text = segment.text
            if include_speaker_labels and segment.speaker:
                text = f"<v {segment.speaker}>{text}</v>"
            
            vtt_content.extend([
                f"{start_time} --> {end_time}",
                text,
                ""
            ])
        
        return "\n".join(vtt_content)
    
    def _format_timestamp(
        self,
        seconds: float,
        srt_format: bool = False,
        vtt_format: bool = False
    ) -> str:
        """Format timestamp for subtitle formats"""
        td = timedelta(seconds=seconds)
        hours = int(td.total_seconds() // 3600)
        minutes = int((td.total_seconds() % 3600) // 60)
        secs = td.total_seconds() % 60
        
        if srt_format:
            return f"{hours:02d}:{minutes:02d}:{secs:06.3f}".replace(".", ",")
        elif vtt_format:
            return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"
        else:
            return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"
    
    def save_subtitles(
        self,
        segments: List[SubtitleSegment],
        output_path: Union[str, Path],
        format_type: str = "srt",
        include_speaker_labels: bool = False
    ) -> bool:
        """
        Save subtitles to file
        
        Args:
            segments: List of subtitle segments
            output_path: Output file path
            format_type: Subtitle format ('srt', 'vtt')
            include_speaker_labels: Whether to include speaker labels
            
        Returns:
            True if successful
        """
        try:
            if format_type.lower() == "srt":
                content = self.generate_srt(segments, include_speaker_labels)
            elif format_type.lower() == "vtt":
                content = self.generate_vtt(segments, include_speaker_labels)
            else:
                raise ValueError(f"Unsupported format: {format_type}")
            
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            logger.info(f"Subtitles saved to: {output_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save subtitles: {e}")
            return False
