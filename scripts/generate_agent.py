"""Generate Retell Agent Spec from Account Memo using Groq LLM."""
import logging
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

from utils import (
    setup_logging,
    load_json,
    save_json,
    PROJECT_ROOT,
    timestamp_now
)
from prompts import GENERATE_AGENT_PROMPT

logger = logging.getLogger(__name__)
load_dotenv(PROJECT_ROOT / ".env")


def generate_agent_spec(memo, version="v1", model="llama-3.3-70b-versatile"):
    """
    Generate Retell Agent Spec from Account Memo.
    
    Args:
        memo: Account memo dict
        version: Agent version (v1, v2)
        model: Groq model to use
    
    Returns:
        dict: Retell Agent Spec JSON
    """
    logger.info(f"Generating agent spec {version} for: {memo.get('account_id')}")
    
    # Prepare memo as JSON string for prompt
    memo_json = json.dumps(memo, indent=2)
    
    prompt = GENERATE_AGENT_PROMPT.format(memo_json=memo_json)
    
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
                    "content": "You are an expert at creating system prompts for AI voice agents. Always return valid JSON only."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=4000,
            response_format={"type": "json_object"}
        )
        
        # Parse response
        raw_json = response.choices[0].message.content
        agent_spec = json.loads(raw_json)
        
        # Add metadata
        agent_spec["version"] = version
        agent_spec["generated_at"] = timestamp_now()
        agent_spec["generation_model"] = model
        agent_spec["account_id"] = memo.get("account_id")
        
        logger.info(f"Agent spec generation complete: {agent_spec.get('agent_name')}")
        
        return agent_spec
        
    except Exception as e:
        logger.error(f"Agent spec generation failed: {e}")
        raise


def main():
    """Test agent spec generation on extracted memo."""
    setup_logging()
    logger.info("=== Agent Spec Generation Test ===")
    
    # Load the memo we just created
    demo_dir = PROJECT_ROOT / "data" / "demo" / "case_01"
    memo_file = demo_dir / "memo_test.json"
    
    if not memo_file.exists():
        logger.error(f"Memo not found: {memo_file}")
        print("\n❌ Run extraction first: python scripts/extract_memo.py\n")
        return
    
    memo = load_json(memo_file)
    
    print(f"\n📋 Input Memo:")
    print(f"   Account: {memo.get('account_id')}")
    print(f"   Company: {memo.get('company_name')}")
    print()
    
    # Generate agent spec
    try:
        agent_spec = generate_agent_spec(memo, version="v1")
        
        # Save
        output_file = demo_dir / "agent_spec_test.json"
        save_json(agent_spec, output_file)
        
        # Display key parts
        print("=" * 70)
        print("GENERATED AGENT SPEC:")
        print("=" * 70)
        print(f"Agent Name: {agent_spec.get('agent_name')}")
        print(f"Version: {agent_spec.get('version')}")
        print()
        print("SYSTEM PROMPT (first 1000 chars):")
        print("-" * 70)
        system_prompt = agent_spec.get('system_prompt', '')
        print(system_prompt[:1000])
        if len(system_prompt) > 1000:
            print(f"\n... ({len(system_prompt) - 1000} more characters)")
        print("-" * 70)
        print()
        print("VARIABLES:")
        print(json.dumps(agent_spec.get('variables', {}), indent=2))
        print()
        print("TRANSFER PROTOCOL:")
        print(json.dumps(agent_spec.get('transfer_protocol', {}), indent=2))
        print("=" * 70)
        
        print(f"\n✅ Agent spec generation successful!")
        print(f"   Saved to: {output_file}")
        print(f"   System prompt length: {len(system_prompt)} chars\n")
        
    except Exception as e:
        print(f"\n❌ Agent spec generation failed: {e}\n")
        raise


if __name__ == "__main__":
    main()