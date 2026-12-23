"""Keep owner-memory search terms out of HTTP access logs."""
import logging

_OWNER_SEARCH_PATH = "/v1/memories/owner-search"


class OwnerSearchAccessFilter(logging.Filter):
    """Preserve method, path and response status, but remove the raw query."""

    def filter(self, record: logging.LogRecord) -> bool:
        # Uvicorn's access formatter expects exactly five positional args.
        args = record.args
        if isinstance(args, tuple) and len(args) == 5 and isinstance(args[2], str):
            path, sep, _query = args[2].partition("?")
            if sep and path.rstrip("/") == _OWNER_SEARCH_PATH:
                record.args = (*args[:2], path, *args[3:])
            return True
        # If an alternative access logger emits a preformatted sensitive URL,
        # do not risk retaining the query. Standard records retain status.
        try:
            message = record.getMessage()
        except Exception:
            return False
        return not (_OWNER_SEARCH_PATH in message and "?" in message)


def install_owner_search_access_filter() -> None:
    access_logger = logging.getLogger("uvicorn.access")
    if not any(isinstance(f, OwnerSearchAccessFilter) for f in access_logger.filters):
        access_logger.addFilter(OwnerSearchAccessFilter())
