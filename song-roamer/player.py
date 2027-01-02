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

        width = int(theme.get("width", 330))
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

        self.lyric_label = tk.Label(
            self.frame,
            text="",
            fg=theme.get("lyric_color", "#f8fafc"),
            bg=bg,
            font=(theme.get("font_family", "Consolas"), int(theme.get("font_size", 15)), "bold"),
            wraplength=width - 40,
            justify="center",
        )
        self.lyric_label.pack(expand=True, fill="both")

        # Drag-to-move support
        self._drag_x = 0
        self._drag_y = 0
        for widget in (self.frame, self.title_label, self.lyric_label):
            widget.bind("<ButtonPress-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._on_drag)

        self.root.bind("<Escape>", lambda _e: self.close())

        self.dx = int(theme.get("roam_dx", 2))
        self.dy = int(theme.get("roam_dy", 1))
        self.roam_interval = int(theme.get("roam_interval_ms", 30))

        self.start_time = time.monotonic()
        self.type_speed_ms = int(theme.get("speed_type_ms", 45))
        self._active_lyrics = " "
        self._typed_chars = 0
        self._last_type_chars = self.start_time

        self._start_audio()
        self._tick()

    def _start_audio(self) -> None:
        if pygame is None or not self.audio_path.exists():
            return
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(str(self.audio_path))
            pygame.mixer.music.play()
        except Exception as exc:
            self.title_label.config(text=f"Audio fallback: {exc}")

    def _start_drag(self, event: tk.Event) -> None:
        self._drag_x = event.x_root - self.root.winfo_x()
        self._drag_y = event.y_root - self.root.winfo_y()

    def _on_drag(self, event: tk.Event) -> None:
        x = event.x_root - self._drag_x
        y = event.y_root - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    def _current_lyric(self, elapsed: float) -> str:
        current = ""
        for entry in self.lyrics:
            if elapsed >= float(entry["time"]):
                current = str(entry["text"])
            else:
                break
        return current

    def _update_typewriter(self, elapsed: float, now: float) -> None:
        target_line = self._current_lyric(elapsed)

        if target_line != self._active_lyric:
            self._active_lyric = target_line
            self._typed_chars = 0
            self._last_type_time = now
            self.lyric_label.config(text="")

        if self._typed_chars < len(self._active_lyric):
            elapsed_ms = (now - self._last_type_time) * 1000
            if elapsed_ms >= self.type_speed_ms:
                steps = max(1, int(elapsed_ms // self.type_speed_ms))
                self._typed_chars = min(len(self._active_lyric), self._typed_chars + steps)
                self._last_type_time = now
                self.lyric_label.config(text=self._active_lyric[: self._typed_chars])

    def _roam_step(self) -> None:
        if not self.roam:
            return
        x = self.root.winfo_x() + self.dx
        y = self.root.winfo_y() + self.dy
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()

        if x <= 0 or x + w >= sw:
            self.dx *= -1
            x = max(0, min(x, sw - w))
        if y <= 0 or y + h >= sh:
            self.dy *= -1
            y = max(0, min(y, sh - h))

        self.root.geometry(f"+{x}+{y}")

    def _tick(self) -> None:
        now = time.monotonic()
        elapsed = now - self.start_time
        if elapsed >= self.duration:
            self.close()
            return

        self._update_typewriter(elapsed, now)
        self._roam_step()
        self.root.after(self.roam_interval, self._tick)

    def close(self) -> None:
        if pygame is not None:
            try:
                if pygame.mixer.get_init():
                    pygame.mixer.music.stop()
                    pygame.mixer.quit()
            except Exception:
                pass
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Floating tkinter lyrics box for a 30s clip.")
    parser.add_argument("--audio", type=Path, default=Path("Oceans & Engines"), help="Path to audio clip")
    parser.add_argument("--lyrics", type=Path, default=Path("song-roamer/lyrics.json"), help="Lyrics JSON path")
    parser.add_argument("--theme", type=Path, default=Path("song-roamer/theme.json"), help="Theme JSON path")
    parser.add_argument("--duration", type=float, default=30.0, help="Playback duration in seconds")
    parser.add_argument("--roam", action="store_true", help="Enable DVD-style roaming across screen")
    args = parser.parse_args()

    lyrics = load_json(args.lyrics)
    theme = load_json(args.theme)
    app = FloatingLyricsBox(
        audio_path=args.audio,
        lyrics=lyrics,
        theme=theme,
        duration=args.duration,
        roam=args.roam,
    )
    app.run()


if __name__ == "__main__":
    main()