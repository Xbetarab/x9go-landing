"""Auto-Responder (DM Engine) – listens for incoming PMs and replies automatically."""

import asyncio
from typing import Any, Optional

from telethon import events
from telethon.errors import FloodWaitError
from telethon.tl.types import User

from telegram_engine.modules.session_manager import AccountSession
from telegram_engine.utils.logger import get_logger

logger = get_logger()


class KeywordMatcher:
    """Matches incoming messages against keyword-response rules."""

    def __init__(self, keyword_responses: list[dict[str, Any]]) -> None:
        """
        Args:
            keyword_responses: List of dicts with 'keywords' (list[str]) and 'response' (str).
        """
        self.rules: list[tuple[list[str], str]] = []
        for rule in keyword_responses:
            keywords = [kw.lower() for kw in rule.get("keywords", [])]
            response = rule.get("response", "")
            if keywords and response:
                self.rules.append((keywords, response))

    def match(self, text: str) -> Optional[str]:
        """Return the first matching response for the given text, or None."""
        text_lower = text.lower()
        for keywords, response in self.rules:
            if any(kw in text_lower for kw in keywords):
                return response
        return None


class AutoResponder:
    """Registers event handlers on Telethon clients to auto-reply to DMs."""

    def __init__(
        self,
        sessions: list[AccountSession],
        config: dict[str, Any],
        kill_event: asyncio.Event,
    ) -> None:
        self.sessions = sessions
        self.config = config
        self.kill_event = kill_event

        responder_cfg = config.get("auto_responder", {})
        self.default_greeting = responder_cfg.get(
            "default_greeting",
            "Hi! Thanks for reaching out.",
        )
        keyword_rules = responder_cfg.get("keyword_responses", [])
        self.matcher = KeywordMatcher(keyword_rules)

        # Safety config
        safety = config.get("safety", {})
        self.flood_wait_auto_pause = safety.get("flood_wait_auto_pause", True)
        self.max_flood_wait = safety.get("max_flood_wait_seconds", 600)

        # Track which users we've already greeted per session to avoid duplicates
        self._greeted: dict[str, set[int]] = {}

    def _get_reply(self, text: str) -> str:
        """Determine the reply for an incoming message."""
        keyword_reply = self.matcher.match(text)
        if keyword_reply:
            return keyword_reply
        return self.default_greeting

    async def _register_handler(self, session: AccountSession) -> None:
        """Register an incoming-message event handler on a session's client."""
        if session.client is None:
            return

        self._greeted[session.session_name] = set()

        @session.client.on(
            events.NewMessage(incoming=True, func=lambda e: e.is_private)
        )
        async def _on_private_message(event: events.NewMessage.Event) -> None:
            if self.kill_event.is_set():
                return

            sender: Optional[User] = await event.get_sender()
            if sender is None or sender.bot:
                return

            sender_id = sender.id
            text = event.raw_text or ""
            sender_name = sender.first_name or str(sender_id)

            logger.info(
                "[%s] DM from [bold]%s[/bold] (%d): %s",
                session.session_name,
                sender_name,
                sender_id,
                text[:80] + ("..." if len(text) > 80 else ""),
            )

            reply = self._get_reply(text)

            try:
                await event.reply(reply)
                logger.info(
                    "[%s] Replied to %s: %s",
                    session.session_name,
                    sender_name,
                    reply[:60] + ("..." if len(reply) > 60 else ""),
                )

                # Mark as greeted
                self._greeted[session.session_name].add(sender_id)

            except FloodWaitError as e:
                logger.warning(
                    "[%s] FloodWait on reply: %d seconds.",
                    session.session_name,
                    e.seconds,
                )
                if self.flood_wait_auto_pause and e.seconds <= self.max_flood_wait:
                    await asyncio.sleep(e.seconds)
                    try:
                        await event.reply(reply)
                    except Exception as exc:
                        logger.error(
                            "[%s] Retry reply failed: %s",
                            session.session_name,
                            exc,
                        )
            except Exception as exc:
                logger.error(
                    "[%s] Error replying to %s: %s",
                    session.session_name,
                    sender_name,
                    exc,
                )

        logger.info("[%s] Auto-responder handler registered.", session.session_name)

    async def start(self) -> None:
        """Register event handlers on all active sessions."""
        for session in self.sessions:
            if session.is_active:
                await self._register_handler(session)

        logger.info(
            "Auto-responder active on [bold]%d[/bold] accounts.",
            sum(1 for s in self.sessions if s.is_active),
        )

    async def run_until_killed(self) -> None:
        """Block until the kill event is set, keeping event handlers alive."""
        await self.kill_event.wait()
        logger.info("Auto-responder shutting down.")
