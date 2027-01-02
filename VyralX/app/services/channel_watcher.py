"""Channel availability never authorizes uploads. Only the publish worker can upload."""


def check_channel_ready() -> bool:
    # The former readiness probe uploaded a private video.
    return False


def flush_pending_uploads():
    raise PermissionError("YouTube uploads require owner approval through /api/publish")


def watch_and_publish_loop(poll_interval: int = 15):
    flush_pending_uploads()


if __name__ == "__main__":
    watch_and_publish_loop()
