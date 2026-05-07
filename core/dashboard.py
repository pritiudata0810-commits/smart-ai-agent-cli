from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich.text import Text
from rich import box
from core.database import get_all_projects, get_work_items, get_communications

console = Console()

def show_all_projects_dashboard():
    projects = get_all_projects()

    console.print()
    console.rule("[bold cyan]📊  PROJECT DASHBOARD[/bold cyan]")
    console.print()

    if not projects:
        console.print(Panel(
            "[yellow]No projects yet.\n\nStart with: [bold white]create project <name>[/bold white][/yellow]",
            title="📋 Dashboard",
            border_style="yellow"
        ))
        return

    total = len(projects)
    active = sum(1 for p in projects if p["status"] == "active")
    completed = sum(1 for p in projects if p["status"] == "completed")

    summary = [
        Panel(f"[bold white]{total}[/bold white]", title="[cyan]Total[/cyan]", border_style="cyan"),
        Panel(f"[bold green]{active}[/bold green]", title="[green]Active[/green]", border_style="green"),
        Panel(f"[bold blue]{completed}[/bold blue]", title="[blue]Completed[/blue]", border_style="blue"),
    ]
    console.print(Columns(summary))
    console.print()

    table = Table(
        title="All Projects",
        box=box.ROUNDED,
        border_style="cyan",
        header_style="bold cyan",
        show_lines=True
    )
    table.add_column("#", style="dim", width=4)
    table.add_column("Project Name", style="bold white", min_width=20)
    table.add_column("Field", style="yellow")
    table.add_column("Description", style="white", max_width=35)
    table.add_column("Status", justify="center", min_width=12)
    table.add_column("Tasks", justify="center", min_width=14)
    table.add_column("Created", style="dim", min_width=12)

    for i, p in enumerate(projects, 1):
        items = get_work_items(p["name"])
        done = sum(1 for t in items if t["status"] == "completed")
        in_prog = sum(1 for t in items if t["status"] == "in_progress")
        pending = sum(1 for t in items if t["status"] == "pending")

        task_info = f"[green]{done}✓[/green] [yellow]{in_prog}~[/yellow] [red]{pending}○[/red]"
        status_color = "green" if p["status"] == "active" else "blue"
        status_label = f"[{status_color}]● {p['status'].upper()}[/{status_color}]"
        created = (p.get("created_at") or "")[:10]

        table.add_row(
            str(i),
            p["name"],
            p.get("field") or "—",
            (p.get("description") or "—")[:35],
            status_label,
            task_info,
            created
        )

    console.print(table)
    console.print()

def show_project_dashboard(project_name):
    from core.database import get_project

    project = get_project(project_name)
    if not project:
        console.print(f"[red]Project '[bold]{project_name}[/bold]' not found.[/red]")
        return

    console.print()
    console.rule(f"[bold cyan]📁  {project_name.upper()} — PROJECT DASHBOARD[/bold cyan]")
    console.print()

    # Info panel
    status_display = "[green]● ACTIVE[/green]" if project["status"] == "active" else "[blue]● COMPLETED[/blue]"
    info_text = (
        f"[bold]Name:[/bold]        {project['name']}\n"
        f"[bold]Field:[/bold]       {project.get('field') or 'N/A'}\n"
        f"[bold]Description:[/bold] {project.get('description') or 'N/A'}\n"
        f"[bold]Status:[/bold]      {status_display}\n"
        f"[bold]Created:[/bold]     {project.get('created_at') or 'N/A'}"
    )
    console.print(Panel(info_text, title="📋 Project Info", border_style="cyan"))
    console.print()

    # Work item stats
    items = get_work_items(project_name)
    pending = [t for t in items if t["status"] == "pending"]
    in_progress = [t for t in items if t["status"] == "in_progress"]
    completed_items = [t for t in items if t["status"] == "completed"]

    stats = [
        Panel(f"[bold red]{len(pending)}[/bold red]", title="[red]Pending[/red]", border_style="red"),
        Panel(f"[bold yellow]{len(in_progress)}[/bold yellow]", title="[yellow]In Progress[/yellow]", border_style="yellow"),
        Panel(f"[bold green]{len(completed_items)}[/bold green]", title="[green]Completed[/green]", border_style="green"),
        Panel(f"[bold cyan]{len(items)}[/bold cyan]", title="[cyan]Total Tasks[/cyan]", border_style="cyan"),
    ]
    console.print(Columns(stats))
    console.print()

    # Work items table
    if items:
        task_table = Table(
            title="Work Items",
            box=box.SIMPLE_HEAVY,
            header_style="bold yellow",
            show_lines=True,
            border_style="yellow"
        )
        task_table.add_column("#", style="dim", width=4)
        task_table.add_column("Title", style="bold white", min_width=25)
        task_table.add_column("Status", justify="center", min_width=14)
        task_table.add_column("Blockers", style="red", max_width=30)
        task_table.add_column("Solution", style="green", max_width=30)
        task_table.add_column("Updated", style="dim", min_width=12)

        for i, item in enumerate(items, 1):
            if item["status"] == "pending":
                s = "[red]○ PENDING[/red]"
            elif item["status"] == "in_progress":
                s = "[yellow]~ IN PROGRESS[/yellow]"
            else:
                s = "[green]✓ COMPLETED[/green]"

            task_table.add_row(
                str(i),
                item["title"],
                s,
                item.get("blockers") or "—",
                item.get("solution") or "—",
                (item.get("updated_at") or "")[:10]
            )
        console.print(task_table)
        console.print()
    else:
        console.print(Panel(
            "[dim]No work items yet. Use: [bold white]create work item[/bold white][/dim]",
            title="Work Items", border_style="yellow"
        ))
        console.print()

    # Communications
    comms = get_communications(project_name)
    if comms:
        comm_table = Table(
            title="Recent Communications (last 5)",
            box=box.SIMPLE,
            header_style="bold magenta",
            border_style="magenta"
        )
        comm_table.add_column("Type", style="magenta", width=10)
        comm_table.add_column("Message", style="white", max_width=60)
        comm_table.add_column("Timestamp", style="dim", min_width=20)

        for c in comms[:5]:
            comm_table.add_row(
                c.get("comm_type") or "note",
                (c["message"])[:60],
                c.get("created_at") or ""
            )
        console.print(comm_table)
        console.print()