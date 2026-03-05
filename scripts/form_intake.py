"""Process onboarding form submissions."""
import logging
import json
from pathlib import Path

from utils import (
    setup_logging,
    load_json,
    save_json,
    get_account_dir,
    PROJECT_ROOT,
    timestamp_now
)
from generate_agent import generate_agent_spec

logger = logging.getLogger(__name__)


def merge_form_data(v1_memo, form_data):
    """
    Merge structured form data with v1 memo.
    
    Args:
        v1_memo: Original v1 memo dict
        form_data: Structured form data dict
    
    Returns:
        tuple: (updated_memo, changelog)
    """
    logger.info("Merging form data with v1 memo...")
    
    updated_memo = v1_memo.copy()
    changes = []
    fields_added = []
    
    # Direct field mappings
    field_map = {
        "business_hours": "business_hours",
        "office_address": "office_address",
        "primary_contact": "primary_contact",
        "services_supported": "services_supported",
        "emergency_definition": "emergency_definition",
        "emergency_routing_rules": "emergency_routing_rules",
        "non_emergency_routing_rules": "non_emergency_routing_rules",
        "call_transfer_rules": "call_transfer_rules",
        "integration_constraints": "integration_constraints",
        "after_hours_flow_summary": "after_hours_flow_summary",
        "office_hours_flow_summary": "office_hours_flow_summary",
    }
    
    # Merge each field
    for form_key, memo_key in field_map.items():
        if form_key in form_data and form_data[form_key]:
            old_value = updated_memo.get(memo_key)
            new_value = form_data[form_key]
            
            # Deep merge for nested objects
            if isinstance(old_value, dict) and isinstance(new_value, dict):
                merged = {**old_value, **new_value}
                updated_memo[memo_key] = merged
                
                if old_value != merged:
                    changes.append({
                        "field": memo_key,
                        "old_value": old_value,
                        "new_value": merged,
                        "reason": "updated from onboarding form"
                    })
            else:
                updated_memo[memo_key] = new_value
                
                if old_value is None or old_value == "" or old_value == []:
                    fields_added.append(memo_key)
                
                if old_value != new_value:
                    changes.append({
                        "field": memo_key,
                        "old_value": old_value,
                        "new_value": new_value,
                        "reason": "specified in onboarding form"
                    })
    
    # Update questions_or_unknowns (remove what was answered)
    if "questions_or_unknowns" in updated_memo:
        remaining = []
        for q in updated_memo.get("questions_or_unknowns", []):
            # Check if this question was answered in form
            answered = any(
                str(form_data.get(k, "")).lower() in q.lower()
                for k in form_data.keys()
            )
            if not answered:
                remaining.append(q)
        
        if remaining != updated_memo.get("questions_or_unknowns", []):
            changes.append({
                "field": "questions_or_unknowns",
                "old_value": updated_memo.get("questions_or_unknowns", []),
                "new_value": remaining,
                "reason": "questions answered in form"
            })
            updated_memo["questions_or_unknowns"] = remaining
    
    # Add metadata
    updated_memo["version"] = "v2"
    updated_memo["extracted_at"] = timestamp_now()
    
    # Create changelog
    changelog = {
        "version": "v2",
        "updated_at": timestamp_now(),
        "source": "onboarding_form",
        "changes": changes,
        "fields_added": fields_added,
        "fields_removed": [],
        "summary": f"Updated {len(changes)} fields from onboarding form submission"
    }
    
    logger.info(f"Form merge complete. Changes: {len(changes)}")
    
    return updated_memo, changelog


def process_onboarding_form(account_id, form_file):
    """
    Process onboarding form: load v1 → merge form data → generate v2.
    
    Args:
        account_id: Account identifier
        form_file: Path to form data JSON file
    
    Returns:
        dict: Processing results
    """
    logger.info(f"=== Processing Onboarding Form for {account_id} ===")
    
    # Load v1 memo
    v1_dir = get_account_dir(account_id, "v1")
    v1_memo_path = v1_dir / "memo.json"
    
    if not v1_memo_path.exists():
        raise FileNotFoundError(f"v1 memo not found: {v1_memo_path}. Run demo pipeline first.")
    
    v1_memo = load_json(v1_memo_path)
    logger.info(f"Loaded v1 memo: {v1_memo.get('company_name')}")
    
    # Load form data
    form_data = load_json(Path(form_file))
    logger.info(f"Loaded form data: {len(form_data)} fields")
    
    # Merge
    v2_memo, changelog = merge_form_data(v1_memo, form_data)
    
    # Create v2 directory
    v2_dir = get_account_dir(account_id, "v2")
    
    # Save v2 memo
    v2_memo_path = v2_dir / "memo.json"
    save_json(v2_memo, v2_memo_path)
    logger.info(f"Saved v2 memo: {v2_memo_path}")
    
    # Copy form data
    form_copy = v2_dir / "onboarding_form.json"
    save_json(form_data, form_copy)
    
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
    
    logger.info(f"=== Onboarding Form Processing Complete ===")
    
    return {
        "account_id": account_id,
        "company_name": v2_memo.get("company_name"),
        "version": "v2",
        "source": "form",
        "changes_count": len(changelog.get("changes", [])),
        "v2_memo_path": str(v2_memo_path),
        "v2_agent_spec_path": str(v2_agent_spec_path),
        "changelog_path": str(changelog_path)
    }


def main():
    """Test form intake."""
    setup_logging()
    logger.info("=== Form Intake Test ===")
    
    # Create a sample form
    sample_form = {
        "business_hours": {
            "timezone": "America/Denver",
            "schedule": [
                {
                    "days": "Monday-Friday",
                    "start": "08:30",
                    "end": "17:00"
                }
            ]
        },
        "office_address": "123 Main St, Calgary, AB T2E 1A1",
        "primary_contact": {
            "name": "Ben",
            "phone": "403-555-1234",
            "email": "info@benselectricsolutions.com"
        },
        "emergency_routing_rules": {
            "description": "Transfer to Ben's cell",
            "transfer_to": "403-555-7890",
            "fallback": "Take message, assure callback within 30 minutes"
        }
    }
    
    # Save sample form
    form_file = PROJECT_ROOT / "data" / "onboarding" / "case_01" / "sample_form.json"
    form_file.parent.mkdir(parents=True, exist_ok=True)
    save_json(sample_form, form_file)
    
    print(f"\n📋 Created sample form: {form_file}\n")
    
    # Process it
    account_id = "bens_electric_solutions"
    
    try:
        result = process_onboarding_form(account_id, form_file)
        
        print("=" * 70)
        print("✅ FORM PROCESSED SUCCESSFULLY")
        print("=" * 70)
        print(f"Account ID:     {result['account_id']}")
        print(f"Changes Made:   {result['changes_count']}")
        print(f"v2 Memo:        {result['v2_memo_path']}")
        print(f"Changelog:      {result['changelog_path']}")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        raise


if __name__ == "__main__":
    main()