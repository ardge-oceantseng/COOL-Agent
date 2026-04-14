class NtuCoolError(Exception):
    """Base exception."""


class SessionExpiredError(NtuCoolError):
    """HTTP 401 — cookie expired; user must re-run setup."""


class RateLimitError(NtuCoolError):
    """HTTP 429 — too many requests."""


class CourseNotFoundError(NtuCoolError):
    """Fuzzy match found nothing."""


class CourseAmbiguousError(NtuCoolError):
    """Fuzzy match returned multiple candidates."""

    def __init__(self, candidates: list[dict]) -> None:
        super().__init__("multiple course candidates")
        self.candidates = candidates
