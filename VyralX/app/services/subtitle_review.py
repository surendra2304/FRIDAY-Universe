"""Offline review queue for short, pre-cut clips with cleared original audio."""
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from .captions import write_srt


def _run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, timeout=120)


def _pcm(path):
    return _run("ffmpeg", "-nostdin", "-v", "error", "-i", str(path),
                "-map", "0:a:0", "-f", "hash", "-hash", "sha256", "-")


def render_review(source: Path, output: Path, cues: list, rights: str):
    source = source.resolve(strict=True)
    if not rights or not rights.strip() or not cues or source == output.resolve():
        raise ValueError("Require rights, captions and a separate destination")
    receipt_target = output.with_suffix(".review.json")
    for destination in (output, receipt_target):
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(f"Review destination already exists: {destination.name}")
    duration = float(_run("ffprobe", "-v", "error", "-select_streams", "v:0",
                          "-show_entries", "stream=duration", "-of", "csv=p=0", str(source)))
    if not 0 < duration <= 180 or float(cues[-1]["end_seconds"]) > duration:
        raise ValueError("Caption outside short")
    with TemporaryDirectory(dir=output.parent) as tmp:
        clip = Path(tmp) / "review.mp4"
        srt = write_srt(cues, Path(tmp) / "review.srt")
        _run("ffmpeg", "-nostdin", "-v", "error", "-i", str(source),
             "-map", "0:v:0", "-map", "0:a:0", "-vf", "subtitles=review.srt",
             "-c:v", "libx264", "-c:a", "copy", str(clip), cwd=tmp)
        original = _pcm(source)
        decoded = _pcm(clip)
        if original != decoded or decoded.strip().endswith(hashlib.sha256(b"").hexdigest().encode()):
            raise ValueError("Original audio missing or changed")
        evidence = dict(sha256=hashlib.sha256(clip.read_bytes()).hexdigest(),
                        rights=rights.strip(), captions=srt.read_text(),
                        duration=duration, narration=False, audio_match=True,
                        original_pcm=original.decode().strip(), rendered_pcm=decoded.decode().strip())
        receipt = Path(tmp) / "review.json"
        receipt.write_text(json.dumps(evidence, indent=2))
        # The temp directory shares the destination filesystem. Exclusive links
        # prevent overwriting a previous render or receipt even after preflight.
        output.hardlink_to(clip)
        try:
            receipt_target.hardlink_to(receipt)
        except OSError:
            output.unlink()
            raise
        return evidence


def reviewed_bytes(candidate: Path, approved: dict):
    """Give the offline sink only the bytes checked against a trusted receipt."""
    if not (approved.get("rights") or "").strip() or approved.get("audio_match") is not True:
        raise ValueError("Missing rights or audio review")
    data = candidate.read_bytes()
    if hashlib.sha256(data).hexdigest() != approved.get("sha256"):
        raise ValueError("File differs from reviewed render")
    return data
