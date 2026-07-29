from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re
import shutil


def _safe_name(text: str, fallback: str = "poko_video") -> str:
    """Windowsで使えない文字を除去し、短い安全な名前へ変換する。"""
    cleaned = re.sub(r'[<>:"/\\|?*]', "", text)
    cleaned = re.sub(r"\s+", "_", cleaned).strip(" ._")
    return (cleaned[:60] or fallback)


def create_youtube_package(
    video_path: str,
    thumbnail_path: str | None,
    title: str,
    description: str,
    tags: str,
    theme: str,
    output_root: str | Path = "youtube_packages",
) -> Path:
    """
    YouTube投稿に必要なファイルを1つのフォルダへまとめる。

    作成内容:
      - video.mp4
      - thumbnail.png / jpg（指定された場合）
      - title.txt
      - description.txt
      - tags.txt
      - upload_checklist.txt
    """
    video = Path(video_path)
    if not video.exists():
        raise FileNotFoundError(f"完成動画が見つかりません。\n{video}")

    thumbnail = Path(thumbnail_path) if thumbnail_path else None
    if thumbnail is not None and not thumbnail.exists():
        raise FileNotFoundError(f"サムネイルが見つかりません。\n{thumbnail}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_name = f"{timestamp}_{_safe_name(theme)}"
    package = Path(output_root) / folder_name
    package.mkdir(parents=True, exist_ok=False)

    shutil.copy2(video, package / "video.mp4")

    if thumbnail is not None:
        suffix = thumbnail.suffix.lower()
        if suffix not in {".png", ".jpg", ".jpeg", ".webp"}:
            suffix = ".png"
        shutil.copy2(thumbnail, package / f"thumbnail{suffix}")

    (package / "title.txt").write_text(title.strip(), encoding="utf-8")
    (package / "description.txt").write_text(description.strip(), encoding="utf-8")
    (package / "tags.txt").write_text(tags.strip(), encoding="utf-8")

    checklist = """YouTube Shorts 投稿チェック

□ 動画が縦長 9:16 になっている
□ 音声・BGM・字幕を確認した
□ タイトルを貼り付けた
□ 説明文を貼り付けた
□ タグを必要に応じて貼り付けた
□ 視聴者設定を確認した
□ AI生成・改変コンテンツの申告を確認した
□ 公開設定を確認した
"""
    (package / "upload_checklist.txt").write_text(checklist, encoding="utf-8")

    return package
