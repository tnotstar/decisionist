"""Terminal-based REPL loop for the COPE decision-support application.

This module manages the interactive user loop, rendering responses using rich,
handling slash commands, and coordinating chat client requests.
"""

import structlog
from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from client import BaseChatClient
from config import COPE_SYSTEM_PROMPT

logger = structlog.get_logger(__name__)


def show_welcome(console: Console, provider: str, model: str) -> None:
    """Displays the welcome banner detailing the COPE framework.

    Args:
        console: The Rich console instance.
        provider: The name of the API provider.
        model: The name of the model in use.
    """
    welcome_text = Text()
    welcome_text.append(
        "Welcome to the COPE (Computational Optimization under Strict Ethical Constraints) Decision Support Chat.\n\n",
        style="bold cyan",
    )
    welcome_text.append(
        "COPE operates under a 4-layer inference pipeline to assist you in making high-entropy, "
        "sustainable decisions while balancing Autonomy, Well-being, and Relational Sustainability.\n\n",
        style="italic white",
    )
    welcome_text.append("Available Commands:\n", style="bold yellow")
    welcome_text.append("  /help     - Show this help message\n", style="green")
    welcome_text.append(
        "  /clear    - Clear current conversation history\n", style="green"
    )
    welcome_text.append(
        "  /history  - Display the history of the current session\n",
        style="green",
    )
    welcome_text.append("  /exit     - Exit the application\n", style="green")

    panel = Panel(
        welcome_text,
        title="[bold green]COPE Decision Support System[/bold green]",
        subtitle=f"[yellow]Provider: {provider} | Model: {model}[/yellow]",
        border_style="cyan",
        expand=False,
    )
    console.print(panel)


def show_help(console: Console) -> None:
    """Prints a help table with command descriptions.

    Args:
        console: The Rich console instance.
    """
    table = Table(title="Available Commands", border_style="cyan")
    table.add_column("Command", style="bold green")
    table.add_column("Description", style="white")

    table.add_row("/help", "Displays this list of commands.")
    table.add_row("/clear", "Clears the conversation history of the current session.")
    table.add_row("/history", "Displays the full text of past conversation turns.")
    table.add_row("/exit", "Exits the decision support chat.")

    console.print(table)


def show_history(console: Console, history: list[dict[str, str]]) -> None:
    """Renders the current conversation history.

    Args:
        console: The Rich console instance.
        history: The current history of chat turns.
    """
    if not history:
        console.print(
            Panel("No conversation history in the current session.", style="yellow")
        )
        return

    table = Table(title="Current Session History", expand=True)
    table.add_column("Turn", justify="right", style="cyan", no_wrap=True)
    table.add_column("Speaker", style="bold yellow", no_wrap=True)
    table.add_column("Message", style="white")

    for i, turn in enumerate(history, 1):
        role_label = "User" if turn["role"] == "user" else "COPE Agent"
        role_style = "bold blue" if turn["role"] == "user" else "bold green"
        table.add_row(
            str(i),
            Text(role_label, style=role_style),
            Markdown(turn["content"]),
        )

    console.print(table)


def run_repl(client: BaseChatClient, provider: str, model: str) -> None:
    """Runs the REPL loop for interacting with the COPE model.

    Args:
        client: An instantiated BaseChatClient.
        provider: The provider name.
        model: The model name.
    """
    console = Console()
    history: list[dict[str, str]] = []

    show_welcome(console, provider, model)

    # Ensure the system locale is initialized and fall back to UTF-8 locales
    # (like C.UTF-8) if the default is not UTF-8 capable (e.g., C or POSIX).
    # This guarantees readline initializes in UTF-8 mode natively without
    # intrusive key-binding modifications that break backspace keys.
    import locale
    try:
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:
        pass

    try:
        current_loc = locale.setlocale(locale.LC_ALL)
    except locale.Error:
        current_loc = "C"

    if current_loc in ("C", "POSIX"):
        for fallback in ("C.UTF-8", "en_US.UTF-8", "es_ES.UTF-8"):
            try:
                locale.setlocale(locale.LC_ALL, fallback)
                break
            except locale.Error:
                continue

    logger.info("repl_loop_started", provider=provider, model=model)

    try:
        while True:
            # Read user input with prompt
            console.print("\n[bold blue]User[/bold blue] > ", end="")
            try:
                user_input = input().strip()
            except UnicodeDecodeError as e:
                console.print(f"\n[bold red]Error decoding terminal input: {e}[/bold red]")
                console.print("[yellow]Hint: Ensure your terminal emulator and shell locale are set to UTF-8.[/yellow]")
                logger.warning("repl_input_decode_error", error=str(e))
                continue
            except (KeyboardInterrupt, EOFError):
                console.print("\n[yellow]Session interrupted. Exiting...[/yellow]")
                logger.info("repl_interrupted_by_user")
                break

            if not user_input:
                continue

            # Command Routing
            if user_input.startswith("/"):
                command = user_input.split()[0].lower()
                logger.info("repl_command_executed", command=command)

                if command in ("/exit", "/quit"):
                    console.print("[yellow]Exiting COPE Decision Support. Farewell.[/yellow]")
                    break
                elif command == "/help":
                    show_help(console)
                elif command == "/clear":
                    history.clear()
                    console.print("[green]Conversation history cleared.[/green]")
                    logger.info("repl_history_cleared")
                elif command == "/history":
                    show_history(console, history)
                else:
                    console.print(f"[red]Unknown command: {command}. Type /help for assistance.[/red]")
                continue

            # Process LLM query
            logger.info("repl_query_sent", query_len=len(user_input))
            console.print("\n[bold green]COPE Agent[/bold green] > ", end="")

            response_buffer = ""
            try:
                # Use Live rendering for streaming Markdown
                with Live(
                    Markdown(response_buffer),
                    auto_refresh=False,
                    console=console,
                ) as live:
                    for chunk in client.send_message_stream(
                        message=user_input,
                        history=history,
                        system_prompt=COPE_SYSTEM_PROMPT,
                    ):
                        response_buffer += chunk
                        live.update(Markdown(response_buffer), refresh=True)
            except Exception as e:
                console.print(f"\n[bold red]Error communicating with API: {e}[/bold red]")
                logger.error("repl_api_communication_error", error=str(e))
                continue

            # Append the successful turn to history
            if response_buffer:
                history.append({"role": "user", "content": user_input})
                history.append({"role": "assistant", "content": response_buffer})
                logger.info(
                    "repl_turn_completed",
                    response_len=len(response_buffer),
                    history_turns=len(history),
                )

    finally:
        logger.info("repl_loop_terminated")
