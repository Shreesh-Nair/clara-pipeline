"""Generate HTML diff viewer for v1 vs v2 comparison."""
import logging
import json
from pathlib import Path

from utils import setup_logging, load_json, get_account_dir, PROJECT_ROOT

logger = logging.getLogger(__name__)


def generate_html_diff(account_id):
    """
    Generate HTML diff page comparing v1 and v2 memos.
    
    Args:
        account_id: Account identifier
    
    Returns:
        Path: Path to generated HTML file
    """
    logger.info(f"Generating diff viewer for {account_id}")
    
    # Load v1 and v2 memos
    v1_path = get_account_dir(account_id, "v1") / "memo.json"
    v2_path = get_account_dir(account_id, "v2") / "memo.json"
    changelog_path = get_account_dir(account_id, "").parent / "changes.json"
    
    if not v1_path.exists():
        raise FileNotFoundError(f"v1 memo not found: {v1_path}")
    if not v2_path.exists():
        raise FileNotFoundError(f"v2 memo not found: {v2_path}")
    
    v1_memo = load_json(v1_path)
    v2_memo = load_json(v2_path)
    changelog = load_json(changelog_path) if changelog_path.exists() else {}
    
    # Generate HTML
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Diff Viewer: {account_id}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 10px;
        }}
        .summary {{
            background: #e8f5e9;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .comparison {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }}
        .version {{
            background: #fafafa;
            padding: 20px;
            border-radius: 5px;
        }}
        .version h2 {{
            margin-top: 0;
            color: #555;
        }}
        .v1 {{
            border-left: 4px solid #2196F3;
        }}
        .v2 {{
            border-left: 4px solid #4CAF50;
        }}
        pre {{
            background: #f5f5f5;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            font-size: 13px;
            line-height: 1.5;
        }}
        .change {{
            background: #fff3cd;
            padding: 10px;
            margin: 10px 0;
            border-left: 4px solid #ffc107;
            border-radius: 3px;
        }}
        .change strong {{
            color: #856404;
        }}
        .added {{
            background: #d4edda;
            border-left-color: #28a745;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Account Diff Viewer: {v1_memo.get('company_name', account_id)}</h1>
        
        <div class="summary">
            <strong>Account ID:</strong> {account_id}<br>
            <strong>Changes:</strong> {len(changelog.get('changes', []))} fields updated<br>
            <strong>Summary:</strong> {changelog.get('summary', 'v1 → v2 update')}
        </div>
        
        <h2>Changes</h2>
        {''.join(f'''
        <div class="change {('added' if c['field'] in changelog.get('fields_added', []) else '')}">
            <strong>{c['field']}</strong><br>
            <em>Reason:</em> {c.get('reason', 'updated')}<br>
            <em>Old:</em> <code>{json.dumps(c.get('old_value'))}</code><br>
            <em>New:</em> <code>{json.dumps(c.get('new_value'))}</code>
        </div>
        ''' for c in changelog.get('changes', []))}
        
        <h2>Full Comparison</h2>
        <div class="comparison">
            <div class="version v1">
                <h2>v1 (Demo Call)</h2>
                <pre>{json.dumps(v1_memo, indent=2)}</pre>
            </div>
            <div class="version v2">
                <h2>v2 (Onboarding)</h2>
                <pre>{json.dumps(v2_memo, indent=2)}</pre>
            </div>
        </div>
    </div>
</body>
</html>"""
    
    # Save HTML
    output_path = get_account_dir(account_id, "").parent / "diff.html"
    output_path.write_text(html, encoding="utf-8")
    
    logger.info(f"Diff viewer saved: {output_path}")
    
    return output_path


def main():
    """Generate diff viewer for test account."""
    setup_logging()
    
    account_id = "bens_electric_solutions"
    
    try:
        output = generate_html_diff(account_id)
        print(f"\n✅ Diff viewer generated: {output}")
        print(f"   Open in browser to view v1 vs v2 comparison\n")
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        raise


if __name__ == "__main__":
    main()