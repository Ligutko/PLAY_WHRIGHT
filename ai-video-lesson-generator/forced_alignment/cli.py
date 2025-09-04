"""
Command Line Interface for AI Video Lesson Generator
====================================================

Professional CLI for forced alignment and subtitle generation
Easy-to-use commands for batch processing and configuration
"""

import asyncio
import click
import logging
from pathlib import Path
from typing import List, Optional
import json
import time

from .aligner import VideoLessonAligner, align_video_lesson
from .config_manager import ConfigManager


def setup_logging(verbose: bool = False):
    """Setup logging configuration"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.option('--config', '-c', type=click.Path(exists=True), help='Configuration file path')
@click.pass_context
def cli(ctx, verbose: bool, config: Optional[str]):
    """AI Video Lesson Generator - Professional Forced Alignment System"""
    setup_logging(verbose)
    ctx.ensure_object(dict)
    ctx.obj['config_file'] = config
    ctx.obj['verbose'] = verbose


@cli.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='Output directory')
@click.option('--language', '-l', help='Audio language (auto-detect if not specified)')
@click.option('--speakers', '-s', is_flag=True, help='Enable speaker diarization')
@click.option('--formats', '-f', multiple=True, default=['srt'], help='Subtitle formats (srt, vtt, ass)')
@click.option('--device', help='Computation device (auto, cpu, cuda)')
@click.option('--model', help='WhisperX model size (tiny, base, small, medium, large, large-v3)')
@click.option('--batch-size', type=int, help='Batch size for processing')
@click.pass_context
def align(ctx, input_file: str, output: Optional[str], language: Optional[str], 
          speakers: bool, formats: List[str], device: Optional[str], 
          model: Optional[str], batch_size: Optional[int]):
    """Align audio/video file and generate subtitles"""
    
    async def run_alignment():
        # Initialize aligner
        aligner = VideoLessonAligner(
            config_file=ctx.obj.get('config_file'),
            language=language
        )
        
        # Override configuration if specified
        if device:
            aligner.config.whisperx_config.device = device
            aligner.config.pyannote_config.device = device
        if model:
            aligner.config.whisperx_config.model_size = model
        if batch_size:
            aligner.config.whisperx_config.batch_size = batch_size
        
        try:
            # Initialize and process
            await aligner.initialize()
            
            click.echo(f"Processing: {input_file}")
            click.echo(f"Configuration: {aligner.get_system_info()['configuration']}")
            
            result = await aligner.align_audio(
                audio_path=input_file,
                output_dir=output,
                subtitle_formats=list(formats),
                include_speakers=speakers,
                advanced_splitting=True
            )
            
            # Display results
            click.echo(f"\nAlignment completed successfully!")
            click.echo(f"Processing time: {result.processing_time:.2f} seconds")
            click.echo(f"Generated {len(result.segments)} subtitle segments")
            if result.language:
                click.echo(f"Detected language: {result.language}")
            if result.confidence:
                click.echo(f"Average confidence: {result.confidence:.3f}")
            if result.speakers:
                click.echo(f"Detected speakers: {', '.join(result.speakers)}")
                
        except Exception as e:
            click.echo(f"Error: {e}", err=True)
            raise click.ClickException(str(e))
        finally:
            await aligner.cleanup()
    
    # Run async function
    asyncio.run(run_alignment())


@cli.command()
@click.argument('input_dir', type=click.Path(exists=True, file_okay=False))
@click.option('--output', '-o', type=click.Path(), help='Output directory')
@click.option('--pattern', '-p', default='*.{wav,mp3,m4a,mp4}', help='File pattern to match')
@click.option('--language', '-l', help='Audio language')
@click.option('--speakers', '-s', is_flag=True, help='Enable speaker diarization')
@click.option('--formats', '-f', multiple=True, default=['srt'], help='Subtitle formats')
@click.option('--parallel', type=int, default=1, help='Number of parallel processes')
@click.pass_context
def batch(ctx, input_dir: str, output: Optional[str], pattern: str,
          language: Optional[str], speakers: bool, formats: List[str], parallel: int):
    """Batch process multiple audio/video files"""
    
    async def run_batch():
        # Find input files
        input_path = Path(input_dir)
        extensions = ['.wav', '.mp3', '.m4a', '.mp4', '.avi', '.mov', '.mkv']
        
        audio_files = []
        for ext in extensions:
            audio_files.extend(input_path.glob(f'**/*{ext}'))
        
        if not audio_files:
            raise click.ClickException(f"No audio/video files found in {input_dir}")
        
        click.echo(f"Found {len(audio_files)} files to process")
        
        # Initialize aligner
        aligner = VideoLessonAligner(
            config_file=ctx.obj.get('config_file'),
            language=language
        )
        
        try:
            await aligner.initialize()
            
            # Process files
            results = await aligner.batch_align(
                audio_files=audio_files,
                output_dir=output,
                subtitle_formats=list(formats),
                include_speakers=speakers
            )
            
            # Display summary
            successful = sum(1 for r in results if not r.metadata or 'error' not in r.metadata)
            failed = len(results) - successful
            
            click.echo(f"\nBatch processing completed!")
            click.echo(f"Successful: {successful}/{len(results)}")
            if failed > 0:
                click.echo(f"Failed: {failed}")
                
        except Exception as e:
            click.echo(f"Error: {e}", err=True)
            raise click.ClickException(str(e))
        finally:
            await aligner.cleanup()
    
    asyncio.run(run_batch())


@cli.command()
@click.option('--output', '-o', default='config.json', help='Output configuration file')
@click.pass_context
def init_config(ctx, output: str):
    """Initialize configuration file with defaults"""
    config = ConfigManager()
    config.save_config(output)
    click.echo(f"Configuration saved to: {output}")


@cli.command()
@click.pass_context
def info(ctx):
    """Show system information and configuration"""
    
    async def show_info():
        aligner = VideoLessonAligner(config_file=ctx.obj.get('config_file'))
        
        try:
            await aligner.initialize()
            info_data = aligner.get_system_info()
            supported = aligner.get_supported_formats()
            
            click.echo("AI Video Lesson Generator - System Information")
            click.echo("=" * 50)
            click.echo(f"Backend: {info_data['backend']}")
            click.echo(f"Device: {info_data['device']}")
            click.echo(f"WhisperX Model: {info_data['whisperx_model']}")
            click.echo(f"Language: {info_data['language']}")
            
            click.echo("\nMemory Information:")
            memory = info_data['memory_info']
            if 'error' not in memory:
                click.echo(f"  Total: {memory['total_gb']:.1f} GB")
                click.echo(f"  Available: {memory['available_gb']:.1f} GB")
                click.echo(f"  Used: {memory['percent_used']:.1f}%")
            
            click.echo("\nSupported Formats:")
            for category, formats in supported.items():
                click.echo(f"  {category.replace('_', ' ').title()}: {', '.join(formats)}")
                
        except Exception as e:
            click.echo(f"Error getting system info: {e}", err=True)
        finally:
            await aligner.cleanup()
    
    asyncio.run(show_info())


@cli.command()
@click.argument('audio_file', type=click.Path(exists=True))
@click.option('--duration', '-d', type=int, default=30, help='Test duration in seconds')
@click.pass_context
def test(ctx, audio_file: str, duration: int):
    """Test alignment on a short audio segment"""
    
    async def run_test():
        click.echo(f"Testing alignment on first {duration} seconds of {audio_file}")
        
        try:
            result = await align_video_lesson(
                audio_path=audio_file,
                output_dir="./test_output",
                subtitle_formats=["srt"]
            )
            
            click.echo("\nTest Results:")
            click.echo(f"Transcription: {result.transcription[:200]}...")
            click.echo(f"Segments: {len(result.segments)}")
            click.echo(f"Processing time: {result.processing_time:.2f} seconds")
            
        except Exception as e:
            click.echo(f"Test failed: {e}", err=True)
            raise click.ClickException(str(e))
    
    asyncio.run(run_test())


@cli.command()
def version():
    """Show version information"""
    click.echo("AI Video Lesson Generator v1.0.0")
    click.echo("Professional Forced Alignment System")
    click.echo("Based on WhisperX and Pyannote Audio")


def main():
    """Main CLI entry point"""
    cli()


if __name__ == '__main__':
    main()
