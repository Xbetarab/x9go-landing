"""Automated Posting Module – sends messages to target groups with rotation logic."""

import asyncio
import random
from typing import Any, Optional

from telethon.errors import (
    ChatWriteForbiddenError,
    FloodWaitError,
    SlowModeWaitError,
    UserBannedInChannelError,
)

from telegram_engine.modules.session_manager import AccountSession
from telegram_engine.utils.logger import get_logger

logger = get_logger()


class MessageRotator:
    """Handles message selection with random or sequential rotation."""

    def __init__(self, messages: list[str], mode: str = "random") -> None:
        """
        Args:
            messages: List of message strings to rotate through.
            mode: 'random' for randomized cycle, 'sequential' for ordered.
        """
        self.messages = list(messages)
        self.mode = mode
        self._index = 0
        self._shuffled: list[str] = []
        self._shuffle_index = 0

        if self.mode == "random":
            self._reshuffle()

    def _reshuffle(self) -> None:
        """Shuffle messages for a new random cycle."""
        self._shuffled = list(self.messages)
        random.shuffle(self._shuffled)
        self._shuffle_index = 0

    def next(self) -> str:
        """Get the next message according to rotation mode."""
        if self.mode == "sequential":
            msg = self.messages[self._index % len(self.messages)]
            self._index += 1
            return msg
        else:
            # Random cycle: every message sent once before reshuffling
            if self._shuffle_index >= len(self._shuffled):
                self._reshuffle()
            msg = self._shuffled[self._shuffle_index]
            self._shuffle_index += 1
            return msg

    def reset(self) -> None:
        """Reset the rotator to the beginning."""
        self._index = 0
        if self.mode == "random":
            self._reshuffle()


class AutoPoster:
    """Posts messages to target groups on behalf of one or more accounts."""

    def __init__(
        self,
        sessions: list[AccountSession],
        config: dict[str, Any],
        kill_event: asyncio.Event,
    ) -> None:
        self.sessions = sessions
        self.config = config
        self.kill_event = kill_event

        posting_cfg = config.get("posting", {})
        self.interval = posting_cfg.get("interval_seconds", 60)
        self.jitter = posting_cfg.get("jitter_seconds", 5)
        self.mode = posting_cfg.get("mode", "random")

        self.messages = config.get("messages", [])
        self.target_groups = config.get("target_groups", [])
        self.account_group_mapping: Optional[dict[str, list]] = posting_cfg.get(
            "account_group_mapping"
        )

        # Safety config
        safety = config.get("safety", {})
        self.flood_wait_auto_pause = safety.get("flood_wait_auto_pause", True)
        self.max_flood_wait = safety.get("max_flood_wait_seconds", 600)

        # Per-session rotators
        self._rotators: dict[str, MessageRotator] = {}

    def _get_rotator(self, session_name: str) -> MessageRotator:
        """Get or create a MessageRotator for a session."""
        if session_name not in self._rotators:
            self._rotators[session_name] = MessageRotator(self.messages, self.mode)
        return self._rotators[session_name]

    def _get_groups_for_session(self, session: AccountSession) -> list:
        """Determine which groups a given session should post to."""
        if (
            self.account_group_mapping
            and session.session_name in self.account_group_mapping
        ):
            return self.account_group_mapping[session.session_name]
        return self.target_groups

    def _compute_delay(self) -> float:
        """Calculate delay with human-like jitter."""
        base = self.interval
        jitter = random.uniform(-self.jitter, self.jitter)
        return max(1.0, base + jitter)

    async def _post_loop(self, session: AccountSession) -> None:
        """Main posting loop for a single account."""
        rotator = self._get_rotator(session.session_name)
        groups = self._get_groups_for_session(session)

        if not groups:
            logger.warning(
                "[%s] No target groups assigned. Poster idle.", session.session_name
            )
            return

        logger.info(
            "[%s] Poster started – %d groups, mode=%s, interval=%ds ±%ds",
            session.session_name,
            len(groups),
            self.mode,
            self.interval,
            self.jitter,
        )

        while not self.kill_event.is_set():
            message = rotator.next()

            for group in groups:
                if self.kill_event.is_set():
                    break
                await self._send_to_group(session, group, message)

            delay = self._compute_delay()
            logger.debug(
                "[%s] Sleeping %.1fs before next post.", session.session_name, delay
            )
            try:
                await asyncio.wait_for(self.kill_event.wait(), timeout=delay)
                break  # kill_event was set
            except asyncio.TimeoutError:
                pass  # normal timeout, continue loop

        logger.info("[%s] Poster stopped.", session.session_name)

    async def _send_to_group(
        self, session: AccountSession, group: Any, message: str
    ) -> bool:
        """Send a single message to a group, handling errors gracefully."""
        if session.client is None:
            return False
        try:
            await session.client.send_message(group, message)
            logger.info(
                "[%s] ✉ Sent to [bold]%s[/bold]: %s",
                session.session_name,
                group,
                message[:60] + ("..." if len(message) > 60 else ""),
            )
            return True

        except FloodWaitError as e:
            logger.warning(
                "[%s] FloodWait: %d seconds for group %s",
                session.session_name,
                e.seconds,
                group,
            )
            if self.flood_wait_auto_pause and e.seconds <= self.max_flood_wait:
                logger.info(
                    "[%s] Auto-pausing for %ds...", session.session_name, e.seconds
                )
                await asyncio.sleep(e.seconds)
            elif e.seconds > self.max_flood_wait:
                logger.error(
                    "[%s] FloodWait %ds exceeds max (%ds). Stopping poster for this account.",
                    session.session_name,
                    e.seconds,
                    self.max_flood_wait,
                )
                self.kill_event.set()
            return False

        except SlowModeWaitError as e:
            logger.warning(
                "[%s] SlowMode in %s: wait %d seconds.",
                session.session_name,
                group,
                e.seconds,
            )
            await asyncio.sleep(e.seconds)
            return False

        except (ChatWriteForbiddenError, UserBannedInChannelError) as e:
            logger.error(
                "[%s] Cannot write to %s: %s",
                session.session_name,
                group,
                type(e).__name__,
            )
            return False

        except Exception as exc:
            logger.error(
                "[%s] Unexpected error posting to %s: %s",
                session.session_name,
                group,
                exc,
            )
            return False

    async def start(self) -> None:
        """Start posting loops for all active sessions concurrently."""
        if not self.messages:
            logger.warning("No messages configured. Poster will not start.")
            return

        tasks = [
            self._post_loop(session) for session in self.sessions if session.is_active
        ]
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def start_background(self) -> list[asyncio.Task]:
        """Launch posting loops as background tasks and return them."""
        if not self.messages:
            logger.warning("No messages configured. Poster will not start.")
            return []

        tasks: list[asyncio.Task] = []
        for session in self.sessions:
            if session.is_active:
                task = asyncio.create_task(
                    self._post_loop(session),
                    name=f"poster-{session.session_name}",
                )
                tasks.append(task)
        return tasks
