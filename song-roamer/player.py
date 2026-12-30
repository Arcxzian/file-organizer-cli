import argparse
import json
import time
import tkinter as tk
from pathlib import Path

try:
    import pygame
except ImportError:
    pygame = None


def load_json(path: Path) -> object:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


class FloatingLyricsBox:
    def __init__(
        self,
        audio_path: Path,
        lyrics: list[dict],
        theme: dict,
        duration: float = 30.0,
        roam: bool = False,
    ) -> None:
        self.audio_path = audio_path
        self.lyrics = sorted(lyrics, key=lambda item: float(item["time"]))
        self.theme = theme
        self.duration = duration
        self.roam = roam

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", float(theme.get("alpha", 0.92)))

        width = int(theme.get("width", 440))
        height = int(theme.get("height", 150))
        bg = theme.get("bg_color", "#0b0f17")
        border = theme.get("border_color", "#22d3ee")

        self.root.geometry(f"{width}x{height}+120+120")

        self.frame = tk.Frame(
            self.root,
            bg=bg,
            highlightbackground=border,
            highlightthickness=2,
            padx=16,
            pady=12,
        )
        self.frame.pack(fill="both", expand=True)

        header = tk.Frame(self.frame, bg=bg)
        header.pack(fill="x")

        title_text = f"SONG ROAMER  |  {audio_path.name}"
        self.title_label = tk.Label(
            header,
            text=title_text,
            fg=theme.get("title_color", "#94a3b8"),
            bg=bg,
            font=(theme.get("font_family", "Consolas"), 9, "bold"),
            anchor="w",
        )
        self.title_label.pack(side="left")

        close_btn = tk.Button(
            header,
            text="x",
            command=self.close,
            fg=bg,
            bg=border,
            relief="flat",
            padx=6,
            font=(theme.get("font_family", "Consolas"), 8, "bold"),
        )
        close_btn.pack(side="right")