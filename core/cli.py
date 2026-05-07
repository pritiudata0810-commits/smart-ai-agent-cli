from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt
from core.database import init_db
from core.commands import handle_command

console = Console()


class CLISession:
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.session_start = datetime.now()
        self.session_log = []

    def print_banner(self):
        console.print()
        console.print(Panel(
            Text.from_markup(
                "[bold cyan]╔══════════════════════════════════════════╗[/bold cyan]\n"
                "[bold cyan]║    🤖   SMART AI PROJECT AGENT   🤖      ║[/bold cyan]\n"
                "[bold cyan]╚══════════════════════════════════════════╝[/bold cyan]"
            ),
            border_style="cyan",
            expand=False
        ))
        console.print(Panel(
            f"[bold green]Agent:[/bold green]   {self.agent_name}\n"
            f"[bold green]Started:[/bold green] {self.session_start.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"[bold green]Status:[/bold green]  [green]● ACTIVE[/green]\n\n"
            f"[dim]Type [bold white]help[/bold white] to see all commands.\n"
            f"Type [bold white]exit[/bold white] to end the session.[/dim]",
            border_style="cyan"
        ))
        console.print()

    def save_session_log(self):
        from core.file_manager import save_global_session_log
        duration = datetime.now() - self.session_start
        content = (
            f"Agent: {self.agent_name}\n"
            f"Start: {self.session_start}\n"
            f"End:   {datetime.now()}\n"
            f"Duration: {duration}\n"
            f"{'─' * 50}\n\n"
        )
        content += "\n".join(self.session_log)
        path = save_global_session_log(content, self.agent_name)
        console.print(f"[dim]Session log saved → {path}[/dim]")

    def start(self):
        init_db()
        self.print_banner()

        running = True
        while running:
            try:
                cmd = Prompt.ask(f"[bold cyan]{self.agent_name}[/bold cyan]")
                running = handle_command(cmd, self.session_log)
            except KeyboardInterrupt:
                console.print("\n[yellow]Use 'exit' to end the session.[/yellow]")
            except EOFError:
                running = False

        self.save_session_log()
        console.print(Panel(
            f"[yellow]👋 Session ended. Goodbye![/yellow]\n"
            f"[dim]Duration: {datetime.now() - self.session_start}[/dim]",
            border_style="yellow"
        ))