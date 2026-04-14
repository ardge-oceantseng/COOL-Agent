class NtuCoolError(Exception):
    """Base exception."""


class SessionExpiredError(NtuCoolError):
    """HTTP 401 and /users/self also fails — cookie expired; re-run setup."""


class PermissionDeniedError(NtuCoolError):
    """HTTP 401 on a specific resource while /users/self still succeeds.

    Canvas uses 401 (not 403) when an instructor hides a tab such as Files
    from students. The session is valid; the resource is just unavailable.
    """


class RateLimitError(NtuCoolError):
    """HTTP 429 — too many requests."""


class CourseNotFoundError(NtuCoolError):
    """Fuzzy match found nothing."""


class CourseAmbiguousError(NtuCoolError):
    """Fuzzy match returned multiple candidates."""

    def __init__(self, candidates: list[dict]) -> None:
        super().__init__("multiple course candidates")
        self.candidates = candidates
