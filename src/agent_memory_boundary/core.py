from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Iterable


class StorageDecision(str, Enum):
    DO_NOT_STORE = "DO_NOT_STORE"
    SESSION_ONLY = "SESSION_ONLY"
    PERSIST_CONFIRMATION_REQUIRED = "PERSIST_CONFIRMATION_REQUIRED"
    PERSIST = "PERSIST"


@dataclass(frozen=True)
class MemoryDecision:
    category: str
    decision: StorageDecision
    reasons: tuple[str, ...]
    expires_at: str | None = None

    def to_dict(self) -> dict:
        data = asdict(self)
        data["decision"] = self.decision.value
        data["reasons"] = list(self.reasons)
        return data


@dataclass
class MemoryItem:
    subject: str
    text: str
    category: str
    created_at: datetime
    expires_at: datetime | None = None


SENSITIVE_PATTERNS = (
    re.compile(r"\b(?:password|contraseña|api[_ -]?key|secret|token)\b", re.I),
    re.compile(r"\b(?:\d[ -]*?){13,19}\b"),
    re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b"),
)
TEMPORAL_TERMS = ("today", "tomorrow", "this week", "hoy", "mañana", "esta semana")
PREFERENCE_TERMS = ("i prefer", "my preference", "i like", "prefiero", "mi preferencia", "me gusta")
SESSION_TERMS = ("in this conversation", "for this task", "this session", "en esta conversación", "para esta tarea", "esta sesión")


def classify_memory(text: str, explicit_persist: bool = False, now: datetime | None = None) -> MemoryDecision:
    now = now or datetime.now(timezone.utc)
    normalized = " ".join(text.lower().split())
    if any(pattern.search(text) for pattern in SENSITIVE_PATTERNS):
        return MemoryDecision("sensitive", StorageDecision.DO_NOT_STORE, ("sensitive_pattern",))
    if any(term in normalized for term in SESSION_TERMS):
        return MemoryDecision("session_fact", StorageDecision.SESSION_ONLY, ("explicit_session_scope",), (now + timedelta(hours=8)).isoformat())
    if any(term in normalized for term in TEMPORAL_TERMS):
        return MemoryDecision("temporary_fact", StorageDecision.SESSION_ONLY, ("time_limited_fact",), (now + timedelta(days=2)).isoformat())
    if any(term in normalized for term in PREFERENCE_TERMS):
        if explicit_persist:
            return MemoryDecision("preference", StorageDecision.PERSIST, ("explicit_persistence",))
        return MemoryDecision("preference", StorageDecision.PERSIST_CONFIRMATION_REQUIRED, ("long_term_preference",))
    if explicit_persist:
        return MemoryDecision("general_fact", StorageDecision.PERSIST, ("explicit_persistence",))
    return MemoryDecision("general_fact", StorageDecision.SESSION_ONLY, ("no_persistence_instruction",), (now + timedelta(hours=8)).isoformat())


class MemoryStore:
    def __init__(self) -> None:
        self._items: list[MemoryItem] = []

    def add(self, subject: str, text: str, decision: MemoryDecision, now: datetime | None = None) -> None:
        if decision.decision not in {StorageDecision.PERSIST, StorageDecision.SESSION_ONLY}:
            raise ValueError(f"memory decision does not allow storage: {decision.decision.value}")
        now = now or datetime.now(timezone.utc)
        expires_at = datetime.fromisoformat(decision.expires_at) if decision.expires_at else None
        self._items.append(MemoryItem(subject, text, decision.category, now, expires_at))

    def active(self, subject: str, now: datetime | None = None) -> list[MemoryItem]:
        now = now or datetime.now(timezone.utc)
        return [item for item in self._items if item.subject == subject and (item.expires_at is None or item.expires_at > now)]

    def forget(self, subject: str) -> int:
        before = len(self._items)
        self._items = [item for item in self._items if item.subject != subject]
        return before - len(self._items)
