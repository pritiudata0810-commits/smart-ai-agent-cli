import os
import json
from datetime import datetime

PROJECTS_DIR = "projects"

def get_project_path(project_name):
    return os.path.join(PROJECTS_DIR, project_name.replace(" ", "_"))

def create_project_structure(project_name, description="", field=""):
    """Creates the full folder structure for a new project."""
    base = get_project_path(project_name)

    folders = [
        os.path.join(base, "project-details"),
        os.path.join(base, "work-items"),
        os.path.join(base, "outcome-documents"),
        os.path.join(base, "communications"),
        os.path.join(base, "chat-logs"),
    ]

    for folder in folders:
        os.makedirs(folder, exist_ok=True)

    # Write info.json
    info = {
        "name": project_name,
        "description": description,
        "field": field,
        "status": "active",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "work_items_count": 0,
        "communications_count": 0
    }
    info_path = os.path.join(base, "project-details", "info.json")
    with open(info_path, "w") as f:
        json.dump(info, f, indent=4)

    return base

def update_info_json(project_name, key, value):
    base = get_project_path(project_name)
    info_path = os.path.join(base, "project-details", "info.json")
    if os.path.exists(info_path):
        with open(info_path, "r") as f:
            info = json.load(f)
        info[key] = value
        with open(info_path, "w") as f:
            json.dump(info, f, indent=4)

def create_work_item_file(project_name, title, description=""):
    """Saves a work item as a Markdown file in work-items/."""
    base = get_project_path(project_name)
    filename = title.replace(" ", "_").replace("/", "-") + ".md"
    filepath = os.path.join(base, "work-items", filename)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = f"""# Work Item: {title}

**Project:** {project_name}
**Status:** pending
**Created:** {now}

## Description
{description if description else "_No description provided._"}

## Blockers
_None_

## Solution
_None_

## Updates
- {now}: Work item created
"""
    with open(filepath, "w") as f:
        f.write(content)

    return filepath

def update_work_item_file(project_name, title, status=None, blocker=None, solution=None):
    """Updates an existing work item Markdown file."""
    base = get_project_path(project_name)
    filename = title.replace(" ", "_").replace("/", "-") + ".md"
    filepath = os.path.join(base, "work-items", filename)

    if not os.path.exists(filepath):
        return False

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(filepath, "r") as f:
        content = f.read()

    update_lines = []

    if status:
        for old in ["pending", "in_progress", "completed"]:
            content = content.replace(f"**Status:** {old}", f"**Status:** {status}")
        update_lines.append(f"- {now}: Status updated to `{status}`")

    if blocker:
        content = content.replace("## Blockers\n_None_", f"## Blockers\n- {blocker}")
        update_lines.append(f"- {now}: Blocker added: {blocker}")

    if solution:
        content = content.replace("## Solution\n_None_", f"## Solution\n- {solution}")
        update_lines.append(f"- {now}: Solution added: {solution}")

    if update_lines:
        content += "\n".join(update_lines) + "\n"

    with open(filepath, "w") as f:
        f.write(content)

    return True

def save_communication(project_name, message, comm_type="note"):
    """Saves a communication as a timestamped Markdown file."""
    base = get_project_path(project_name)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{comm_type}.md"
    filepath = os.path.join(base, "communications", filename)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = f"""# Communication Log

**Project:** {project_name}
**Type:** {comm_type}
**Timestamp:** {now}

## Message
{message}
"""
    with open(filepath, "w") as f:
        f.write(content)

    return filepath

def save_outcome_document(project_name, content, title="report"):
    """Saves an AI-generated report to outcome-documents/."""
    base = get_project_path(project_name)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{title.replace(' ', '_')}.md"
    filepath = os.path.join(base, "outcome-documents", filename)

    with open(filepath, "w") as f:
        f.write(content)

    return filepath

def save_global_session_log(log_content, agent_name):
    """Saves session log at root chat-logs/ folder."""
    os.makedirs("chat-logs", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"session_{agent_name}_{timestamp}.log"
    filepath = os.path.join("chat-logs", filename)

    with open(filepath, "w") as f:
        f.write(log_content)

    return filepath