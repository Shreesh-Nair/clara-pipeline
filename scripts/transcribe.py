"""Transcribe audio files using Groq Whisper API."""
import logging
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

from utils import save_text, load_text, PROJECT_ROOT

logger = logging.getLogger(__name__)

# Load environment
load_dotenv(PROJECT_ROOT / ".env")


def transcribe_audio(audio_path, output_path=None):
    """
    Transcribe audio file using Groq Whisper API.
    
    Args:
        audio_path: Path to audio file (.m4a, .mp3, .wav, .mp4)
        output_path: Optional path to save transcript. If None, returns text only.
    
    Returns:
        str: Transcript text
    """
    audio_path = Path(audio_path)
    
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    # If output exists and we're being idempotent, just load it
    if output_path and Path(output_path).exists():
        logger.info(f"Transcript already exists: {output_path}")
        return load_text(Path(output_path))
    
    logger.info(f"Transcribing audio: {audio_path.name}")
    
    # Initialize Groq client
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment")
    
    client = Groq(api_key=api_key)
    
    # Open audio file and transcribe
    try:
        with open(audio_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                file=(audio_path.name, audio_file.read()),
                model="whisper-large-v3",
                response_format="text",
                language="en",
                temperature=0.0
            )
        
        transcript_text = transcription.strip()
        
        logger.info(f"Transcription complete. Length: {len(transcript_text)} chars")
        
        # Save if output path provided
        if output_path:
            save_text(transcript_text, Path(output_path))
            logger.info(f"Transcript saved: {output_path}")
        
        return transcript_text
        
    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        raise


def main():
    """Test transcription on sample data."""
    from utils import setup_logging, find_audio_file, PROJECT_ROOT
    
    setup_logging()
    logger.info("=== Transcription Test ===")
    
    # Find sample audio
    demo_dir = PROJECT_ROOT / "data" / "demo" / "case_01"
    audio_file = find_audio_file(demo_dir)
    
    if not audio_file:
        logger.error("No audio file found in data/demo/case_01/")
        print("\n❌ No audio file found. Copy your .m4a file to data/demo/case_01/\n")
        return
    
    # Transcribe
    output_file = demo_dir / "transcript.txt"
    
    print(f"\n📝 Transcribing: {audio_file.name}")
    print(f"   Output: {output_file}\n")
    
    try:
        transcript = transcribe_audio(audio_file, output_file)
        
        # Show preview
        print("=" * 60)
        print("TRANSCRIPT PREVIEW (first 500 chars):")
        print("=" * 60)
        print(transcript[:500])
        if len(transcript) > 500:
            print(f"\n... ({len(transcript) - 500} more characters)")
        print("=" * 60)
        
        print(f"\n✅ Transcription successful!")
        print(f"   Full transcript: {output_file}")
        print(f"   Length: {len(transcript)} characters\n")
        
    except Exception as e:
        print(f"\n❌ Transcription failed: {e}\n")
        raise


if __name__ == "__main__":
    main()