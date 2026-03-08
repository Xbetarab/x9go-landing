"""Session Manager – handles multi-account Telethon client lifecycle."""

import asyncio
from pathlib import Path
from typing import Any, Optional

from telethon import TelegramClient
from telethon.errors import (
    AuthKeyUnregisteredError,
    FloodWaitError,
    SessionPasswordNeededError,
)

from telegram_engine.utils.logger import get_logger

logger = get_logger()


class AccountSession:
    """Wraps a single Telethon client with metadata."""

    def __init__(
        self,
        session_name: str,
        phone: str,
        api_id: int,
        api_hash: str,
        sessions_dir: str = "sessions",
        proxy: Optional[dict[str, Any]] = None,
    ) -> None:
        self.session_name = session_name
        self.phone = phone
        self.api_id = api_id
        self.api_hash = api_hash
        self.sessions_dir = sessions_dir
        self.proxy = proxy
        self.client: Optional[TelegramClient] = None
        self.is_active = False

    def _build_proxy(self) -> Optional[tuple]:
        """Convert proxy dict to Telethon-compatible tuple."""
        if not self.proxy:
            return None
        import socks

        proxy_types = {
            "socks5": socks.SOCKS5,
            "socks4": socks.SOCKS4,
            "http": socks.HTTP,
        }
        ptype = proxy_types.get(self.proxy.get("type", "socks5"), socks.SOCKS5)
        return (
            ptype,
            self.proxy["host"],
            self.proxy["port"],
            True,  # rdns
            self.proxy.get("username"),
            self.proxy.get("password"),
        )

    async def connect(self) -> bool:
        """Initialize and connect the Telethon client.

        Returns:
            True if connected and authorized successfully.
        """
        session_path = str(Path(self.sessions_dir) / self.session_name)
        proxy = self._build_proxy()

        self.client = TelegramClient(
            session_path,
            self.api_id,
            self.api_hash,
            proxy=proxy,
        )

        try:
            await self.client.connect()
            if not await self.client.is_user_authorized():
                logger.warning(
                    "[bold yellow][%s][/bold yellow] Session not authorized – "
                    "interactive login required.",
                    self.session_name,
                )
                await self._interactive_login()

            self.is_active = True
            me = await self.client.get_me()
            display = me.first_name if me else self.session_name
            logger.info(
                "[bold green][%s][/bold green] Connected as %s",
                self.session_name,
                display,
            )
            return True

        except FloodWaitError as e:
            logger.error(
                "[%s] FloodWaitError: must wait %d seconds.",
                self.session_name,
                e.seconds,
            )
            return False
        except AuthKeyUnregisteredError:
            logger.error(
                "[%s] Session file is invalid or revoked. Delete the .session "
                "file and re-authorize.",
                self.session_name,
            )
            return False
        except Exception as exc:
            logger.error("[%s] Connection failed: %s", self.session_name, exc)
            return False

    async def _interactive_login(self) -> None:
        """Run interactive phone-code / 2FA login flow."""
        if self.client is None:
            return
        await self.client.send_code_request(self.phone)
        code = input(f"[{self.session_name}] Enter the code sent to {self.phone}: ")
        try:
            await self.client.sign_in(self.phone, code)
        except SessionPasswordNeededError:
            password = input(f"[{self.session_name}] 2FA password required: ")
            await self.client.sign_in(password=password)

    async def disconnect(self) -> None:
        """Gracefully disconnect the client."""
        if self.client and self.client.is_connected():
            await self.client.disconnect()
        self.is_active = False
        logger.info("[%s] Disconnected.", self.session_name)


class SessionManager:
    """Manages the lifecycle of multiple AccountSession instances."""

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self.sessions: list[AccountSession] = []
        self._build_sessions()

    def _build_sessions(self) -> None:
        """Create AccountSession objects from config."""
        api_id = int(self.config["api_id"])
        api_hash = str(self.config["api_hash"])
        sessions_dir = self.config.get("sessions_dir", "sessions")

        Path(sessions_dir).mkdir(parents=True, exist_ok=True)

        for acct in self.config["accounts"]:
            session = AccountSession(
                session_name=acct["session_name"],
                phone=acct["phone"],
                api_id=api_id,
                api_hash=api_hash,
                sessions_dir=sessions_dir,
                proxy=acct.get("proxy"),
            )
            self.sessions.append(session)

    async def connect_all(self) -> list[AccountSession]:
        """Connect all accounts concurrently.

        Returns:
            List of successfully connected sessions.
        """
        tasks = [session.connect() for session in self.sessions]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        active: list[AccountSession] = []
        for session, result in zip(self.sessions, results):
            if isinstance(result, Exception):
                logger.error(
                    "[%s] Error during connect: %s", session.session_name, result
                )
            elif result:
                active.append(session)

        logger.info(
            "Connected [bold]%d/%d[/bold] accounts.",
            len(active),
            len(self.sessions),
        )
        return active

    async def disconnect_all(self) -> None:
        """Disconnect all active sessions concurrently."""
        tasks = [s.disconnect() for s in self.sessions if s.is_active]
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        logger.info("All sessions disconnected.")

    def get_active_sessions(self) -> list[AccountSession]:
        """Return currently active sessions."""
        return [s for s in self.sessions if s.is_active]
