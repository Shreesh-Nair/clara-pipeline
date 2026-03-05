"""Main pipeline orchestrator for Clara automation."""
import logging
import argparse
from pathlib import Path

from utils import (
    setup_logging,
    find_audio_file,
    find_chat_file,
    get_account_dir,
    save_json,
    save_text,
    load_text,
    PROJECT_ROOT
)
from transcribe import transcribe_audio
from extract_memo import extract_account_memo
from generate_agent import generate_agent_spec
from task_tracker import create_task, update_task
from merge_update import process_onboarding_call

logger = logging.getLogger(__name__)


def process_demo_call(input_dir, output_version="v1"):
    """
    Process a demo call: transcribe → extract memo → generate agent spec.
    
    Args:
        input_dir: Path to directory with audio file and optional chat.txt
        output_version: Version to save as (default v1)
    
    Returns:
        dict: Processing results with account_id, paths, etc.
    """
    input_dir = Path(input_dir)
    
    logger.info(f"=== Processing Demo Call: {input_dir.name} ===")
    
    # Step 1: Find input files
    audio_file = find_audio_file(input_dir)
    chat_file = find_chat_file(input_dir)
    
    # Check if we have audio OR transcript
    transcript_file = input_dir / "demo_transcript.txt"
    if not transcript_file.exists():
        transcript_file = input_dir / "transcript.txt"
    
    if not audio_file and not transcript_file.exists():
        raise FileNotFoundError(f"No audio or transcript file found in {input_dir}")
    
    # Step 2: Get transcript
    if transcript_file.exists():
        logger.info(f"Using existing transcript: {transcript_file.name}")
        transcript = load_text(transcript_file)
    else:
        logger.info(f"Audio: {audio_file.name}")
        transcript_path = input_dir / "transcript.txt"
        transcript = transcribe_audio(audio_file, transcript_path)
    
    if chat_file:
        logger.info(f"Chat: {chat_file.name}")
    
    # Step 3: Load chat if exists
    chat_text = load_text(chat_file) if chat_file else None
    
    # Step 4: Extract Account Memo
    memo = extract_account_memo(transcript, chat_text)
    account_id = memo.get("account_id")
    
    if not account_id:
        raise ValueError("Failed to extract account_id from memo")
    
    logger.info(f"Account ID: {account_id}")
    
    # Step 5: Create output directory
    output_dir = get_account_dir(account_id, output_version)
    
    # Step 6: Save memo
    memo_path = output_dir / "memo.json"
    save_json(memo, memo_path)
    logger.info(f"Saved memo: {memo_path}")
    
    # Step 7: Save transcript copy
    transcript_copy = output_dir / "transcript.txt"
    save_text(transcript, transcript_copy)
    
    # Step 8: Generate Agent Spec
    agent_spec = generate_agent_spec(memo, version=output_version)
    
    # Step 9: Save agent spec
    agent_spec_path = output_dir / "agent_spec.json"
    save_json(agent_spec, agent_spec_path)
    logger.info(f"Saved agent spec: {agent_spec_path}")
    
    # Step 10: Create task tracker entry
    task = create_task(
        account_id=account_id,
        task_type="demo_processed",
        status="completed",
        details={
            "company_name": memo.get("company_name"),
            "version": output_version,
            "output_dir": str(output_dir)
        }
    )
    
    logger.info(f"=== Demo Call Processing Complete ===")
    
    return {
        "account_id": account_id,
        "company_name": memo.get("company_name"),
        "version": output_version,
        "memo_path": str(memo_path),
        "agent_spec_path": str(agent_spec_path),
        "output_dir": str(output_dir)
    }


def process_onboarding_pipeline(input_dir, account_id):
    """
    Process onboarding call: transcribe → merge with v1 → generate v2.
    
    Args:
        input_dir: Path to directory with onboarding audio/transcript
        account_id: Existing account ID from demo
    
    Returns:
        dict: Processing results
    """
    input_dir = Path(input_dir)
    
    logger.info(f"=== Processing Onboarding Call: {input_dir.name} ===")
    
    # Step 1: Find input files
    audio_file = find_audio_file(input_dir)
    transcript_file = input_dir / "onboarding_transcript.txt"
    
    if not transcript_file.exists() and not audio_file:
        raise FileNotFoundError(f"No audio or transcript file found in {input_dir}")
    
    # Step 2: Get transcript
    if transcript_file.exists():
        logger.info(f"Using existing transcript: {transcript_file.name}")
    else:
        logger.info(f"Transcribing audio: {audio_file.name}")
        transcript_file = input_dir / "onboarding_transcript.txt"
        transcribe_audio(audio_file, transcript_file)
    
    # Step 3: Process onboarding (merge with v1)
    result = process_onboarding_call(account_id, transcript_file)
    
    # Step 4: Update task tracker
    create_task(
        account_id=account_id,
        task_type="onboarding_processed",
        status="completed",
        details={
            "company_name": result.get("company_name"),
            "version": "v2",
            "changes_count": result.get("changes_count")
        }
    )
    
    logger.info(f"=== Onboarding Call Processing Complete ===")
    
    return result


def batch_process():
    """
    Batch process all demo and onboarding calls in data/ folders.
    """
    logger.info("=== Batch Processing Mode ===")
    
    data_dir = PROJECT_ROOT / "data"
    demo_dir = data_dir / "demo"
    onboarding_dir = data_dir / "onboarding"
    
    results = {
        "demo": [],
        "onboarding": [],
        "errors": []
    }
    
    # Process all demo calls
    if demo_dir.exists():
        for case_dir in sorted(demo_dir.iterdir()):
            if case_dir.is_dir():
                try:
                    logger.info(f"Processing demo: {case_dir.name}")
                    result = process_demo_call(case_dir)
                    results["demo"].append(result)
                except Exception as e:
                    logger.error(f"Demo processing failed for {case_dir.name}: {e}")
                    results["errors"].append({
                        "type": "demo",
                        "case": case_dir.name,
                        "error": str(e)
                    })
    
    # Process all onboarding calls
    if onboarding_dir.exists():
        for case_dir in sorted(onboarding_dir.iterdir()):
            if case_dir.is_dir():
                # Try to find matching account_id from demo results
                # Assume same case number (e.g., case_01 demo → case_01 onboarding)
                matching_demo = next(
                    (r for r in results["demo"] if case_dir.name in r.get("output_dir", "")),
                    None
                )
                
                if matching_demo:
                    account_id = matching_demo["account_id"]
                    try:
                        logger.info(f"Processing onboarding: {case_dir.name} for {account_id}")
                        result = process_onboarding_pipeline(case_dir, account_id)
                        results["onboarding"].append(result)
                    except Exception as e:
                        logger.error(f"Onboarding processing failed for {case_dir.name}: {e}")
                        results["errors"].append({
                            "type": "onboarding",
                            "case": case_dir.name,
                            "error": str(e)
                        })
                else:
                    logger.warning(f"No matching demo found for onboarding {case_dir.name}")
    
    return results


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Clara Pipeline - Demo Call to Agent Spec Automation"
    )
    
    parser.add_argument(
        "mode",
        choices=["demo", "onboarding", "batch"],
        help="Pipeline mode: demo (process demo call), onboarding (update existing account), batch (process all)"
    )
    
    parser.add_argument(
        "--input",
        type=str,
        help="Input directory containing audio/transcript files"
    )
    
    parser.add_argument(
        "--account",
        type=str,
        help="Account ID (required for onboarding mode)"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging()
    
    if args.mode == "demo":
        if not args.input:
            print("Error: --input required for demo mode")
            return 1
        
        try:
            result = process_demo_call(args.input)
            
            print("\n" + "=" * 70)
            print("✅ DEMO CALL PROCESSED SUCCESSFULLY")
            print("=" * 70)
            print(f"Account ID:    {result['account_id']}")
            print(f"Company:       {result['company_name']}")
            print(f"Version:       {result['version']}")
            print(f"Output Dir:    {result['output_dir']}")
            print(f"Memo:          {result['memo_path']}")
            print(f"Agent Spec:    {result['agent_spec_path']}")
            print("=" * 70 + "\n")
            
            return 0
            
        except Exception as e:
            logger.error(f"Demo processing failed: {e}", exc_info=True)
            print(f"\n❌ Error: {e}\n")
            return 1
    
    elif args.mode == "onboarding":
        if not args.input:
            print("Error: --input required for onboarding mode")
            return 1
        if not args.account:
            print("Error: --account required for onboarding mode")
            return 1
        
        try:
            result = process_onboarding_pipeline(args.input, args.account)
            
            print("\n" + "=" * 70)
            print("✅ ONBOARDING CALL PROCESSED SUCCESSFULLY")
            print("=" * 70)
            print(f"Account ID:     {result['account_id']}")
            print(f"Company:        {result['company_name']}")
            print(f"Version:        {result['version']}")
            print(f"Changes Made:   {result['changes_count']}")
            print(f"v2 Memo:        {result['v2_memo_path']}")
            print(f"v2 Agent Spec:  {result['v2_agent_spec_path']}")
            print(f"Changelog:      {result['changelog_path']}")
            print("=" * 70 + "\n")
            
            return 0
            
        except Exception as e:
            logger.error(f"Onboarding processing failed: {e}", exc_info=True)
            print(f"\n❌ Error: {e}\n")
            return 1
    
    elif args.mode == "batch":
        try:
            results = batch_process()
            
            print("\n" + "=" * 70)
            print("✅ BATCH PROCESSING COMPLETE")
            print("=" * 70)
            print(f"Demo calls processed:       {len(results['demo'])}")
            print(f"Onboarding calls processed: {len(results['onboarding'])}")
            print(f"Errors:                     {len(results['errors'])}")
            print("=" * 70)
            
            if results['demo']:
                print("\nDemo Results:")
                for r in results['demo']:
                    print(f"  ✅ {r['account_id']} → {r['output_dir']}")
            
            if results['onboarding']:
                print("\nOnboarding Results:")
                for r in results['onboarding']:
                    print(f"  ✅ {r['account_id']} v2 → {r['changes_count']} changes")
            
            if results['errors']:
                print("\n⚠️  Errors:")
                for e in results['errors']:
                    print(f"  ❌ {e['type']} {e['case']}: {e['error']}")
            
            print()
            return 0
            
        except Exception as e:
            logger.error(f"Batch processing failed: {e}", exc_info=True)
            print(f"\n❌ Error: {e}\n")
            return 1


if __name__ == "__main__":
    exit(main())