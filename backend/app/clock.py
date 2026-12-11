"""A testable clock.

Business rules that depend on the current time receive a ``Clock`` so that tests
can freeze time instead of depending on the wall clock.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone


def utcnow() -> datetime:
    """Current time as a timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


class Clock(ABC):
    @abstractmethod
    def now(self) -> datetime:
        """Return the current instant as an aware UTC datetime."""


class SystemClock(Clock):
    def now(self) -> datetime:
        return utcnow()


class FixedClock(Clock):
    """A clock frozen at a specific instant, used in tests."""

    def __init__(self, fixed: datetime) -> None:
        self._fixed = fixed

    def now(self) -> datetime:
        return self._fixed


def get_clock() -> Clock:
    """FastAPI dependency returning the real clock; tests override this."""
    return SystemClock()
