"""Context Manager — manages multi-turn conversation state."""
from __future__ import annotations
from typing import Any
from config.logging import get_logger
logger = get_logger(__name__)

class ContextManager:
    """Manages conversation context across multi-turn interactions."""
    def __init__(self) -> None:
        self._sessions: dict[str, dict[str, Any]] = {}

    def get_context(self, session_id: str | None) -> dict[str, Any] | None:
        if not session_id:
            return None
        return self._sessions.get(session_id)

    def update_context(self, session_id: str | None, updates: dict[str, Any]) -> None:
        if not session_id:
            return
        if session_id not in self._sessions:
            self._sessions[session_id] = {}
        self._sessions[session_id].update(updates)
        logger.debug("Context updated", session_id=session_id, keys=list(updates.keys()))

    def clear_context(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)
