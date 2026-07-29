import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from pathlib import Path
import subprocess
import shutil
import webbrowser
import os

from audio_editor import add_bgm
from thumbnail_editor import create_thumbnail
from youtube_export import create_youtube_package
from logger import AppLogger
from tkinter import scrolledtext

APP_TITLE = "POKO AUTO STUDIO v2.3 Day9 Progress"
DEEVID_URL = "https://deevid.ai/"
YOUTUBE_STUDIO_URL = "https://studio.youtube.com/"

STORIES = {
    "Lost Bunny": {"animal": "baby bunny", "emoji": "🐰", "problem": "crying alone because it cannot find its mother", "ending": "Poko reunites the bunny with its mother"},
    "Lost Kitten": {"animal": "tiny kitten", "emoji": "🐱", "problem": "stuck in a tree and calling for help", "ending": "Poko safely helps the kitten return to its family"},
    "Lost Duck": {"animal": "little yellow duck", "emoji": "🦆", "problem": "lost beside a sparkling river", "ending": "Poko helps the duck find its mother"},
    "Lost Puppy": {"animal": "tiny puppy", "emoji": "🐶", "problem": "shivering alone in the rain", "ending": "Poko walks the puppy safely home"},
    "Magic Rainbow": {"animal": "friendly baby bunny", "emoji": "🌈", "problem": "watching a magical rainbow appear after the rain", "ending": "Poko and the bunny discover sparkling lights"},
    "Little Star": {"animal": "glowing little star", "emoji": "⭐", "problem": "lying alone on the forest floor after falling from the sky", "ending": "Poko helps the star fly back into the night sky"},
}


def ffmpeg_exists() -> bool:
    return shutil.which("ffmpeg") is not None


def run_ffmpeg(command: list[str]) -> None:
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "FFmpeg処理に失敗しました。")


def merge_video(video_path: str, audio_path: str, output_path: Path) -> Path:
    if not ffmpeg_exists():
        raise RuntimeError("FFmpegが見つかりません。")
    video = Path(video_path)
    audio = Path(audio_path)
    if not video.exists():
        raise FileNotFoundError(f"動画が見つかりません。\n{video}")
    if not audio.exists():
        raise FileNotFoundError(f"音声が見つかりません。\n{audio}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg([
        "ffmpeg", "-y", "-i", str(video), "-i", str(audio),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", str(output_path),
    ])
    return output_path


def escape_subtitle_path(path: Path) -> str:
    text = str(path.resolve()).replace("\\", "/")
    return text.replace(":", r"\:").replace("'", r"\'")


def burn_subtitles(video_path: str, subtitle_path: str, output_path: Path) -> Path:
    if not ffmpeg_exists():
        raise RuntimeError("FFmpegが見つかりません。")
    video = Path(video_path)
    subtitle = Path(subtitle_path)
    if not video.exists():
        raise FileNotFoundError(f"動画が見つかりません。\n{video}")
    if not subtitle.exists():
        raise FileNotFoundError(f"字幕が見つかりません。\n{subtitle}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    subtitle_filter = (
        f"subtitles='{escape_subtitle_path(subtitle)}':"
        "force_style='FontName=Arial,FontSize=18,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,BorderStyle=1,Outline=3,Shadow=1,Alignment=8,MarginV=90'"
    )
    run_ffmpeg([
        "ffmpeg", "-y", "-i", str(video), "-vf", subtitle_filter,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "copy", "-movflags", "+faststart", str(output_path),
    ])
    return output_path


def create_content(theme: str, duration: int) -> dict[str, str]:
    story = STORIES[theme]
    animal = story["animal"]
    emoji = story["emoji"]
    prompt = f"""Use the uploaded Poko character sheet as the visual reference.
Keep Poko's appearance consistent.

A cute original 3D animated scene in a bright magical forest.
A {animal} is {story['problem']}.
Poko notices the friend and gently helps.
{story['ending']}. Everyone smiles at the end.

Child-friendly animation, colorful flowers, soft sunlight,
smooth movement, vertical 9:16, {duration} seconds,
no text, no logos, no watermark."""

    if duration == 6:
        narration = "Oh no!\n\nPoko is here!\n\nYou're safe now!"
        subtitles = "0.0–1.4 sec\n😱 OH NO!\n\n1.4–3.6 sec\n🐼 Poko is here!\n\n3.6–6.0 sec\n❤️ You're safe now!"
    else:
        narration = "Oh no! Our little friend needs help!\n\nDon't worry. Poko is here!\n\nYay! Everyone is safe now!"
        subtitles = "0.0–2.0 sec\n😱 OH NO!\n\n2.0–5.0 sec\n🐼 Poko is here!\n\n5.0–8.0 sec\n❤️ Everyone is safe!"

    return {
        "prompt": prompt,
        "narration": narration,
        "subtitles": subtitles,
        "title": f"{emoji} Poko Saves a Little Friend! 🐼❤️ #Shorts",
        "description": f"Poko helps a {animal} in a magical forest! 🐼{emoji}\n\nA tiny story about kindness and friendship.\nSubscribe for more Poko adventures!\n\n#Shorts #Poko #BabyPanda #CuteAnimals #KidsStories #Animation",
        "tags": f"Poko, Baby Panda, Cute Animals, Kids Stories, 3D Animation, {theme}, YouTube Shorts",
    }


class PokoAutoStudio(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1160x900")
        self.minsize(960, 760)

        self.theme_var = tk.StringVar(value="Lost Bunny")
        self.duration_var = tk.IntVar(value=6)
        self.video_path_var = tk.StringVar(value="動画は未選択です")
        self.audio_path_var = tk.StringVar(value="音声は未選択です")
        self.subtitle_path_var = tk.StringVar(value="字幕は未選択です")
        self.bgm_path_var = tk.StringVar(value="BGMは未選択です")
        self.image_path_var = tk.StringVar(value="画像は未選択です")
        self.bgm_volume_var = tk.DoubleVar(value=0.18)
        self.status_var = tk.StringVar(value="テーマを選んで作成開始を押してください。")
        self.text_boxes: dict[str, tk.Text] = {}
        self.last_project_folder: Path | None = None
        self.logger = AppLogger()

        self.create_styles()
        self.create_widgets()

    def create_styles(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("vista")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Yu Gothic UI", 22, "bold"))
        style.configure("Heading.TLabel", font=("Yu Gothic UI", 11, "bold"))
        style.configure("Action.TButton", font=("Yu Gothic UI", 11, "bold"))

    def create_widgets(self) -> None:
        main = ttk.Frame(self, padding=18)
        main.pack(fill="both", expand=True)
        ttk.Label(main, text="🐼 POKO AUTO STUDIO", style="Title.TLabel").pack(anchor="w")
        ttk.Label(main, text="動画・音声・字幕・BGMをまとめて編集").pack(anchor="w", pady=(0, 12))
        self.create_settings_area(main)
        self.create_file_area(main)
        self.create_service_area(main)
        self.create_tabs(main)
        ttk.Label(main, textvariable=self.status_var).pack(anchor="w", pady=(8, 0))

        log_frame = ttk.LabelFrame(main, text="📊 ログ", padding=6)
        log_frame.pack(fill="x", expand=False, pady=(8, 0))

        self.log_box = scrolledtext.ScrolledText(
            log_frame,
            height=6,
            state="disabled",
            wrap="word",
            font=("Consolas", 10),
        )
        self.log_box.pack(fill="both", expand=True)

        self.write_log("POKO AUTO STUDIOを起動しました。")

        progress_frame = ttk.LabelFrame(main, text="⏳ 進捗", padding=6)
        progress_frame.pack(fill="x", pady=(8, 0))

        self.progress = ttk.Progressbar(
            progress_frame,
            orient="horizontal",
            mode="determinate",
            maximum=100,
        )
        self.progress.pack(fill="x")

        self.progress_label = ttk.Label(progress_frame, text="待機中")
        self.progress_label.pack(anchor="w", pady=(4, 0))

    def create_settings_area(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="動画設定", padding=12)
        frame.pack(fill="x")
        ttk.Label(frame, text="テーマ", style="Heading.TLabel").grid(row=0, column=0)
        ttk.Combobox(frame, textvariable=self.theme_var, values=list(STORIES.keys()), state="readonly", width=23).grid(row=0, column=1, padx=10)
        ttk.Label(frame, text="時間", style="Heading.TLabel").grid(row=0, column=2, padx=(20, 8))
        ttk.Radiobutton(frame, text="6秒", variable=self.duration_var, value=6).grid(row=0, column=3)
        ttk.Radiobutton(frame, text="8秒", variable=self.duration_var, value=8).grid(row=0, column=4)
        ttk.Button(frame, text="🚀 作成開始", command=self.generate).grid(row=0, column=5, padx=(25, 5))
        ttk.Button(frame, text="💾 保存", command=self.save_project).grid(row=0, column=6, padx=5)

    def create_file_area(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="素材ファイル", padding=12)
        frame.pack(fill="x", pady=(10, 0))
        items = [
            ("🎬 MP4動画を選択", self.select_video, self.video_path_var),
            ("🎙 音声を選択", self.select_audio, self.audio_path_var),
            ("📝 SRT字幕を選択", self.select_subtitle, self.subtitle_path_var),
            ("🎵 BGMを選択", self.select_bgm, self.bgm_path_var),
            ("🖼 画像を選択", self.select_image, self.image_path_var),
        ]
        for row, (label, command, variable) in enumerate(items):
            ttk.Button(frame, text=label, command=command).grid(row=row, column=0, sticky="w", pady=4)
            ttk.Label(frame, textvariable=variable).grid(row=row, column=1, sticky="w", padx=12)

        ttk.Label(frame, text="BGM音量").grid(row=5, column=0, sticky="w", pady=(8, 0))
        ttk.Scale(frame, from_=0.05, to=0.50, variable=self.bgm_volume_var, orient="horizontal", length=240).grid(row=5, column=1, sticky="w", padx=12, pady=(8, 0))

        actions = ttk.Frame(frame)
        actions.grid(row=6, column=0, columnspan=2, sticky="w", pady=(12, 0))
        ttk.Button(actions, text="🎬 動画を結合", style="Action.TButton", command=self.merge_selected_video).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="📝 字幕を追加", style="Action.TButton", command=self.add_subtitles).pack(side="left", padx=8)
        ttk.Button(actions, text="🎵 BGMを追加", style="Action.TButton", command=self.add_selected_bgm).pack(side="left", padx=8)
        ttk.Button(actions, text="🖼 サムネイル作成", style="Action.TButton", command=self.make_thumbnail).pack(side="left", padx=8)
        ttk.Button(actions, text="📦 YouTubeセット", style="Action.TButton", command=self.make_youtube_package).pack(side="left", padx=8)
        ttk.Button(actions, text="📁 outputを開く", command=self.open_output_folder).pack(side="left", padx=8)
        frame.columnconfigure(1, weight=1)

    def create_service_area(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="サービス", padding=10)
        frame.pack(fill="x", pady=(10, 0))
        ttk.Button(frame, text="🌐 DeeVid AI", command=lambda: webbrowser.open(DEEVID_URL)).pack(side="left", padx=5)
        ttk.Button(frame, text="📺 YouTube Studio", command=lambda: webbrowser.open(YOUTUBE_STUDIO_URL)).pack(side="left", padx=5)
        ttk.Button(frame, text="📁 projects", command=self.open_projects_folder).pack(side="left", padx=5)

    def create_tabs(self, parent: ttk.Frame) -> None:
        notebook = ttk.Notebook(parent)
        notebook.pack(fill="both", expand=True, pady=(12, 0))
        tabs = [
            ("prompt", "🎬 動画プロンプト"),
            ("narration", "🎙 ナレーション"),
            ("subtitles", "📝 字幕"),
            ("title", "📺 タイトル"),
            ("description", "📄 説明文"),
            ("tags", "🏷 タグ"),
        ]
        for key, label in tabs:
            tab = ttk.Frame(notebook, padding=10)
            notebook.add(tab, text=label)
            box = tk.Text(tab, wrap="word", font=("Yu Gothic UI", 11), padx=10, pady=10)
            box.pack(fill="both", expand=True)
            ttk.Button(tab, text="📋 コピー", command=lambda current_key=key: self.copy_text(current_key)).pack(anchor="e", pady=(8, 0))
            self.text_boxes[key] = box

    def generate(self) -> None:
        content = create_content(self.theme_var.get(), self.duration_var.get())
        for key, value in content.items():
            box = self.text_boxes[key]
            box.delete("1.0", tk.END)
            box.insert("1.0", value)
        self.status_var.set("✅ 投稿素材を生成しました。")
        self.write_log(f"投稿素材を生成しました：{self.theme_var.get()} / {self.duration_var.get()}秒")

    def select_video(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("MP4", "*.mp4")])
        if path:
            self.video_path_var.set(path)
            self.write_log(f"動画を選択しました：{path}")

    def select_audio(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("音声", "*.mp3 *.wav *.m4a"), ("すべて", "*.*")])
        if path:
            self.audio_path_var.set(path)
            self.write_log(f"音声を選択しました：{path}")

    def select_subtitle(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("SRT", "*.srt")])
        if path:
            self.subtitle_path_var.set(path)
            self.write_log(f"字幕を選択しました：{path}")

    def select_bgm(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("BGM", "*.mp3 *.wav *.m4a"), ("すべて", "*.*")])
        if path:
            self.bgm_path_var.set(path)
            self.write_log(f"BGMを選択しました：{path}")

    def select_image(self) -> None:
        path = filedialog.askopenfilename(
            title="サムネイル用画像を選択",
            filetypes=[
                ("画像", "*.png *.jpg *.jpeg *.webp"),
                ("すべて", "*.*"),
            ],
        )
        if path:
            self.image_path_var.set(path)
            self.status_var.set("🖼 サムネイル用画像を選択しました。")
            self.write_log(f"サムネイル用画像を選択しました：{path}")

    def merge_selected_video(self) -> None:
        video = self.video_path_var.get()
        audio = self.audio_path_var.get()
        if video == "動画は未選択です" or audio == "音声は未選択です":
            messagebox.showwarning("確認", "動画と音声を選択してください。")
            return
        output = Path("output") / f"poko_voice_{datetime.now():%Y%m%d_%H%M%S}.mp4"
        try:
            self.status_var.set("⏳ 動画と音声を結合中…")
            self.write_log("動画と音声の結合を開始しました。")
            self.update_progress(10, "動画と音声を確認中…")
            self.update_progress(55, "動画と音声を結合中…")
            result = merge_video(video, audio, output)
            self.status_var.set(f"✅ 完成：{result.resolve()}")
            self.write_log(f"処理が完了しました：{result.resolve()}")
            self.update_progress(100, "動画結合が完了しました。")
            messagebox.showinfo("完成", str(result.resolve()))
        except Exception as error:
            self.update_progress(0, "動画結合に失敗しました。")
            self.write_log(f"動画結合エラー：{error}")
            messagebox.showerror("結合エラー", str(error))

    def add_subtitles(self) -> None:
        video = self.video_path_var.get()
        subtitle = self.subtitle_path_var.get()
        if video == "動画は未選択です" or subtitle == "字幕は未選択です":
            messagebox.showwarning("確認", "動画とSRT字幕を選択してください。")
            return
        output = Path("output") / f"poko_subtitle_{datetime.now():%Y%m%d_%H%M%S}.mp4"
        try:
            self.status_var.set("⏳ 字幕を追加中…")
            self.write_log("字幕追加を開始しました。")
            self.update_progress(10, "字幕ファイルを確認中…")
            self.update_progress(55, "字幕を動画へ焼き込み中…")
            result = burn_subtitles(video, subtitle, output)
            self.status_var.set(f"✅ 完成：{result.resolve()}")
            self.write_log(f"処理が完了しました：{result.resolve()}")
            self.update_progress(100, "動画結合が完了しました。")
            messagebox.showinfo("完成", str(result.resolve()))
        except Exception as error:
            self.update_progress(0, "字幕追加に失敗しました。")
            self.write_log(f"字幕エラー：{error}")
            messagebox.showerror("字幕エラー", str(error))

    def add_selected_bgm(self) -> None:
        video = self.video_path_var.get()
        bgm = self.bgm_path_var.get()
        if video == "動画は未選択です":
            messagebox.showwarning("確認", "BGMを付ける動画を選択してください。")
            return
        if bgm == "BGMは未選択です":
            messagebox.showwarning("確認", "BGMファイルを選択してください。")
            return
        output = Path("output") / f"poko_bgm_{datetime.now():%Y%m%d_%H%M%S}.mp4"
        try:
            self.status_var.set("⏳ BGMを追加中…")
            self.write_log("BGM追加を開始しました。")
            self.update_progress(10, "BGMを確認中…")
            self.update_progress(55, "BGMを動画へ合成中…")
            result = add_bgm(video, bgm, output, float(self.bgm_volume_var.get()))
            self.status_var.set(f"✅ BGM付き動画完成：{result.resolve()}")
            self.write_log(f"BGM付き動画が完成しました：{result.resolve()}")
            self.update_progress(100, "BGM追加が完了しました。")
            messagebox.showinfo("完成", str(result.resolve()))
        except Exception as error:
            self.update_progress(0, "BGM追加に失敗しました。")
            self.status_var.set("❌ BGM追加に失敗しました。")
            self.write_log(f"BGM追加エラー：{error}")
            messagebox.showerror("BGMエラー", str(error))

    def make_thumbnail(self) -> None:
        image = self.image_path_var.get()

        if image == "画像は未選択です":
            messagebox.showwarning("確認", "サムネイル用の画像を選択してください。")
            return

        title = self.text_boxes["title"].get("1.0", tk.END).strip()
        if not title:
            title = "Poko Saves a Little Friend!"

        output = Path("output") / f"poko_thumbnail_{datetime.now():%Y%m%d_%H%M%S}.png"

        try:
            self.status_var.set("⏳ サムネイルを作成中…")
            self.write_log("サムネイル作成を開始しました。")
            self.update_progress(10, "画像を確認中…")
            self.update_progress(55, "サムネイルを作成中…")
            result = create_thumbnail(image, title, output)
            self.status_var.set(f"✅ サムネイル完成：{result.resolve()}")
            self.write_log(f"サムネイルが完成しました：{result.resolve()}")
            self.update_progress(100, "サムネイル作成が完了しました。")
            messagebox.showinfo("完成", str(result.resolve()))
        except Exception as error:
            self.update_progress(0, "サムネイル作成に失敗しました。")
            self.status_var.set("❌ サムネイル作成に失敗しました。")
            self.write_log(f"サムネイル作成エラー：{error}")
            messagebox.showerror("サムネイルエラー", str(error))


    def make_youtube_package(self) -> None:
        title = self.text_boxes["title"].get("1.0", tk.END).strip()
        description = self.text_boxes["description"].get("1.0", tk.END).strip()
        tags = self.text_boxes["tags"].get("1.0", tk.END).strip()

        if not title:
            messagebox.showwarning("確認", "先に「作成開始」でタイトルを生成してください。")
            return

        video = filedialog.askopenfilename(
            title="YouTubeへ投稿する完成動画を選択",
            filetypes=[("MP4動画", "*.mp4"), ("すべて", "*.*")],
        )
        if not video:
            return

        thumbnail = filedialog.askopenfilename(
            title="完成したサムネイルを選択（キャンセル可）",
            filetypes=[
                ("画像", "*.png *.jpg *.jpeg *.webp"),
                ("すべて", "*.*"),
            ],
        )

        try:
            self.status_var.set("⏳ YouTube投稿セットを作成中…")
            self.write_log("YouTube投稿セットの作成を開始しました。")
            self.update_progress(10, "投稿用ファイルを確認中…")
            self.update_progress(55, "YouTube投稿セットを作成中…")

            result = create_youtube_package(
                video_path=video,
                thumbnail_path=thumbnail or None,
                title=title,
                description=description,
                tags=tags,
                theme=self.theme_var.get(),
                output_root="youtube_packages",
            )

            self.status_var.set(f"✅ YouTubeセット完成：{result.resolve()}")
            self.write_log(f"YouTube投稿セットが完成しました：{result.resolve()}")
            self.update_progress(100, "YouTube投稿セットが完成しました。")
            messagebox.showinfo(
                "完成",
                "YouTube投稿セットを作成しました。\n\n"
                f"{result.resolve()}\n\n"
                "動画・サムネイル・タイトル・説明文・タグが入っています。",
            )
            self.open_folder(result.resolve())

        except Exception as error:
            self.update_progress(0, "YouTubeセット作成に失敗しました。")
            self.status_var.set("❌ YouTubeセット作成に失敗しました。")
            self.write_log(f"YouTubeセット作成エラー：{error}")
            messagebox.showerror("YouTubeセットエラー", str(error))

    def write_log(self, message: str) -> None:
        """ログを保存し、画面下のログ欄へ反映する。"""
        self.logger.add(message)

        if not hasattr(self, "log_box"):
            return

        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", tk.END)
        self.log_box.insert(tk.END, self.logger.get_text())
        self.log_box.see(tk.END)
        self.log_box.configure(state="disabled")
        self.update_idletasks()

    def update_progress(self, value: int, message: str = "") -> None:
        """進捗バーと進捗メッセージを更新する。"""
        safe_value = max(0, min(100, int(value)))
        self.progress["value"] = safe_value

        if message:
            self.progress_label.config(text=message)
            self.status_var.set(message)

        self.update_idletasks()

    def reset_progress(self) -> None:
        """進捗表示を待機状態へ戻す。"""
        self.update_progress(0, "待機中")

    def copy_text(self, key: str) -> None:
        text = self.text_boxes[key].get("1.0", tk.END).strip()
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()

    def save_project(self) -> None:
        content = {key: box.get("1.0", tk.END).strip() for key, box in self.text_boxes.items()}
        if not content["prompt"]:
            messagebox.showinfo("保存", "先に素材を生成してください。")
            return
        folder = Path("projects") / f"{datetime.now():%Y%m%d_%H%M%S}_{self.theme_var.get().replace(' ', '_')}"
        folder.mkdir(parents=True)
        names = {
            "prompt": "01_video_prompt.txt",
            "narration": "02_narration.txt",
            "subtitles": "03_subtitles.txt",
            "title": "04_title.txt",
            "description": "05_description.txt",
            "tags": "06_tags.txt",
        }
        for key, name in names.items():
            (folder / name).write_text(content[key], encoding="utf-8")
        self.last_project_folder = folder.resolve()
        self.write_log(f"プロジェクトを保存しました：{self.last_project_folder}")
        messagebox.showinfo("保存完了", str(self.last_project_folder))

    def open_projects_folder(self) -> None:
        folder = Path("projects")
        folder.mkdir(exist_ok=True)
        self.open_folder(folder.resolve())

    def open_output_folder(self) -> None:
        folder = Path("output")
        folder.mkdir(exist_ok=True)
        self.open_folder(folder.resolve())

    def open_folder(self, folder: Path) -> None:
        if os.name == "nt":
            os.startfile(folder)
        else:
            subprocess.run(["xdg-open", str(folder)], check=True)


if __name__ == "__main__":
    app = PokoAutoStudio()
    app.mainloop()
