"""Transcribe onboarding audio."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from utils import setup_logging, find_audio_file, PROJECT_ROOT
from transcribe import transcribe_audio

def main():
    setup_logging()
    
    onboarding_dir = PROJECT_ROOT / "data" / "onboarding" / "case_01"
    onboarding_dir.mkdir(parents=True, exist_ok=True)
    
    # Find audio
    audio_file = find_audio_file(onboarding_dir)
    
    if not audio_file:
        print("❌ No audio file found in data/onboarding/case_01/")
        print("Run: copy data\\demo\\case_01\\audio1975518882.m4a data\\onboarding\\case_01\\")
        return
    
    print(f"\n🎙️ Transcribing onboarding audio: {audio_file.name}\n")
    
    output_file = onboarding_dir / "onboarding_transcript.txt"
    transcript = transcribe_audio(audio_file, output_file)
    
    print("=" * 70)
    print("ONBOARDING TRANSCRIPT PREVIEW (first 500 chars):")
    print("=" * 70)
    print(transcript[:500])
    if len(transcript) > 500:
        print(f"\n... ({len(transcript) - 500} more characters)")
    print("=" * 70)
    
    print(f"\n✅ Onboarding transcript saved to: {output_file}")
    print(f"   Length: {len(transcript)} characters\n")

if __name__ == "__main__":
    main()