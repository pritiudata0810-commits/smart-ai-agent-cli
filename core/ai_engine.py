import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

_client = None

def get_client():
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in .env file. Please add it.")
        _client = Groq(api_key=api_key)
    return _client

def suggest_next_steps(project_name, description, work_items):
    """Suggest next steps for a project using Groq."""
    c = get_client()

    items_text = "\n".join([
        f"- [{i['status']}] {i['title']}"
        for i in work_items
    ]) or "No tasks added yet."

    blockers_text = "\n".join([
        f"- {i['title']}: {i['blockers']}"
        for i in work_items if i.get("blockers")
    ]) or "No blockers reported."

    prompt = f"""You are a smart project management assistant. Analyze this project and suggest 3-5 clear next steps.

Project: {project_name}
Description: {description}

Current Work Items:
{items_text}

Active Blockers:
{blockers_text}

Give practical, specific, actionable next steps. Be concise and clear."""

    response = c.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )
    return response.choices[0].message.content

def generate_project_report(project_name, description, field, work_items, communications):
    """Generate a full project summary report using Groq."""
    c = get_client()

    total = len(work_items)
    done = sum(1 for t in work_items if t["status"] == "completed")
    in_prog = sum(1 for t in work_items if t["status"] == "in_progress")
    pending = sum(1 for t in work_items if t["status"] == "pending")

    items_text = "\n".join([f"- [{t['status']}] {t['title']}" for t in work_items]) or "None"
    comm_text = "\n".join([f"- [{c['comm_type']}] {c['message']}" for c in communications[-5:]]) or "None"

    prompt = f"""You are a professional project documentation assistant. Generate a structured project report in Markdown.

Project: {project_name}
Field/Domain: {field}
Description: {description}
Progress: {done}/{total} tasks completed ({in_prog} in progress, {pending} pending)

Work Items:
{items_text}

Recent Communications:
{comm_text}

Write a professional Markdown report with these sections:
# Project Report: {project_name}
## Executive Summary
## Progress Overview
## Key Accomplishments
## Pending Work
## Blockers & Solutions
## Recommendations"""

    response = c.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1200
    )
    return response.choices[0].message.content

def ai_chat(question):
    """Ask the AI agent anything."""
    c = get_client()

    system = """You are a smart project management assistant in a CLI tool.
Help users manage projects, tasks, blockers, and communications.
Be concise, practical, and professional."""

    response = c.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": question}
        ],
        max_tokens=600
    )
    return response.choices[0].message.content