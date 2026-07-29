from pathlib import Path
import shutil
import subprocess


def ffmpeg_exists() -> bool:
    """FFmpegがPATHから実行できるか確認する。"""
    return shutil.which("ffmpeg") is not None


def merge_video(video_path: str | Path, audio_path: str | Path, output_path: str | Path) -> Path:
    """MP4動画と音声を結合し、完成したMP4のPathを返す。"""
    if not ffmpeg_exists():
        raise RuntimeError("FFmpegが見つかりません。PATH設定を確認してください。")

    video = Path(video_path)
    audio = Path(audio_path)
    output = Path(output_path)

    if not video.is_file():
        raise FileNotFoundError(f"動画ファイルが見つかりません: {video}")
    if not audio.is_file():
        raise FileNotFoundError(f"音声ファイルが見つかりません: {audio}")

    output.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video),
        "-i", str(audio),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(output),
    ]

    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=creationflags,
    )

    if result.returncode != 0:
        detail = result.stderr.strip() or "FFmpegから詳細なエラーが返されませんでした。"
        raise RuntimeError(detail)

    if not output.is_file():
        raise RuntimeError("FFmpegは完了しましたが、出力ファイルを確認できませんでした。")

    return output
