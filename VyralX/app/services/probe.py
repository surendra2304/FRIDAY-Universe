import json
import math
import subprocess
from pathlib import Path

from app.config import get_settings


def probe_media(path: str | Path) -> dict:
    file_path = Path(path).resolve()
    if not file_path.is_file():
        raise FileNotFoundError("Media file does not exist")
    settings = get_settings()
    result = subprocess.run(
        [settings.ffprobe_bin, "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,width,height,duration,display_aspect_ratio:"
         "stream_side_data=rotation", "-of", "json", str(file_path)],
        capture_output=True, text=True, timeout=30, check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr[-1000:] or "ffprobe failed")
    data = json.loads(result.stdout)
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    audio = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]

    def stream_duration(stream: dict) -> float | None:
        try:
            value = float(stream["duration"])
        except (KeyError, TypeError, ValueError, OverflowError):
            return None
        return value if math.isfinite(value) else None

    width = int(video.get("width") or 0)
    height = int(video.get("height") or 0)
    # Use the visible shape, not just coded pixels. MP4 display matrices
    # can turn a portrait-coded stream sideways; non-square pixels can
    # also make it wider than it is tall.
    display_width, display_height = width, height
    aspect = video.get("display_aspect_ratio")
    rotation = next((data["rotation"] for data in video.get("side_data_list", [])
                     if "rotation" in data), 0)
    try:
        if aspect and aspect not in ("N/A", "0:1"):
            display_width, display_height = map(int, aspect.split(":"))
        rotation = int(rotation) % 360
    except (AttributeError, TypeError, ValueError, OverflowError):
        display_width = display_height = 0
    if rotation in (90, 270):
        display_width, display_height = display_height, display_width
    return {
        "display_is_portrait": rotation in (0, 90, 180, 270) and 0 < display_width < display_height,
        "video_duration_seconds": stream_duration(video),
        "audio_duration_seconds": stream_duration(audio[0]) if audio else None,
        "duration_seconds": float(data.get("format", {}).get("duration") or 0),
        "width": width,
        "height": height,
        "audio_stream_count": len(audio),
    }
