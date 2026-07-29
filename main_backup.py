import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from pathlib import Path
import subprocess
import shutil
import webbrowser
import os


APP_TITLE = "POKO AUTO STUDIO v1.3"
DEEVID_URL = "https://deevid.ai/"
YOUTUBE_STUDIO_URL = "https://studio.youtube.com/"


STORIES = {
    "Lost Bunny": {
        "animal": "baby bunny",
        "emoji": "🐰",
        "problem": "crying alone because it cannot find its mother",
        "ending": "Poko reunites the bunny with its mother",
    },
    "Lost Kitten": {
        "animal": "tiny kitten",
        "emoji": "🐱",
        "problem": "stuck in a tree and calling for help",
        "ending": "Poko safely helps the kitten return to its family",
    },
    "Lost Duck": {
        "animal": "little yellow duck",
        "emoji": "🦆",
        "problem": "lost beside a sparkling river",
        "ending": "Poko helps the duck find its mother",
    },
    "Lost Puppy": {
        "animal": "tiny puppy",
        "emoji": "🐶",
        "problem": "shivering alone in the rain",
        "ending": "Poko walks the puppy safely home",
    },
    "Baby Bird": {
        "animal": "little baby bird",
        "emoji": "🐦",
        "problem": "sitting beneath a tree after falling from its nest",
        "ending": "Poko gently returns the bird to its nest",
    },
    "Baby Hedgehog": {
        "animal": "tiny baby hedgehog",
        "emoji": "🦔",
        "problem": "cold and frightened during the rain",
        "ending": "Poko finds a warm shelter for the hedgehog",
    },
    "Magic Rainbow": {
        "animal": "friendly baby bunny",
        "emoji": "🌈",
        "problem": "watching a magical rainbow appear after the rain",
        "ending": "Poko and the bunny discover sparkling lights",
    },
    "Little Star": {
        "animal": "glowing little star",
        "emoji": "⭐",
        "problem": "lying alone on the forest floor after falling from the sky",
        "ending": "Poko helps the star fly back into the night sky",
    },
    "Flying Balloon": {
        "animal": "small forest friend",
        "emoji": "🎈",
        "problem": "crying because its colorful balloon flew away",
        "ending": "Poko catches the balloon and returns it",
    },
    "Group Hug": {
        "animal": "group of Poko's animal friends",
        "emoji": "❤️",
        "problem": "waiting to surprise Poko in the magical forest",
        "ending": "all the friends give Poko a joyful group hug",
    },
}


def ffmpeg_exists() -> bool:
    return shutil.which("ffmpeg") is not None


def run_ffmpeg(command: list[str]) -> None:
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        error_text = result.stderr.strip() or "FFmpegで不明なエラーが発生しました。"
        raise RuntimeError(error_text)


def merge_video(video_path: str, audio_path: str, output_path: Path) -> Path:
    if not ffmpeg_exists():
        raise RuntimeError("FFmpegが見つかりません。PATH設定を確認してください。")

    video = Path(video_path)
    audio = Path(audio_path)

    if not video.exists():
        raise FileNotFoundError(f"動画が見つかりません。\n{video}")
    if not audio.exists():
        raise FileNotFoundError(f"音声が見つかりません。\n{audio}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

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
        str(output_path),
    ]
    run_ffmpeg(command)
    return output_path


def escape_subtitle_path(path: Path) -> str:
    # FFmpeg subtitles filter用。WindowsのC:とバックスラッシュをエスケープ。
    text = str(path.resolve()).replace("\\", "/")
    text = text.replace(":", r"\:")
    text = text.replace("'", r"\'")
    return text


def burn_subtitles(video_path: str, subtitle_path: str, output_path: Path) -> Path:
    if not ffmpeg_exists():
        raise RuntimeError("FFmpegが見つかりません。PATH設定を確認してください。")

    video = Path(video_path)
    subtitle = Path(subtitle_path)

    if not video.exists():
        raise FileNotFoundError(f"動画が見つかりません。\n{video}")
    if not subtitle.exists():
        raise FileNotFoundError(f"字幕ファイルが見つかりません。\n{subtitle}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    subtitle_filter = (
        f"subtitles='{escape_subtitle_path(subtitle)}':"
        "force_style='FontName=Arial,FontSize=18,"
        "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
        "BorderStyle=1,Outline=3,Shadow=1,Alignment=8,MarginV=90'"
    )

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video),
        "-vf", subtitle_filter,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(output_path),
    ]
    run_ffmpeg(command)
    return output_path


def create_content(theme: str, duration: int) -> dict[str, str]:
    story = STORIES[theme]
    animal = story["animal"]
    emoji = story["emoji"]
    problem = story["problem"]
    ending = story["ending"]

    prompt = f"""Use the uploaded Poko character sheet as the visual reference.
Keep Poko's face, body proportions, black-and-white fur pattern,
large brown eyes, small round ears and friendly expression consistent.

A cute original 3D animated scene in a bright magical forest.
A {animal} is {problem}.
Poko notices the friend, walks over and gently helps.
{ending}. Everyone smiles at the end.

Child-friendly animation, colorful flowers, soft sunlight,
expressive characters, smooth movement, warm happy ending,
vertical 9:16, {duration} seconds, no text, no logos, no watermark."""

    if duration == 6:
        narration = """Oh no!

Poko is here!

You're safe now!"""

        subtitles = """0.0–1.4 sec
😱 OH NO!

1.4–3.6 sec
🐼 Poko is here!

3.6–6.0 sec
❤️ You're safe now!"""
    else:
        narration = """Oh no! Our little friend needs help!

Don't worry. Poko is here!

Yay! Everyone is safe now!"""

        subtitles = """0.0–2.0 sec
😱 OH NO!

2.0–5.0 sec
🐼 Poko is here!

5.0–8.0 sec
❤️ Everyone is safe!"""

    title = f"{emoji} Poko Saves a Little Friend! 🐼❤️ #Shorts"

    description = f"""Poko helps a {animal} in a magical forest! 🐼{emoji}

A tiny story about kindness, friendship and helping others.
Subscribe for more Poko adventures!

#Shorts #Poko #BabyPanda #CuteAnimals #KidsStories #Animation"""

    tags = (
        "Poko, Baby Panda, Cute Animals, Kids Stories, "
        "3D Animation, Panda Cartoon, Animal Story, "
        f"{theme}, YouTube Shorts"
    )

    return {
        "prompt": prompt,
        "narration": narration,
        "subtitles": subtitles,
        "title": title,
        "description": description,
        "tags": tags,
    }


class PokoAutoStudio(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        self.title(APP_TITLE)
        self.geometry("1120x860")
        self.minsize(920, 720)

        self.theme_var = tk.StringVar(value="Lost Bunny")
        self.duration_var = tk.IntVar(value=6)
        self.video_path_var = tk.StringVar(value="動画は未選択です")
        self.audio_path_var = tk.StringVar(value="音声は未選択です")
        self.subtitle_path_var = tk.StringVar(value="字幕は未選択です")
        self.status_var = tk.StringVar(
            value="テーマを選んで「作成開始」を押してください。"
        )

        self.text_boxes: dict[str, tk.Text] = {}
        self.last_project_folder: Path | None = None
        self.last_output_file: Path | None = None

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
        style.configure("Generate.TButton", font=("Yu Gothic UI", 13, "bold"))
        style.configure("Action.TButton", font=("Yu Gothic UI", 11, "bold"))

    def create_widgets(self) -> None:
        main = ttk.Frame(self, padding=18)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text="🐼 POKO AUTO STUDIO",
            style="Title.TLabel",
        ).pack(anchor="w")

        ttk.Label(
            main,
            text="Pokoショート動画の素材生成・音声結合・字幕追加",
        ).pack(anchor="w", pady=(0, 12))

        self.create_settings_area(main)
        self.create_file_area(main)
        self.create_service_buttons(main)
        self.create_output_tabs(main)

        ttk.Label(
            main,
            textvariable=self.status_var,
        ).pack(anchor="w", pady=(8, 0))

    def create_settings_area(self, parent: ttk.Frame) -> None:
        settings = ttk.LabelFrame(parent, text="動画設定", padding=12)
        settings.pack(fill="x")

        ttk.Label(
            settings,
            text="テーマ",
            style="Heading.TLabel",
        ).grid(row=0, column=0, sticky="w", padx=(0, 10))

        ttk.Combobox(
            settings,
            textvariable=self.theme_var,
            values=list(STORIES.keys()),
            state="readonly",
            width=24,
        ).grid(row=0, column=1, sticky="w")

        ttk.Label(
            settings,
            text="動画時間",
            style="Heading.TLabel",
        ).grid(row=0, column=2, sticky="w", padx=(30, 10))

        ttk.Radiobutton(
            settings,
            text="6秒",
            variable=self.duration_var,
            value=6,
        ).grid(row=0, column=3)

        ttk.Radiobutton(
            settings,
            text="8秒",
            variable=self.duration_var,
            value=8,
        ).grid(row=0, column=4)

        ttk.Button(
            settings,
            text="🚀 作成開始",
            style="Generate.TButton",
            command=self.generate,
        ).grid(row=0, column=5, padx=(30, 5))

        ttk.Button(
            settings,
            text="💾 保存",
            command=self.save_project,
        ).grid(row=0, column=6, padx=5)

    def create_file_area(self, parent: ttk.Frame) -> None:
        files = ttk.LabelFrame(parent, text="動画・音声・字幕ファイル", padding=12)
        files.pack(fill="x", pady=(10, 0))

        ttk.Button(
            files,
            text="🎬 MP4動画を選択",
            command=self.select_video,
        ).grid(row=0, column=0, sticky="w")

        ttk.Label(
            files,
            textvariable=self.video_path_var,
        ).grid(row=0, column=1, sticky="w", padx=12)

        ttk.Button(
            files,
            text="🎙 MP3音声を選択",
            command=self.select_audio,
        ).grid(row=1, column=0, sticky="w", pady=(8, 0))

        ttk.Label(
            files,
            textvariable=self.audio_path_var,
        ).grid(row=1, column=1, sticky="w", padx=12, pady=(8, 0))

        ttk.Button(
            files,
            text="📝 SRT字幕を選択",
            command=self.select_subtitle,
        ).grid(row=2, column=0, sticky="w", pady=(8, 0))

        ttk.Label(
            files,
            textvariable=self.subtitle_path_var,
        ).grid(row=2, column=1, sticky="w", padx=12, pady=(8, 0))

        actions = ttk.Frame(files)
        actions.grid(row=3, column=0, columnspan=2, sticky="w", pady=(12, 0))

        ttk.Button(
            actions,
            text="🎬 動画を結合",
            style="Action.TButton",
            command=self.merge_selected_video,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            actions,
            text="📝 字幕を追加",
            style="Action.TButton",
            command=self.add_subtitles,
        ).pack(side="left", padx=8)

        ttk.Button(
            actions,
            text="📁 outputを開く",
            command=self.open_output_folder,
        ).pack(side="left", padx=8)

        files.columnconfigure(1, weight=1)

    def create_service_buttons(self, parent: ttk.Frame) -> None:
        services = ttk.LabelFrame(parent, text="サービス・フォルダ", padding=10)
        services.pack(fill="x", pady=(10, 0))

        ttk.Button(
            services,
            text="🌐 DeeVid AIを開く",
            command=lambda: self.open_website(DEEVID_URL),
        ).pack(side="left", padx=5)

        ttk.Button(
            services,
            text="📺 YouTube Studioを開く",
            command=lambda: self.open_website(YOUTUBE_STUDIO_URL),
        ).pack(side="left", padx=5)

        ttk.Button(
            services,
            text="📁 projectsを開く",
            command=self.open_projects_folder,
        ).pack(side="left", padx=5)

        ttk.Button(
            services,
            text="📂 最後の保存場所",
            command=self.open_last_project,
        ).pack(side="left", padx=5)

    def create_output_tabs(self, parent: ttk.Frame) -> None:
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
            frame = ttk.Frame(notebook, padding=10)
            notebook.add(frame, text=label)

            text_box = tk.Text(
                frame,
                wrap="word",
                font=("Yu Gothic UI", 11),
                undo=True,
                padx=10,
                pady=10,
            )
            text_box.pack(fill="both", expand=True)

            ttk.Button(
                frame,
                text="📋 コピー",
                command=lambda current_key=key: self.copy_text(current_key),
            ).pack(anchor="e", pady=(8, 0))

            self.text_boxes[key] = text_box

    def generate(self) -> None:
        try:
            content = create_content(self.theme_var.get(), self.duration_var.get())

            for key, value in content.items():
                box = self.text_boxes[key]
                box.delete("1.0", tk.END)
                box.insert("1.0", value)

            self.status_var.set(
                f"✅ {self.theme_var.get()}・{self.duration_var.get()}秒の素材を作成しました。"
            )
        except Exception as error:
            messagebox.showerror("生成エラー", str(error))

    def select_video(self) -> None:
        path = filedialog.askopenfilename(
            title="AI動画を選択",
            filetypes=[("MP4動画", "*.mp4"), ("すべてのファイル", "*.*")],
        )
        if path:
            self.video_path_var.set(path)
            self.status_var.set("🎬 MP4動画を選択しました。")

    def select_audio(self) -> None:
        path = filedialog.askopenfilename(
            title="ナレーション音声を選択",
            filetypes=[
                ("音声ファイル", "*.mp3 *.wav *.m4a"),
                ("すべてのファイル", "*.*"),
            ],
        )
        if path:
            self.audio_path_var.set(path)
            self.status_var.set("🎙 音声を選択しました。")

    def select_subtitle(self) -> None:
        path = filedialog.askopenfilename(
            title="SRT字幕を選択",
            filetypes=[("SRT字幕", "*.srt"), ("すべてのファイル", "*.*")],
        )
        if path:
            self.subtitle_path_var.set(path)
            self.status_var.set("📝 SRT字幕を選択しました。")

    def merge_selected_video(self) -> None:
        video = self.video_path_var.get()
        audio = self.audio_path_var.get()

        if video == "動画は未選択です":
            messagebox.showwarning("確認", "MP4動画を選択してください。")
            return
        if audio == "音声は未選択です":
            messagebox.showwarning("確認", "MP3音声を選択してください。")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = Path("output") / f"poko_finished_{timestamp}.mp4"

        try:
            self.status_var.set("⏳ 動画と音声を結合しています…")
            self.update_idletasks()

            result = merge_video(video, audio, output)
            self.last_output_file = result.resolve()

            self.status_var.set(f"✅ 動画完成：{self.last_output_file}")
            messagebox.showinfo(
                "完成",
                f"動画を書き出しました。\n\n{self.last_output_file}",
            )
        except Exception as error:
            self.status_var.set("❌ 動画結合に失敗しました。")
            messagebox.showerror("FFmpegエラー", str(error))

    def add_subtitles(self) -> None:
        video = self.video_path_var.get()
        subtitle = self.subtitle_path_var.get()

        if video == "動画は未選択です":
            messagebox.showwarning("確認", "字幕を付けるMP4動画を選択してください。")
            return
        if subtitle == "字幕は未選択です":
            messagebox.showwarning("確認", "SRT字幕を選択してください。")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = Path("output") / f"poko_subtitled_{timestamp}.mp4"

        try:
            self.status_var.set("⏳ 字幕を動画へ追加しています…")
            self.update_idletasks()

            result = burn_subtitles(video, subtitle, output)
            self.last_output_file = result.resolve()

            self.status_var.set(f"✅ 字幕付き動画完成：{self.last_output_file}")
            messagebox.showinfo(
                "完成",
                f"字幕付き動画を保存しました。\n\n{self.last_output_file}",
            )
        except Exception as error:
            self.status_var.set("❌ 字幕追加に失敗しました。")
            messagebox.showerror("字幕エラー", str(error))

    def copy_text(self, key: str) -> None:
        text = self.text_boxes[key].get("1.0", tk.END).strip()
        if not text:
            messagebox.showinfo("コピー", "先に素材を生成してください。")
            return

        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        self.status_var.set("📋 クリップボードへコピーしました。")

    def save_project(self) -> None:
        content = {
            key: box.get("1.0", tk.END).strip()
            for key, box in self.text_boxes.items()
        }

        if not content["prompt"]:
            messagebox.showinfo("保存", "先に素材を生成してください。")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        theme_name = self.theme_var.get().replace(" ", "_")
        folder = Path("projects") / f"{timestamp}_{theme_name}"

        try:
            folder.mkdir(parents=True, exist_ok=False)

            file_names = {
                "prompt": "01_video_prompt.txt",
                "narration": "02_narration.txt",
                "subtitles": "03_subtitles.txt",
                "title": "04_youtube_title.txt",
                "description": "05_description.txt",
                "tags": "06_tags.txt",
            }

            for key, file_name in file_names.items():
                (folder / file_name).write_text(content[key], encoding="utf-8")

            selected_files = (
                f"動画:\n{self.video_path_var.get()}\n\n"
                f"音声:\n{self.audio_path_var.get()}\n\n"
                f"字幕:\n{self.subtitle_path_var.get()}\n"
            )
            (folder / "07_selected_files.txt").write_text(
                selected_files,
                encoding="utf-8",
            )

            self.last_project_folder = folder.resolve()
            self.status_var.set(f"✅ 保存完了：{self.last_project_folder}")

            messagebox.showinfo(
                "保存完了",
                f"プロジェクトを保存しました。\n\n{self.last_project_folder}",
            )
        except Exception as error:
            messagebox.showerror("保存エラー", str(error))

    def open_website(self, url: str) -> None:
        try:
            if not webbrowser.open(url):
                raise RuntimeError("ブラウザを開けませんでした。")
            self.status_var.set(f"🌐 ブラウザで開きました：{url}")
        except Exception as error:
            messagebox.showerror("ブラウザエラー", str(error))

    def open_projects_folder(self) -> None:
        folder = Path("projects")
        folder.mkdir(parents=True, exist_ok=True)
        self.open_folder(folder.resolve())

    def open_output_folder(self) -> None:
        folder = Path("output")
        folder.mkdir(parents=True, exist_ok=True)
        self.open_folder(folder.resolve())

    def open_last_project(self) -> None:
        if self.last_project_folder is None:
            messagebox.showinfo("フォルダ", "まだプロジェクトを保存していません。")
            return
        self.open_folder(self.last_project_folder)

    def open_folder(self, folder: Path) -> None:
        try:
            if os.name == "nt":
                os.startfile(folder)
            elif os.name == "posix":
                subprocess.run(["xdg-open", str(folder)], check=True)
            else:
                raise RuntimeError("このOSではフォルダを開けません。")

            self.status_var.set(f"📁 フォルダを開きました：{folder}")
        except Exception as error:
            messagebox.showerror("フォルダエラー", str(error))


if __name__ == "__main__":
    app = PokoAutoStudio()
    app.mainloop()
