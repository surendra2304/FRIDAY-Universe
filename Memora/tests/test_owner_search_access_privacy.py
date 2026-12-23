import io
import logging

from uvicorn.logging import AccessFormatter
from apps.api.access_log_privacy import OwnerSearchAccessFilter


def test_owner_search_access_log_redacts_terms_but_keeps_status():
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(AccessFormatter("%(request_line)s %(status_code)s", use_colors=False))
    handler.addFilter(OwnerSearchAccessFilter())
    logger = logging.Logger("synthetic.access")
    logger.addHandler(handler)
    for status in (200, 401, 422, 503):
        logger.info('%s - "%s %s HTTP/%s" %d', "127.0.0.1:1234", "GET",
                    "/v1/memories/owner-search?q=synthetic+private+phrase&limit=5", "1.1", status)
    for path in ("/v1/memories/owner-search/?q=synthetic+private+phrase", "/health?probe=1"):
        logger.info('%s - "%s %s HTTP/%s" %d', "127.0.0.1:1234", "GET", path, "1.1", 200)
    contents = stream.getvalue()
    assert "synthetic" not in contents and "limit=5" not in contents and "owner-search?" not in contents
    assert contents.count("GET /v1/memories/owner-search") == 5
    for status in (200, 401, 422, 503):
        assert str(status) in contents
    assert "GET /health?probe=1" in contents


def test_unknown_access_record_shapes_do_not_emit_owner_query():
    filt = OwnerSearchAccessFilter()
    record = logging.LogRecord("uvicorn.access", logging.INFO, "", 0,
                               "GET /v1/memories/owner-search?q=synthetic-private", (), None)
    assert filt.filter(record) is False
    record = logging.LogRecord("uvicorn.access", logging.INFO, "", 0,
                               "GET /health?probe=1", (), None)
    assert filt.filter(record) is True
