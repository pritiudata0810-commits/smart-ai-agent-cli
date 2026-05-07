# 🤖 Smart AI Project Agent CLI

A CLI-based smart agent for structured project management.

## Setup

```bash
git clone https://github.com/pritiudata0810-commits/smart-ai-agent-cli.git
cd smart-ai-agent-cli
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # then add your GROQ_API_KEY
```

## Run

```bash
python agent.py --agent project-manager
```

## Commands

| Command | Description |
|---|---|
| `dashboard` | View all projects |
| `dashboard <project>` | View specific project |
| `create project <name>` | Create new project |
| `create work item` | Add a task |
| `add communication` | Log note/email |
| `update work item` | Change task status |
| `add blocker` | Add a blocker |
| `add solution` | Add a solution |
| `suggest <project>` | AI next steps |
| `generate report <project>` | AI project report |
| `ask <question>` | Ask AI anything |
| `exit` | End session |