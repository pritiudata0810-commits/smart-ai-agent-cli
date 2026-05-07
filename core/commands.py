from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
import core.database as db
import core.file_manager as fm
from core.dashboard import show_all_projects_dashboard, show_project_dashboard
import core.ai_engine as ai

console = Console()


def handle_command(cmd: str, session_log: list) -> bool:
    """
    Parses and executes user commands.
    Returns False when user wants to exit.
    """
    cmd = cmd.strip()
    if not cmd:
        return True

    session_log.append(f">>> {cmd}")
    lower = cmd.lower()

    # EXIT
    if lower in ("exit", "quit", "bye"):
        return False

    # HELP
    elif lower == "help":
        show_help()

    # DASHBOARD (all projects)
    elif lower == "dashboard":
        show_all_projects_dashboard()

    # DASHBOARD <project>
    elif lower.startswith("dashboard "):
        show_project_dashboard(cmd[10:].strip())

    # CREATE PROJECT
    elif lower.startswith("create project"):
        parts = cmd.split(None, 2)
        if len(parts) < 3:
            console.print("[red]Usage: create project <name>[/red]")
        else:
            handle_create_project(parts[2].strip())

    # CREATE WORK ITEM
    elif lower.startswith("create work item"):
        rest = cmd[len("create work item"):].strip()
        handle_create_work_item(rest)

    # ADD COMMUNICATION
    elif lower.startswith("add communication"):
        rest = cmd[len("add communication"):].strip()
        handle_add_communication(rest)

    # LIST PROJECTS
    elif lower in ("list projects", "ls projects", "projects"):
        handle_list_projects()

    # LIST WORK ITEMS
    elif lower.startswith("list work items") or lower.startswith("list tasks"):
        rest = cmd.split(None, 3)
        project = rest[3].strip() if len(rest) > 3 else ""
        handle_list_work_items(project)

    # UPDATE WORK ITEM
    elif lower.startswith("update work item") or lower.startswith("update task"):
        rest = cmd.split(None, 3)
        project = rest[3].strip() if len(rest) > 3 else ""
        handle_update_work_item(project)

    # ADD BLOCKER
    elif lower.startswith("add blocker"):
        rest = cmd[len("add blocker"):].strip()
        handle_add_blocker(rest)

    # ADD SOLUTION
    elif lower.startswith("add solution"):
        rest = cmd[len("add solution"):].strip()
        handle_add_solution(rest)

    # COMPLETE PROJECT
    elif lower.startswith("complete project"):
        rest = cmd[len("complete project"):].strip()
        handle_complete_project(rest)

    # SUGGEST (AI)
    elif lower.startswith("suggest"):
        rest = cmd[len("suggest"):].strip()
        handle_suggest(rest)

    # GENERATE REPORT (AI)
    elif lower.startswith("generate report"):
        rest = cmd[len("generate report"):].strip()
        handle_generate_report(rest)

    # ASK AI
    elif lower.startswith("ask "):
        handle_ask_ai(cmd[4:].strip())

    # UNKNOWN
    else:
        console.print(
            f"[red]Unknown command: '[bold]{cmd}[/bold]'. "
            f"Type [bold white]help[/bold white] for all commands.[/red]"
        )

    return True


# ── Handler Functions ──────────────────────────────────────

def handle_create_project(project_name):
    console.print(f"\n[cyan]Creating project: [bold]{project_name}[/bold][/cyan]")
    description = Prompt.ask("  Description (optional)", default="")
    field = Prompt.ask("  Field/Domain (e.g. Civil, Healthcare, Education)", default="")

    success, error = db.create_project(project_name, description, field)
    if not success:
        console.print(f"[red]✗ Error: {error}[/red]")
        return

    path = fm.create_project_structure(project_name, description, field)
    console.print(f"[green]✓ Project '[bold]{project_name}[/bold]' created![/green]")
    console.print(f"[dim]  Folder → {path}[/dim]")
    console.print(f"[dim]  Tip: Run 'dashboard {project_name}' to view it.[/dim]\n")


def handle_create_work_item(rest):
    console.print()
    projects = db.get_all_projects()
    if not projects:
        console.print("[red]✗ No projects found. Create a project first.[/red]")
        return

    project_names = [p["name"] for p in projects]
    project_name = None
    title = None

    # Try to match a project name from the beginning of `rest`
    if rest:
        for p in project_names:
            if rest.lower().startswith(p.lower()):
                project_name = p
                title = rest[len(p):].strip()
                break
        if not project_name:
            title = rest  # treat full rest as title

    if not project_name:
        console.print("[cyan]Available projects:[/cyan]")
        for i, p in enumerate(project_names, 1):
            console.print(f"  {i}. {p}")
        project_name = Prompt.ask("  Select project name")
        if project_name not in project_names:
            console.print(f"[red]✗ Project '{project_name}' not found.[/red]")
            return

    if not title:
        title = Prompt.ask("  Work item title")

    description = Prompt.ask("  Description (optional)", default="")

    db.create_work_item(project_name, title, description)
    filepath = fm.create_work_item_file(project_name, title, description)

    console.print(f"[green]✓ Work item '[bold]{title}[/bold]' added to '{project_name}'![/green]")
    console.print(f"[dim]  File → {filepath}[/dim]\n")


def handle_add_communication(rest):
    console.print()
    projects = db.get_all_projects()
    if not projects:
        console.print("[red]✗ No projects found. Create a project first.[/red]")
        return

    project_names = [p["name"] for p in projects]
    project_name = None
    message = None

    if rest:
        for p in project_names:
            if rest.lower().startswith(p.lower()):
                project_name = p
                message = rest[len(p):].strip().strip('"')
                break
        if not project_name:
            message = rest.strip('"')

    if not project_name:
        console.print("[cyan]Available projects:[/cyan]")
        for i, p in enumerate(project_names, 1):
            console.print(f"  {i}. {p}")
        project_name = Prompt.ask("  Select project name")
        if project_name not in project_names:
            console.print(f"[red]✗ Project '{project_name}' not found.[/red]")
            return

    if not message:
        message = Prompt.ask("  Enter message/note")

    comm_type = Prompt.ask("  Type (note/email/meeting/call)", default="note")

    db.add_communication(project_name, message, comm_type)
    filepath = fm.save_communication(project_name, message, comm_type)

    console.print(f"[green]✓ Communication logged for '[bold]{project_name}[/bold]'![/green]")
    console.print(f"[dim]  File → {filepath}[/dim]\n")


def handle_list_projects():
    projects = db.get_all_projects()
    if not projects:
        console.print("[yellow]No projects found.[/yellow]")
        return

    table = Table(title="All Projects", box=box.SIMPLE_HEAVY, header_style="bold cyan")
    table.add_column("#", width=4)
    table.add_column("Name", style="bold")
    table.add_column("Field")
    table.add_column("Status")
    table.add_column("Created")

    for i, p in enumerate(projects, 1):
        status = "[green]active[/green]" if p["status"] == "active" else "[blue]completed[/blue]"
        table.add_row(str(i), p["name"], p.get("field") or "—", status, (p.get("created_at") or "")[:10])

    console.print(table)


def handle_list_work_items(project_name):
    if not project_name:
        project_name = Prompt.ask("Project name")

    items = db.get_work_items(project_name)
    if not items:
        console.print(f"[yellow]No work items for '[bold]{project_name}[/bold]'.[/yellow]")
        return

    table = Table(title=f"Work Items — {project_name}", box=box.SIMPLE_HEAVY, header_style="bold yellow")
    table.add_column("#", width=4)
    table.add_column("Title", style="bold")
    table.add_column("Status")
    table.add_column("Blockers")

    for i, item in enumerate(items, 1):
        if item["status"] == "pending":
            s = "[red]pending[/red]"
        elif item["status"] == "in_progress":
            s = "[yellow]in_progress[/yellow]"
        else:
            s = "[green]completed[/green]"
        table.add_row(str(i), item["title"], s, item.get("blockers") or "—")

    console.print(table)


def handle_update_work_item(project_name):
    console.print()
    if not project_name:
        project_name = Prompt.ask("Project name")

    items = db.get_work_items(project_name)
    if not items:
        console.print(f"[red]✗ No work items for '{project_name}'.[/red]")
        return

    console.print(f"[cyan]Work items in '{project_name}':[/cyan]")
    for i, item in enumerate(items, 1):
        console.print(f"  {i}. {item['title']} [{item['status']}]")

    title = Prompt.ask("  Work item title to update")
    status = Prompt.ask("  New status (pending / in_progress / completed)")

    db.update_work_item_status(project_name, title, status)
    fm.update_work_item_file(project_name, title, status=status)

    console.print(f"[green]✓ '[bold]{title}[/bold]' updated to '[bold]{status}[/bold]'![/green]\n")


def handle_add_blocker(rest):
    console.print()
    project_name = _resolve_project(rest)
    if not project_name:
        return

    items = db.get_work_items(project_name)
    if not items:
        console.print(f"[red]✗ No work items for '{project_name}'.[/red]")
        return

    console.print(f"[cyan]Work items in '{project_name}':[/cyan]")
    for i, item in enumerate(items, 1):
        console.print(f"  {i}. {item['title']}")

    title = Prompt.ask("  Work item title")
    blocker = Prompt.ask("  Describe the blocker")

    db.add_blocker(project_name, title, blocker)
    fm.update_work_item_file(project_name, title, blocker=blocker)

    console.print(f"[green]✓ Blocker added to '[bold]{title}[/bold]'![/green]\n")


def handle_add_solution(rest):
    console.print()
    project_name = _resolve_project(rest)
    if not project_name:
        return

    items = db.get_work_items(project_name)
    if not items:
        console.print(f"[red]✗ No work items for '{project_name}'.[/red]")
        return

    console.print(f"[cyan]Work items in '{project_name}':[/cyan]")
    for i, item in enumerate(items, 1):
        console.print(f"  {i}. {item['title']}")

    title = Prompt.ask("  Work item title")
    solution = Prompt.ask("  Describe the solution")

    db.add_solution(project_name, title, solution)
    fm.update_work_item_file(project_name, title, solution=solution)

    console.print(f"[green]✓ Solution added to '[bold]{title}[/bold]'![/green]\n")


def handle_complete_project(rest):
    project_name = rest or Prompt.ask("Project name to mark as completed")
    project = db.get_project(project_name)
    if not project:
        console.print(f"[red]✗ Project '{project_name}' not found.[/red]")
        return
    db.update_project_status(project_name, "completed")
    fm.update_info_json(project_name, "status", "completed")
    console.print(f"[green]✓ Project '[bold]{project_name}[/bold]' marked as completed![/green]\n")


def handle_suggest(rest):
    project_name = rest or Prompt.ask("Project name for AI suggestions")
    project = db.get_project(project_name)
    if not project:
        console.print(f"[red]✗ Project '{project_name}' not found.[/red]")
        return

    items = db.get_work_items(project_name)
    console.print(f"\n[cyan]🤖 Getting AI suggestions for '[bold]{project_name}[/bold]'...[/cyan]")

    try:
        result = ai.suggest_next_steps(
            project_name,
            project.get("description", ""),
            items
        )
        console.print(Panel(result, title="🤖 AI Suggestions", border_style="magenta"))
    except Exception as e:
        console.print(f"[red]AI Error: {e}[/red]")
    console.print()


def handle_generate_report(rest):
    project_name = rest or Prompt.ask("Project name for report")
    project = db.get_project(project_name)
    if not project:
        console.print(f"[red]✗ Project '{project_name}' not found.[/red]")
        return

    items = db.get_work_items(project_name)
    comms = db.get_communications(project_name)
    console.print(f"\n[cyan]🤖 Generating report for '[bold]{project_name}[/bold]'...[/cyan]")

    try:
        report = ai.generate_project_report(
            project_name,
            project.get("description", ""),
            project.get("field", ""),
            items,
            comms
        )
        filepath = fm.save_outcome_document(project_name, report, title="project_report")
        console.print(Panel(
            report[:1200] + ("\n...[truncated, see file]" if len(report) > 1200 else ""),
            title="📄 Generated Report",
            border_style="green"
        ))
        console.print(f"[green]✓ Full report saved → {filepath}[/green]\n")
    except Exception as e:
        console.print(f"[red]AI Error: {e}[/red]")


def handle_ask_ai(question):
    console.print(f"\n[cyan]🤖 Asking AI...[/cyan]")
    try:
        answer = ai.ai_chat(question)
        console.print(Panel(answer, title="🤖 AI Response", border_style="magenta"))
    except Exception as e:
        console.print(f"[red]AI Error: {e}[/red]")
    console.print()


# ── Helper ────────────────────────────────────────────────

def _resolve_project(rest):
    """Try to find project name from rest string, else prompt."""
    projects = db.get_all_projects()
    if not projects:
        console.print("[red]✗ No projects found.[/red]")
        return None
    project_names = [p["name"] for p in projects]
    if rest:
        for p in project_names:
            if rest.lower().startswith(p.lower()):
                return p
    console.print("[cyan]Available projects:[/cyan]")
    for i, p in enumerate(project_names, 1):
        console.print(f"  {i}. {p}")
    name = Prompt.ask("  Select project name")
    if name not in project_names:
        console.print(f"[red]✗ Project '{name}' not found.[/red]")
        return None
    return name


def show_help():
    table = Table(
        title="Available Commands",
        box=box.ROUNDED,
        header_style="bold cyan",
        border_style="cyan",
        show_lines=True
    )
    table.add_column("Command", style="bold green", min_width=38)
    table.add_column("Description", style="white")

    commands = [
        ("dashboard", "Show all projects dashboard"),
        ("dashboard <project>", "Show specific project dashboard"),
        ("create project <name>", "Create a new project"),
        ("create work item [project] [title]", "Add a work item / task"),
        ("add communication [project] [msg]", "Log a communication or note"),
        ("list projects", "List all projects"),
        ("list work items <project>", "List tasks for a project"),
        ("update work item <project>", "Update task status"),
        ("add blocker [project]", "Add a blocker to a task"),
        ("add solution [project]", "Add a solution to a task"),
        ("complete project <name>", "Mark a project as completed"),
        ("─── AI Commands ───", ""),
        ("suggest <project>", "🤖 AI: Get next step suggestions"),
        ("generate report <project>", "🤖 AI: Generate project report"),
        ("ask <question>", "🤖 AI: Ask anything"),
        ("─── Session ───", ""),
        ("help", "Show this help"),
        ("exit / quit", "End the session"),
    ]

    for cmd, desc in commands:
        table.add_row(cmd, desc)

    console.print()
    console.print(table)
    console.print()