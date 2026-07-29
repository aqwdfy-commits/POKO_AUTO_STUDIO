from pathlib import Path
import shutil
import subprocess


def ffmpeg_exists() -> bool:
    return shutil.which("ffmpeg") is not None


def add_bgm(video_path: str, bgm_path: str, output_path: str | Path, bgm_volume: float = 0.18) -> Path:
    if not ffmpeg_exists():
        raise RuntimeError("FFmpegが見つかりません。PATH設定を確認してください。")

    video = Path(video_path)
    bgm = Path(bgm_path)
    output = Path(output_path)

    if not video.exists():
        raise FileNotFoundError(f"動画が見つかりません。\n{video}")
    if not bgm.exists():
        raise FileNotFoundError(f"BGMが見つかりません。\n{bgm}")
    if not 0.0 <= bgm_volume <= 1.0:
        raise ValueError("BGM音量は0.0～1.0で指定してください。")

    output.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg", "-y",
        "-i", str(video),
        "-stream_loop", "-1",
        "-i", str(bgm),
        "-filter_complex",
        f"[1:a]volume={bgm_volume},afade=t=in:st=0:d=0.4[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v:0",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(output),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "BGM追加に失敗しました。")

    return output
