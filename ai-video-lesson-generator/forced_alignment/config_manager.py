"""
Configuration Manager for Forced Alignment System
================================================

Centralized configuration management with environment-specific settings
Support for multiple backends and advanced alignment parameters
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, Union, List
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class AlignmentBackend(Enum):
    """Available alignment backends"""
    WHISPERX = "whisperx"
    PYANNOTE = "pyannote"
    AENEAS = "aeneas"


class ModelSize(Enum):
    """WhisperX model sizes"""
    TINY = "tiny"
    BASE = "base"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    LARGE_V2 = "large-v2"
    LARGE_V3 = "large-v3"


@dataclass
class WhisperXConfig:
    """WhisperX-specific configuration"""
    model_size: str = "large-v3"
    device: str = "auto"  # auto, cpu, cuda
    batch_size: int = 16
    compute_type: str = "float16"
    language: Optional[str] = None
    condition_on_previous_text: bool = False
    temperature: float = 0.0
    compression_ratio_threshold: float = 2.4
    logprob_threshold: float = -1.0
    no_speech_threshold: float = 0.6
    word_timestamps: bool = True
    prepend_punctuations: str = "\"'¿([{-"
    append_punctuations: str = "\"'.。,，!！?？:：\")]}、"
    vad_onset: float = 0.500
    vad_offset: float = 0.363
    chunk_size: int = 30
    max_new_tokens: Optional[int] = None
    clip_timestamps: Optional[List[float]] = None
    hallucination_silence_threshold: Optional[float] = None


@dataclass
class PyannoteConfig:
    """Pyannote-specific configuration"""
    segmentation_model: str = "pyannote/segmentation-3.0"
    embedding_model: str = "pyannote/wespeaker-voxceleb-resnet34-LM"
    clustering_method: str = "centroid"
    min_cluster_size: int = 12
    threshold: float = 0.7045654963945799
    device: str = "auto"
    use_auth_token: Optional[str] = None


@dataclass
class SubtitleConfig:
    """Subtitle generation configuration"""
    max_line_length: int = 45
    min_char_length_splitter: int = 30
    max_line_count: int = 2
    min_segment_duration: float = 0.5
    max_segment_duration: float = 6.0
    advanced_splitting: bool = True
    include_speaker_labels: bool = False
    format_type: str = "srt"  # srt, vtt, ass


@dataclass
class AudioConfig:
    """Audio processing configuration"""
    sample_rate: int = 16000
    mono: bool = True
    normalize: bool = True
    trim_silence: bool = False
    noise_reduction: bool = False
    backend: str = "torchaudio"  # torchaudio, librosa, soundfile


@dataclass
class SystemConfig:
    """System-level configuration"""
    temp_dir: str = "./temp"
    output_dir: str = "./output"
    cache_dir: str = "./cache"
    log_level: str = "INFO"
    max_workers: int = 4
    memory_limit_gb: float = 8.0
    gpu_memory_fraction: float = 0.8


class ConfigManager:
    """
    Centralized configuration manager for forced alignment system
    
    Features:
    - Environment-specific configurations
    - JSON/YAML config file support
    - Runtime configuration updates
    - Validation and defaults
    - HuggingFace token management
    """
    
    def __init__(
        self,
        config_file: Optional[Union[str, Path]] = None,
        env_prefix: str = "FORCED_ALIGN_"
    ):
        """
        Initialize Configuration Manager
        
        Args:
            config_file: Path to configuration file
            env_prefix: Environment variable prefix
        """
        self.config_file = config_file
        self.env_prefix = env_prefix
        
        # Initialize default configurations
        self.whisperx_config = WhisperXConfig()
        self.pyannote_config = PyannoteConfig()
        self.subtitle_config = SubtitleConfig()
        self.audio_config = AudioConfig()
        self.system_config = SystemConfig()
        
        # Load configurations
        self._load_config()
        self._load_env_config()
        self._validate_config()
        
        logger.info(f"ConfigManager initialized with {config_file or 'default settings'}")
    
    def _load_config(self):
        """Load configuration from file"""
        if not self.config_file or not Path(self.config_file).exists():
            logger.info("No config file found, using defaults")
            return
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                if self.config_file.endswith('.json'):
                    config_data = json.load(f)
                else:
                    # Assume YAML if not JSON
                    try:
                        import yaml
                        config_data = yaml.safe_load(f)
                    except ImportError:
                        logger.warning("PyYAML not installed, cannot load YAML config")
                        return
            
            # Update configurations
            if 'whisperx' in config_data:
                self._update_config(self.whisperx_config, config_data['whisperx'])
            if 'pyannote' in config_data:
                self._update_config(self.pyannote_config, config_data['pyannote'])
            if 'subtitle' in config_data:
                self._update_config(self.subtitle_config, config_data['subtitle'])
            if 'audio' in config_data:
                self._update_config(self.audio_config, config_data['audio'])
            if 'system' in config_data:
                self._update_config(self.system_config, config_data['system'])
            
            logger.info(f"Configuration loaded from {self.config_file}")
        except Exception as e:
            logger.error(f"Failed to load config file: {e}")
    
    def _load_env_config(self):
        """Load configuration from environment variables"""
        env_mappings = {
            # WhisperX settings
            f"{self.env_prefix}WHISPERX_MODEL": ("whisperx_config", "model_size"),
            f"{self.env_prefix}WHISPERX_DEVICE": ("whisperx_config", "device"),
            f"{self.env_prefix}WHISPERX_BATCH_SIZE": ("whisperx_config", "batch_size"),
            f"{self.env_prefix}WHISPERX_LANGUAGE": ("whisperx_config", "language"),
            
            # Pyannote settings
            f"{self.env_prefix}PYANNOTE_DEVICE": ("pyannote_config", "device"),
            f"{self.env_prefix}PYANNOTE_TOKEN": ("pyannote_config", "use_auth_token"),
            
            # System settings
            f"{self.env_prefix}OUTPUT_DIR": ("system_config", "output_dir"),
            f"{self.env_prefix}TEMP_DIR": ("system_config", "temp_dir"),
            f"{self.env_prefix}LOG_LEVEL": ("system_config", "log_level"),
            
            # HuggingFace token
            "HUGGINGFACE_TOKEN": ("pyannote_config", "use_auth_token"),
            "HF_TOKEN": ("pyannote_config", "use_auth_token"),
        }
        
        for env_var, (config_name, attr_name) in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                config_obj = getattr(self, config_name)
                # Type conversion
                if hasattr(config_obj, attr_name):
                    current_value = getattr(config_obj, attr_name)
                    if isinstance(current_value, int):
                        value = int(value)
                    elif isinstance(current_value, float):
                        value = float(value)
                    elif isinstance(current_value, bool):
                        value = value.lower() in ('true', '1', 'yes', 'on')
                    
                    setattr(config_obj, attr_name, value)
                    logger.debug(f"Set {config_name}.{attr_name} = {value} from {env_var}")
    
    def _update_config(self, config_obj, config_dict: Dict[str, Any]):
        """Update configuration object with dictionary values"""
        for key, value in config_dict.items():
            if hasattr(config_obj, key):
                setattr(config_obj, key, value)
    
    def _validate_config(self):
        """Validate configuration settings"""
        # Validate WhisperX model size
        if self.whisperx_config.model_size not in [e.value for e in ModelSize]:
            logger.warning(f"Invalid WhisperX model size: {self.whisperx_config.model_size}")
        
        # Validate device settings
        valid_devices = ["auto", "cpu", "cuda"]
        if self.whisperx_config.device not in valid_devices:
            logger.warning(f"Invalid WhisperX device: {self.whisperx_config.device}")
        if self.pyannote_config.device not in valid_devices:
            logger.warning(f"Invalid Pyannote device: {self.pyannote_config.device}")
        
        # Create directories
        self._ensure_directories()
        
        # Validate HuggingFace token for Pyannote
        if not self.pyannote_config.use_auth_token:
            logger.warning("No HuggingFace token found. Some Pyannote models may not work.")
    
    def _ensure_directories(self):
        """Ensure required directories exist"""
        directories = [
            self.system_config.temp_dir,
            self.system_config.output_dir,
            self.system_config.cache_dir
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def get_device(self, backend: str = "whisperx") -> str:
        """
        Get optimal device for computation
        
        Args:
            backend: Backend to get device for
            
        Returns:
            Device string (cpu, cuda, etc.)
        """
        if backend == "whisperx":
            device = self.whisperx_config.device
        elif backend == "pyannote":
            device = self.pyannote_config.device
        else:
            device = "auto"
        
        if device == "auto":
            try:
                import torch
                device = "cuda" if torch.cuda.is_available() else "cpu"
            except ImportError:
                device = "cpu"
        
        return device
    
    def get_whisperx_kwargs(self) -> Dict[str, Any]:
        """Get WhisperX initialization kwargs"""
        return {
            "model_size": self.whisperx_config.model_size,
            "device": self.get_device("whisperx"),
            "batch_size": self.whisperx_config.batch_size,
            "compute_type": self.whisperx_config.compute_type,
            "language": self.whisperx_config.language,
        }
    
    def get_pyannote_kwargs(self) -> Dict[str, Any]:
        """Get Pyannote initialization kwargs"""
        return {
            "device": self.get_device("pyannote"),
            "use_auth_token": self.pyannote_config.use_auth_token,
            "segmentation_model": self.pyannote_config.segmentation_model,
            "embedding_model": self.pyannote_config.embedding_model,
        }
    
    def get_subtitle_kwargs(self) -> Dict[str, Any]:
        """Get subtitle processor kwargs"""
        return {
            "max_line_length": self.subtitle_config.max_line_length,
            "min_char_length_splitter": self.subtitle_config.min_char_length_splitter,
            "max_line_count": self.subtitle_config.max_line_count,
            "min_segment_duration": self.subtitle_config.min_segment_duration,
            "max_segment_duration": self.subtitle_config.max_segment_duration
        }
    
    def get_audio_kwargs(self) -> Dict[str, Any]:
        """Get audio processor kwargs"""
        return {
            "target_sample_rate": self.audio_config.sample_rate,
            "device": self.get_device("whisperx")
        }
    
    def save_config(self, output_path: Optional[Union[str, Path]] = None):
        """
        Save current configuration to file
        
        Args:
            output_path: Path to save config file
        """
        if output_path is None:
            output_path = self.config_file or "config.json"
        
        config_data = {
            "whisperx": asdict(self.whisperx_config),
            "pyannote": asdict(self.pyannote_config),
            "subtitle": asdict(self.subtitle_config),
            "audio": asdict(self.audio_config),
            "system": asdict(self.system_config)
        }
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2)
            logger.info(f"Configuration saved to {output_path}")
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
    
    def update_setting(self, section: str, key: str, value: Any):
        """
        Update a specific configuration setting
        
        Args:
            section: Configuration section (whisperx, pyannote, etc.)
            key: Setting key
            value: New value
        """
        config_map = {
            "whisperx": self.whisperx_config,
            "pyannote": self.pyannote_config,
            "subtitle": self.subtitle_config,
            "audio": self.audio_config,
            "system": self.system_config
        }
        
        if section in config_map and hasattr(config_map[section], key):
            setattr(config_map[section], key, value)
            logger.info(f"Updated {section}.{key} = {value}")
        else:
            logger.error(f"Invalid configuration setting: {section}.{key}")
    
    def get_memory_info(self) -> Dict[str, Any]:
        """Get system memory information"""
        try:
            import psutil
            memory = psutil.virtual_memory()
            return {
                "total_gb": memory.total / (1024**3),
                "available_gb": memory.available / (1024**3),
                "percent_used": memory.percent,
                "limit_gb": self.system_config.memory_limit_gb
            }
        except ImportError:
            return {"error": "psutil not available"}
    
    def __str__(self) -> str:
        """String representation of configuration"""
        sections = [
            f"WhisperX: {self.whisperx_config.model_size} on {self.get_device('whisperx')}",
            f"Pyannote: {self.pyannote_config.segmentation_model.split('/')[-1]} on {self.get_device('pyannote')}",
            f"Output: {self.system_config.output_dir}",
            f"Language: {self.whisperx_config.language or 'auto'}"
        ]
        return " | ".join(sections)
