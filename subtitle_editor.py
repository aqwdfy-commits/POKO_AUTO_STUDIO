from pathlib import Path
import subprocess
import shutil


def ffmpeg_exists():
    return shutil.which("ffmpeg") is not None


def burn_subtitles(video_path, subtitle_file, output_path):
    if not ffmpeg_exists():
        raise RuntimeError("FFmpegが見つかりません。")

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-vf", f"subtitles={subtitle_file}",
        "-c:a", "copy",
        str(output)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    return output