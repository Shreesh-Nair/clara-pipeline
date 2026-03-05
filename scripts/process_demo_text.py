"""Process demo call from text transcript (no audio)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from utils import setup_logging, load_text, save_text, get_account_dir, save_json, PROJECT_ROOT
from extract_memo import extract_account_memo
from generate_agent import generate_agent_spec
from task_tracker import create_task

def main():
    setup_logging()
    
    # You'll paste your demo transcript here or load from file
    demo_dir = PROJECT_ROOT / "data" / "demo" / "case_01"
    demo_transcript_file = demo_dir / "demo_transcript.txt"
    
    if not demo_transcript_file.exists():
        print(f"\n❌ Create demo transcript at: {demo_transcript_file}")
        print("\nPaste your 'Speaker 1/2/3' transcript there.\n")
        return
    
    transcript = load_text(demo_transcript_file)
    
    print(f"📄 Processing demo transcript ({len(transcript)} chars)\n")
    
    # Extract memo
    memo = extract_account_memo(transcript, chat_text=None)
    account_id = memo.get("account_id")
    
    print(f"Account ID: {account_id}")
    print(f"Company: {memo.get('company_name')}\n")
    
    # Save to v1_demo folder (separate from onboarding-based v1)
    output_dir = get_account_dir(account_id, "v1")
    
    # Save files
    save_json(memo, output_dir / "memo.json")
    save_text(transcript, output_dir / "transcript.txt")
    
    # Generate agent spec
    agent_spec = generate_agent_spec(memo, version="v1")
    save_json(agent_spec, output_dir / "agent_spec.json")
    
    print(f"✅ Demo processed → {output_dir}\n")
    
    # Show what's missing (should flag lots of unknowns since it's just a demo)
    unknowns = memo.get("questions_or_unknowns", [])
    if unknowns:
        print("⚠️  Missing information (to be filled in onboarding):")
        for u in unknowns:
            print(f"   - {u}")
        print()

if __name__ == "__main__":
    main()