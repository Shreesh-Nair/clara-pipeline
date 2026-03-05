"""Task tracking using local JSON file."""
import logging
import json
from pathlib import Path

from utils import TASKS_FILE, timestamp_now

logger = logging.getLogger(__name__)


def load_tasks():
    """Load tasks from JSON file."""
    if not TASKS_FILE.exists():
        return []
    
    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_tasks(tasks):
    """Save tasks to JSON file."""
    TASKS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)


def create_task(account_id, task_type, status="pending", details=None):
    """
    Create a new task entry.
    
    Args:
        account_id: Account identifier
        task_type: Type of task (demo_processed, onboarding_needed, etc.)
        status: Task status (pending, in_progress, completed, failed)
        details: Additional task details dict
    
    Returns:
        dict: Created task
    """
    tasks = load_tasks()
    
    task = {
        "id": len(tasks) + 1,
        "account_id": account_id,
        "task_type": task_type,
        "status": status,
        "created_at": timestamp_now(),
        "updated_at": timestamp_now(),
        "details": details or {}
    }
    
    tasks.append(task)
    save_tasks(tasks)
    
    logger.info(f"Created task #{task['id']}: {task_type} for {account_id}")
    
    return task


def update_task(task_id, status=None, details=None):
    """Update an existing task."""
    tasks = load_tasks()
    
    for task in tasks:
        if task["id"] == task_id:
            if status:
                task["status"] = status
            if details:
                task["details"].update(details)
            task["updated_at"] = timestamp_now()
            
            save_tasks(tasks)
            logger.info(f"Updated task #{task_id}: status={status}")
            return task
    
    raise ValueError(f"Task {task_id} not found")


def get_tasks_by_account(account_id):
    """Get all tasks for an account."""
    tasks = load_tasks()
    return [t for t in tasks if t["account_id"] == account_id]