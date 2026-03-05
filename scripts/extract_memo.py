"""Extract Account Memo from transcript using Groq LLM."""
import logging
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

from utils import (
    setup_logging,
    load_text,
    save_json,
    generate_account_id,
    PROJECT_ROOT,
    timestamp_now
)
from prompts import EXTRACT_MEMO_PROMPT, EXTRACT_MEMO_WITH_CHAT_PROMPT

logger = logging.getLogger(__name__)
load_dotenv(PROJECT_ROOT / ".env")


def preprocess_long_transcript(transcript, max_chars=30000):
    """
    If transcript is too long, extract key segments.
    Focus on business details, skip filler conversation.
    """
    if len(transcript) <= max_chars:
        return transcript
    
    logger.warning(f"Transcript too long ({len(transcript)} chars). Creating summary...")
    
    # Strategy: Take beginning (intro/context) + middle chunks + end (conclusion)
    chunk_size = max_chars // 3
    
    beginning = transcript[:chunk_size]
    middle_start = len(transcript) // 2 - chunk_size // 2
    middle = transcript[middle_start:middle_start + chunk_size]
    end = transcript[-chunk_size:]
    
    summarized = f"""[BEGINNING OF CALL]\n{beginning}\n\n[MIDDLE SECTION]\n{middle}\n\n[END OF CALL]\n{end}"""
    
    logger.info(f"Transcript summarized: {len(summarized)} chars")
    return summarized


def extract_account_memo(transcript_text, chat_text=None, model="llama-3.3-70b-versatile"):
    """
    Extract structured account memo from transcript using Groq LLM.
    
    Args:
        transcript_text: Full transcript string
        chat_text: Optional meeting chat content
        model: Groq model to use
    
    Returns:
        dict: Account memo JSON
    """
    logger.info("Extracting account memo from transcript...")
    
    # Preprocess if too long
    transcript_text = preprocess_long_transcript(transcript_text, max_chars=30000)
    
    # Build prompt
    chat_context = ""
    if chat_text and chat_text.strip():
        chat_context = EXTRACT_MEMO_WITH_CHAT_PROMPT.format(
            chat_content=chat_text
        )
    
    prompt = EXTRACT_MEMO_PROMPT.format(
        transcript=transcript_text,
        chat_context=chat_context
    )
    
    # Call Groq
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment")
    
    client = Groq(api_key=api_key)
    
    try:
        logger.info(f"Calling Groq LLM: {model}")
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert at extracting structured data from transcripts. Always return valid JSON only."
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
        memo = json.loads(raw_json)
        
        # Generate account_id if not present or auto-generated
        if "company_name" in memo and memo["company_name"]:
            memo["account_id"] = generate_account_id(memo["company_name"])
        
        # Add metadata
        memo["extracted_at"] = timestamp_now()
        memo["extraction_model"] = model
        
        logger.info(f"Extraction complete. Account: {memo.get('account_id', 'unknown')}")
        
        return memo
        
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        raise


def main():
    """Test extraction on sample data."""
    setup_logging()
    logger.info("=== Account Memo Extraction Test ===")
    
    # Load sample transcript and chat
    demo_dir = PROJECT_ROOT / "data" / "demo" / "case_01"
    transcript_file = demo_dir / "transcript.txt"
    chat_file = demo_dir / "chat.txt"
    
    if not transcript_file.exists():
        logger.error(f"Transcript not found: {transcript_file}")
        print("\n❌ Run transcription first: python scripts/transcribe.py\n")
        return
    
    transcript = load_text(transcript_file)
    chat = load_text(chat_file) if chat_file.exists() else None
    
    print(f"\n📄 Input:")
    print(f"   Transcript: {len(transcript)} chars")
    if chat:
        print(f"   Chat: {len(chat)} chars")
    print()
    
    # Extract
    try:
        memo = extract_account_memo(transcript, chat)
        
        # Save
        output_file = demo_dir / "memo_test.json"
        save_json(memo, output_file)
        
        # Display
        print("=" * 60)
        print("EXTRACTED ACCOUNT MEMO:")
        print("=" * 60)
        print(json.dumps(memo, indent=2))
        print("=" * 60)
        
        print(f"\n✅ Extraction successful!")
        print(f"   Account ID: {memo.get('account_id')}")
        print(f"   Company: {memo.get('company_name')}")
        print(f"   Saved to: {output_file}\n")
        
        # Validation check
        required_fields = [
            "account_id", "company_name", "business_hours", 
            "services_supported", "emergency_definition",
            "questions_or_unknowns"
        ]
        missing = [f for f in required_fields if f not in memo]
        if missing:
            print(f"⚠️  Missing required fields: {missing}\n")
        
    except Exception as e:
        print(f"\n❌ Extraction failed: {e}\n")
        raise


if __name__ == "__main__":
    main()