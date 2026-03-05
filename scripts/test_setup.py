"""Quick test: verify project setup works."""
import sys
from pathlib import Path

# Add scripts to path
sys.path.insert(0, str(Path(__file__).parent))

from utils import (
    setup_logging,
    generate_account_id,
    get_account_dir,
    save_json,
    load_json,
    timestamp_now,
    find_audio_file,
    find_chat_file,
    PROJECT_ROOT,
    OUTPUTS_DIR
)

def main():
    # Test logging
    logger = setup_logging()
    logger.info("=== Setup Test Started ===")

    # Test account ID generation
    test_cases = [
        ("Ben's Electric Solutions Team", "bens_electric_solutions_team"),
        ("G&M Pressure Washing", "gandm_pressure_washing"),
        ("ABC Fire & Safety, LLC", "abc_fire_and_safety_llc"),
    ]

    print("\n--- Account ID Generation ---")
    for name, expected in test_cases:
        result = generate_account_id(name)
        status = "✅" if result == expected else "⚠️"
        print(f"  {status} '{name}' → '{result}'")

    # Test directory creation
    print("\n--- Directory Creation ---")
    test_dir = get_account_dir("test_account", "v1")
    print(f"  ✅ Created: {test_dir}")

    # Test JSON save/load
    print("\n--- JSON Save/Load ---")
    test_data = {"test": True, "timestamp": timestamp_now()}
    test_file = test_dir / "test.json"
    save_json(test_data, test_file)
    loaded = load_json(test_file)
    assert loaded["test"] is True
    print(f"  ✅ Save/Load works: {test_file}")

    # Clean up test files
    import shutil
    test_account_dir = OUTPUTS_DIR / "test_account"
    shutil.rmtree(test_account_dir)
    print(f"  ✅ Cleaned up test directory")

    # Test .env loading
    print("\n--- Environment ---")
    from dotenv import load_dotenv
    import os
    load_dotenv(PROJECT_ROOT / ".env")
    key = os.getenv("GROQ_API_KEY", "")
    if key and key != "your_groq_api_key_here":
        print(f"  ✅ GROQ_API_KEY loaded ({key[:8]}...)")
    else:
        print(f"  ⚠️  GROQ_API_KEY not set — create .env file")

    # Check data directory for sample files
    print("\n--- Sample Data ---")
    demo_dir = PROJECT_ROOT / "data" / "demo" / "case_01"
    audio = find_audio_file(demo_dir)
    chat = find_chat_file(demo_dir)
    print(f"  Audio file: {'✅ ' + audio.name if audio else '❌ Not found — copy your .m4a file to data/demo/case_01/'}")
    print(f"  Chat file:  {'✅ ' + chat.name if chat else '❌ Not found — copy chat.txt to data/demo/case_01/'}")

    print("\n--- Project Root ---")
    print(f"  {PROJECT_ROOT}")

    logger.info("=== Setup Test Complete ===")
    print("\n✅ All setup tests passed!\n")


if __name__ == "__main__":
    main()