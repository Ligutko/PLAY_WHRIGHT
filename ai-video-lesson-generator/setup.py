"""
AI Video Lesson Generator - Setup Configuration
===============================================

Professional setup script for forced alignment system
Based on extracted WhisperX and Pyannote components
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements_path = Path(__file__).parent / "requirements.txt"
if requirements_path.exists():
    with open(requirements_path, 'r', encoding='utf-8') as f:
        requirements = [
            line.strip() 
            for line in f.readlines() 
            if line.strip() and not line.startswith('#') and not line.startswith('-')
        ]
else:
    requirements = [
        "torch>=2.0.0",
        "torchaudio>=2.0.0",
        "transformers>=4.30.0",
        "numpy>=1.21.0",
        "librosa>=0.10.0",
        "openai-whisper>=20230314",
        "pyannote-audio>=3.1.0",
        "pydub>=0.25.1",
        "click>=8.1.0",
        "pyyaml>=6.0"
    ]

setup(
    name="ai-video-lesson-generator",
    version="1.0.0",
    author="AI Video Lesson Team",
    author_email="team@aivideolesson.ai",
    description="Professional forced alignment system for video lesson subtitles",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/aivideolesson/ai-video-lesson-generator",
    
    packages=find_packages(),
    include_package_data=True,
    
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Education",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Video",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    
    python_requires=">=3.8",
    install_requires=requirements,
    
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ],
        "enhanced": [
            "webrtcvad>=2.0.10",
            "noisereduce>=3.0.0",
            "auditok>=0.2.0",
        ],
        "jupyter": [
            "jupyter>=1.0.0",
            "ipywidgets>=8.0.0",
        ]
    },
    
    entry_points={
        "console_scripts": [
            "video-lesson-align=forced_alignment.cli:main",
        ],
    },
    
    package_data={
        "forced_alignment": [
            "config/*.json",
            "models/*.yaml",
        ],
    },
    
    project_urls={
        "Bug Reports": "https://github.com/aivideolesson/ai-video-lesson-generator/issues",
        "Source": "https://github.com/aivideolesson/ai-video-lesson-generator",
        "Documentation": "https://aivideolesson.readthedocs.io/",
    },
    
    keywords=[
        "forced alignment",
        "speech recognition",
        "subtitle generation",
        "video processing",
        "whisper",
        "pyannote",
        "speaker diarization",
        "AI",
        "machine learning",
        "education technology"
    ],
    
    zip_safe=False,
)
