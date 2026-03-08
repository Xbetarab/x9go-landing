"""CLI Dashboard – interactive command-line interface for the engine."""

import asyncio
import sys
from pathlib import Path
from typing import Any, Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from telegram_engine.modules.engine import Engine
from telegram_engine.utils.config_loader import ConfigError, load_config
from telegram_engine.utils.logger import get_logger

console = Console()
logger = get_logger()


BANNER = r"""
 _____    _                                ___            _
|_   _|__| | ___  __ _ _ __ __ _ _ __ ___ / _ \ _ __   __| |
  | |/ _ \ |/ _ \/ _` | '__/ _` | '_ ` _ \ (_) | '_ \ / _` |
  | |  __/ |  __/ (_| | | | (_| | | | | | \__, / |_) | (_| |
  |_|\___|_|\___|\__, |_|  \__,_|_| |_| |_| /_/| .__/ \__,_|
                 |___/                           |_|
  Multi-Account Telegram Automation & Engagement Engine
"""


def print_banner() -> None:
    """Display the startup banner."""
    console.print(Panel(BANNER, style="bold cyan", expand=False))


def print_config_summary(config: dict[str, Any]) -> None:
    """Print a table summarizing the loaded configuration."""
    table = Table(
        title="Configuration Summary", show_header=True, header_style="bold magenta"
    )
    table.add_column("Setting", style="cyan", min_width=25)
    table.add_column("Value", style="green")

    table.add_row("Accounts", str(len(config.get("accounts", []))))
    table.add_row("Target Groups", str(len(config.get("target_groups", []))))
    table.add_row("Messages", str(len(config.get("messages", []))))

    posting = config.get("posting", {})
    table.add_row("Posting Enabled", str(posting.get("enabled", False)))
    table.add_row("Posting Mode", posting.get("mode", "N/A"))
    table.add_row(
        "Post Interval",
        f"{posting.get('interval_seconds', 'N/A')}s ± {posting.get('jitter_seconds', 0)}s",
    )

    responder = config.get("auto_responder", {})
    table.add_row("Auto-Responder Enabled", str(responder.get("enabled", False)))
    table.add_row(
        "Keyword Rules",
        str(len(responder.get("keyword_responses", []))),
    )

    safety = config.get("safety", {})
    table.add_row(
        "FloodWait Auto-Pause", str(safety.get("flood_wait_auto_pause", False))
    )

    console.print(table)
    console.print()


def show_main_menu() -> str:
    """Display the main menu and return the user's choice."""
    console.print("[bold cyan]═══ Main Menu ═══[/bold cyan]")
    console.print("[1] Start Engine (all modules)")
    console.print("[2] Start Posting Only")
    console.print("[3] Start Auto-Responder Only")
    console.print("[4] View Account Status")
    console.print("[5] Reload Configuration")
    console.print("[0] Exit")
    console.print()

    choice = console.input("[bold yellow]Select option > [/bold yellow]").strip()
    return choice


def show_account_status(config: dict[str, Any]) -> None:
    """Display account status table."""
    table = Table(title="Account Status", show_header=True, header_style="bold magenta")
    table.add_column("#", style="dim", width=4)
    table.add_column("Session Name", style="cyan")
    table.add_column("Phone", style="green")
    table.add_column("Proxy", style="yellow")
    table.add_column("Session File", style="blue")

    sessions_dir = config.get("sessions_dir", "sessions")

    for i, acct in enumerate(config.get("accounts", []), 1):
        session_file = Path(sessions_dir) / f"{acct['session_name']}.session"
        exists = "EXISTS" if session_file.exists() else "MISSING"
        proxy_info = "None"
        if acct.get("proxy"):
            p = acct["proxy"]
            proxy_info = f"{p.get('type', 'socks5')}://{p['host']}:{p['port']}"

        table.add_row(
            str(i),
            acct["session_name"],
            acct.get("phone", "N/A"),
            proxy_info,
            exists,
        )

    console.print(table)
    console.print()


async def run_engine(config: dict[str, Any], modules: Optional[str] = None) -> None:
    """Run the engine with specified modules.

    Args:
        config: Loaded configuration dict.
        modules: 'all', 'posting', or 'responder'.
    """
    # Adjust config based on module selection
    run_config = dict(config)
    if modules == "posting":
        run_config.setdefault("auto_responder", {})["enabled"] = False
    elif modules == "responder":
        run_config.setdefault("posting", {})["enabled"] = False

    engine = Engine(run_config)
    await engine.start()


def main(config_path: str = "config/default_config.yaml") -> None:
    """Main CLI entry point."""
    print_banner()

    # Load config
    try:
        config = load_config(config_path)
        console.print(f"[green]Configuration loaded from:[/green] {config_path}\n")
    except ConfigError as e:
        console.print(f"[bold red]Config Error:[/bold red] {e}")
        sys.exit(1)

    print_config_summary(config)

    while True:
        choice = show_main_menu()

        if choice == "1":
            console.print("\n[bold green]Starting all modules...[/bold green]\n")
            try:
                asyncio.run(run_engine(config, modules="all"))
            except KeyboardInterrupt:
                console.print("\n[yellow]Engine stopped by user.[/yellow]")
        elif choice == "2":
            console.print("\n[bold green]Starting posting module...[/bold green]\n")
            try:
                asyncio.run(run_engine(config, modules="posting"))
            except KeyboardInterrupt:
                console.print("\n[yellow]Posting stopped by user.[/yellow]")
        elif choice == "3":
            console.print("\n[bold green]Starting auto-responder...[/bold green]\n")
            try:
                asyncio.run(run_engine(config, modules="responder"))
            except KeyboardInterrupt:
                console.print("\n[yellow]Auto-responder stopped by user.[/yellow]")
        elif choice == "4":
            show_account_status(config)
        elif choice == "5":
            try:
                config = load_config(config_path)
                console.print("[green]Configuration reloaded.[/green]\n")
                print_config_summary(config)
            except ConfigError as e:
                console.print(f"[bold red]Reload Error:[/bold red] {e}\n")
        elif choice == "0":
            console.print("[bold cyan]Goodbye![/bold cyan]")
            break
        else:
            console.print("[red]Invalid option. Try again.[/red]\n")
