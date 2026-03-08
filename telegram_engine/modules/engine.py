"""Core Engine – orchestrates all modules and provides the global kill-switch."""

import asyncio
import signal
from typing import Any, Optional

from telegram_engine.modules.poster import AutoPoster
from telegram_engine.modules.responder import AutoResponder
from telegram_engine.modules.session_manager import SessionManager
from telegram_engine.utils.logger import get_logger, setup_logger

logger = get_logger()


class Engine:
    """Top-level orchestrator for the Telegram Automation Engine."""

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self.kill_event = asyncio.Event()

        # Setup logging from config
        log_cfg = config.get("logging", {})
        setup_logger(
            level=log_cfg.get("level", "INFO"),
            log_to_file=log_cfg.get("log_to_file", True),
            log_file=log_cfg.get("log_file", "telegram_engine.log"),
        )

        self.session_manager = SessionManager(config)
        self.poster: Optional[AutoPoster] = None
        self.responder: Optional[AutoResponder] = None
        self._background_tasks: list[asyncio.Task] = []

    def _install_signal_handlers(self) -> None:
        """Install OS signal handlers for graceful shutdown."""
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, self.trigger_kill)

    def trigger_kill(self) -> None:
        """Activate the global kill-switch – stops all modules."""
        if not self.kill_event.is_set():
            logger.warning(
                "[bold red]KILL SWITCH ACTIVATED[/bold red] – stopping all tasks."
            )
            self.kill_event.set()

    async def start(self) -> None:
        """Connect accounts and launch enabled modules."""
        self._install_signal_handlers()

        # Connect all accounts
        active_sessions = await self.session_manager.connect_all()
        if not active_sessions:
            logger.error("No accounts connected. Exiting.")
            return

        # Start posting module
        posting_cfg = self.config.get("posting", {})
        if posting_cfg.get("enabled", False):
            self.poster = AutoPoster(active_sessions, self.config, self.kill_event)
            poster_tasks = await self.poster.start_background()
            self._background_tasks.extend(poster_tasks)
            logger.info("Posting module started with %d tasks.", len(poster_tasks))

        # Start auto-responder module
        responder_cfg = self.config.get("auto_responder", {})
        if responder_cfg.get("enabled", False):
            self.responder = AutoResponder(
                active_sessions, self.config, self.kill_event
            )
            await self.responder.start()
            responder_task = asyncio.create_task(
                self.responder.run_until_killed(),
                name="responder-wait",
            )
            self._background_tasks.append(responder_task)
            logger.info("Auto-responder module started.")

        # Keep clients running (event loop for Telethon)
        run_tasks: list[asyncio.Task] = []
        for session in active_sessions:
            if session.client is not None:
                task = asyncio.create_task(
                    session.client.run_until_disconnected(),
                    name=f"client-{session.session_name}",
                )
                run_tasks.append(task)

        self._background_tasks.extend(run_tasks)

        if not self._background_tasks:
            logger.warning("No modules enabled. Nothing to do.")
            return

        logger.info(
            "[bold green]Engine running[/bold green] – "
            "Press Ctrl+C or use kill-switch to stop."
        )

        # Wait for kill event or all tasks to finish
        try:
            await self.kill_event.wait()
        except asyncio.CancelledError:
            pass
        finally:
            await self.shutdown()

    async def shutdown(self) -> None:
        """Gracefully shut down all modules and disconnect."""
        logger.info("Shutting down engine...")

        # Cancel background tasks
        for task in self._background_tasks:
            if not task.done():
                task.cancel()

        if self._background_tasks:
            await asyncio.gather(*self._background_tasks, return_exceptions=True)

        # Disconnect all sessions
        await self.session_manager.disconnect_all()
        logger.info("[bold green]Engine stopped.[/bold green]")
