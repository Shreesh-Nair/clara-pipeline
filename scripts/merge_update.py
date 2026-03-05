"""Merge onboarding updates into existing account memo."""
import logging
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

from utils import (
    setup_logging,
    load_json,
    load_text,
    save_json,
    save_text,
    get_account_dir,
    PROJECT_ROOT,
    timestamp_now
)
from prompts import MERGE_UPDATE_PROMPT
from generate_agent import generate_agent_spec

logger = logging.getLogger(__name__)
load_dotenv(PROJECT_ROOT / ".env")


def merge_onboarding_updates(v1_memo, onboarding_transcript, model="llama-3.3-70b-versatile"):
    """
    Merge onboarding call updates with v1 memo to produce v2.
    
    Args:
        v1_memo: Original account memo dict
        onboarding_transcript: Onboarding call transcript text
        model: Groq model to use
    
    Returns:
        tuple: (updated_memo, changelog)
    """
    logger.info(f"Merging onboarding updates for: {v1_memo.get('account_id')}")
    
    # Prepare prompt
    v1_memo_json = json.dumps(v1_memo, indent=2)
    prompt = MERGE_UPDATE_PROMPT.format(
        v1_memo_json=v1_memo_json,
        onboarding_transcript=onboarding_transcript
    )
    
    # Call Groq
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found")
    
    client = Groq(api_key=api_key)
    
    try:
        logger.info(f"Calling Groq LLM: {model}")
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert at merging configuration updates. Always return valid JSON only."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
            max_tokens=4000,
            response_format={"type": "json_object"}
        )
        
        # Parse response
        raw_json = response.choices[0].message.content
        result = json.loads(raw_json)
        
        updated_memo = result.get("updated_memo", {})
        changelog = result.get("changelog", {})
        
        # Add metadata
        updated_memo["extracted_at"] = timestamp_now()
        updated_memo["extraction_model"] = model
        updated_memo["version"] = "v2"
        
        changelog["updated_at"] = timestamp_now()
        
        logger.info(f"Merge complete. Changes: {len(changelog.get('changes', []))}")
        
        return updated_memo, changelog
        
    except Exception as e:
        logger.error(f"Merge failed: {e}")
        raise


def process_onboarding_call(account_id, onboarding_transcript_path):
    """
    Process onboarding call: load v1 → merge updates → generate v2.
    
    Args:
        account_id: Account identifier
        onboarding_transcript_path: Path to onboarding transcript
    
    Returns:
        dict: Processing results
    """
    logger.info(f"=== Processing Onboarding Call for {account_id} ===")
    
    # Load v1 memo
    v1_dir = get_account_dir(account_id, "v1")
    v1_memo_path = v1_dir / "memo.json"
    
    if not v1_memo_path.exists():
        raise FileNotFoundError(f"v1 memo not found: {v1_memo_path}. Run demo pipeline first.")
    
    v1_memo = load_json(v1_memo_path)
    logger.info(f"Loaded v1 memo: {v1_memo.get('company_name')}")
    
    # Load onboarding transcript
    onboarding_transcript = load_text(Path(onboarding_transcript_path))
    logger.info(f"Loaded onboarding transcript: {len(onboarding_transcript)} chars")
    
    # Merge updates
    v2_memo, changelog = merge_onboarding_updates(v1_memo, onboarding_transcript)
    
    # Create v2 directory
    v2_dir = get_account_dir(account_id, "v2")
    
    # Save v2 memo
    v2_memo_path = v2_dir / "memo.json"
    save_json(v2_memo, v2_memo_path)
    logger.info(f"Saved v2 memo: {v2_memo_path}")
    
    # Save onboarding transcript copy
    transcript_copy = v2_dir / "transcript.txt"
    save_text(onboarding_transcript, transcript_copy)
    
    # Generate v2 agent spec
    v2_agent_spec = generate_agent_spec(v2_memo, version="v2")
    
    # Save v2 agent spec
    v2_agent_spec_path = v2_dir / "agent_spec.json"
    save_json(v2_agent_spec, v2_agent_spec_path)
    logger.info(f"Saved v2 agent spec: {v2_agent_spec_path}")
    
    # Save changelog
    changelog_path = get_account_dir(account_id, "").parent / "changes.json"
    save_json(changelog, changelog_path)
    logger.info(f"Saved changelog: {changelog_path}")
    
    logger.info(f"=== Onboarding Processing Complete ===")
    
    return {
        "account_id": account_id,
        "company_name": v2_memo.get("company_name"),
        "version": "v2",
        "changes_count": len(changelog.get("changes", [])),
        "v2_memo_path": str(v2_memo_path),
        "v2_agent_spec_path": str(v2_agent_spec_path),
        "changelog_path": str(changelog_path)
    }


def main():
    """Test onboarding merge."""
    setup_logging()
    logger.info("=== Onboarding Update Test ===")
    
    # Updated account_id to match what demo created
    account_id = "bens_electric_solutions"
    onboarding_file = PROJECT_ROOT / "data" / "onboarding" / "case_01" / "onboarding_transcript.txt"
    
    if not onboarding_file.exists():
        logger.error(f"Onboarding transcript not found: {onboarding_file}")
        print(f"\n❌ Transcribe onboarding first: python scripts/transcribe_onboarding.py\n")
        return
    
    try:
        result = process_onboarding_call(account_id, onboarding_file)
        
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
        
        # Show changelog summary
        changelog = load_json(Path(result['changelog_path']))
        if changelog.get("changes"):
            print("CHANGES SUMMARY:")
            print("-" * 70)
            for change in changelog["changes"]:
                print(f"  • {change['field']}: {change.get('reason', 'updated')}")
            print("-" * 70 + "\n")
        
    except Exception as e:
        logger.error(f"Onboarding processing failed: {e}", exc_info=True)
        print(f"\n❌ Error: {e}\n")
        raise


if __name__ == "__main__":
    main()