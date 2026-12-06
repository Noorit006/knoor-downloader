"""K.Noor Downloader - free video downloader for Windows.
YouTube / Facebook / Instagram public videos via yt-dlp + ffmpeg + deno (in ./bin).
Run from source: double-click Start Downloader.cmd. Build: see build.ps1.
"""
import os
import re
import subprocess
import sys
import threading
import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_NAME = "K.Noor Downloader"
VERSION = "1.0.0"
# When frozen by PyInstaller, bin/ sits next to the .exe, not next to the bundled script.
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(APP_DIR, "bin")
ICON = os.path.join(APP_DIR, "assets", "icon.ico")
YTDLP = os.path.join(BIN, "yt-dlp.exe")
DENO = os.path.join(BIN, "deno.exe")  # JS runtime YouTube needs for all formats
DEFAULT_OUT = os.path.join(os.path.expanduser("~"), "Downloads", APP_NAME)
NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0

QUALITIES = {
    "Best quality (MP4)": ["-f", "bv*+ba/b", "-S", "ext:mp4:m4a", "--merge-output-format", "mp4"],
    "1080p (MP4)": ["-f", "bv*+ba/b", "-S", "res:1080,ext:mp4:m4a", "--merge-output-format", "mp4"],
    "720p (MP4)": ["-f", "bv*+ba/b", "-S", "res:720,ext:mp4:m4a", "--merge-output-format", "mp4"],
    "480p (MP4)": ["-f", "bv*+ba/b", "-S", "res:480,ext:mp4:m4a", "--merge-output-format", "mp4"],
    "Audio only (MP3)": ["-x", "--audio-format", "mp3", "--audio-quality", "0"],
}
COOKIE_SOURCES = ["None", "edge", "chrome", "firefox", "brave"]
PROG_RE = re.compile(r"^PROG\s+([\d.]+)%\s*\|\s*(.*?)\s*\|\s*(.*)$")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} {VERSION}")
        if os.path.exists(ICON):
            try:
                self.iconbitmap(ICON)
            except tk.TclError:
                pass
        self.geometry("680x540")
        self.minsize(560, 440)
        self.proc = None
        self.q = queue.Queue()

        style = ttk.Style(self)
        try:
            style.theme_use("vista")
        except tk.TclError:
            pass
        style.configure("Big.TButton", font=("Segoe UI", 11, "bold"), padding=8)

        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)

        ttk.Label(root, text=APP_NAME, font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(root, text="YouTube · Facebook · Instagram — public videos",
                  foreground="#666").pack(anchor="w", pady=(0, 12))

        # URL row
        ttk.Label(root, text="Video link:").pack(anchor="w")
        row = ttk.Frame(root)
        row.pack(fill="x", pady=(2, 10))
        self.url = tk.StringVar()
        self.url_entry = ttk.Entry(row, textvariable=self.url, font=("Segoe UI", 10))
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=4)
        ttk.Button(row, text="Paste", command=self.paste).pack(side="left", padx=(6, 0))
        ttk.Button(row, text="Clear", command=lambda: self.url.set("")).pack(side="left", padx=(6, 0))

        # Options
        opts = ttk.Frame(root)
        opts.pack(fill="x", pady=(0, 10))
        ttk.Label(opts, text="Quality:").grid(row=0, column=0, sticky="w")
        self.quality = tk.StringVar(value=list(QUALITIES)[0])
        ttk.Combobox(opts, textvariable=self.quality, values=list(QUALITIES),
                     state="readonly", width=22).grid(row=0, column=1, sticky="w", padx=(6, 18))
        ttk.Label(opts, text="Login cookies from:").grid(row=0, column=2, sticky="w")
        self.cookies = tk.StringVar(value="None")
        ttk.Combobox(opts, textvariable=self.cookies, values=COOKIE_SOURCES,
                     state="readonly", width=10).grid(row=0, column=3, sticky="w", padx=6)
        self.playlist = tk.BooleanVar(value=False)
        ttk.Checkbutton(opts, text="Download full playlist", variable=self.playlist)\
            .grid(row=1, column=0, columnspan=4, sticky="w", pady=(8, 0))

        # Folder row
        ttk.Label(root, text="Save to:").pack(anchor="w")
        frow = ttk.Frame(root)
        frow.pack(fill="x", pady=(2, 12))
        self.outdir = tk.StringVar(value=DEFAULT_OUT)
        ttk.Entry(frow, textvariable=self.outdir).pack(side="left", fill="x", expand=True, ipady=2)
        ttk.Button(frow, text="Browse…", command=self.browse).pack(side="left", padx=(6, 0))
        ttk.Button(frow, text="Open folder", command=self.open_folder).pack(side="left", padx=(6, 0))

        # Buttons
        brow = ttk.Frame(root)
        brow.pack(fill="x")
        self.dl_btn = ttk.Button(brow, text="⬇  Download", style="Big.TButton", command=self.start)
        self.dl_btn.pack(side="left")
        self.stop_btn = ttk.Button(brow, text="Stop", command=self.stop, state="disabled")
        self.stop_btn.pack(side="left", padx=8)
        ttk.Button(brow, text="Update engine", command=self.update_engine).pack(side="right")

        # Progress
        self.pbar = ttk.Progressbar(root, maximum=100)
        self.pbar.pack(fill="x", pady=(12, 4))
        self.status = tk.StringVar(value="Ready")
        ttk.Label(root, textvariable=self.status).pack(anchor="w")

        # Log
        self.log = tk.Text(root, height=8, font=("Consolas", 9), wrap="word",
                           bg="#f7f7f7", relief="flat")
        self.log.pack(fill="both", expand=True, pady=(8, 0))
        ttk.Label(root, foreground="#888", font=("Segoe UI", 8),
                  text="Only download videos you own or have permission to download. "
                       "Respect each site's terms and copyright.").pack(anchor="w", pady=(6, 0))

        self.url_entry.bind("<Return>", lambda e: self.start())
        self.after(100, self.poll)

        if not os.path.exists(YTDLP):
            messagebox.showerror("Missing", f"yt-dlp.exe not found in:\n{BIN}")

    # ---------- helpers ----------
    def paste(self):
        try:
            self.url.set(self.clipboard_get().strip())
        except tk.TclError:
            pass

    def browse(self):
        d = filedialog.askdirectory(initialdir=self.outdir.get())
        if d:
            self.outdir.set(d)

    def open_folder(self):
        os.makedirs(self.outdir.get(), exist_ok=True)
        os.startfile(self.outdir.get())

    def write(self, text):
        self.log.insert("end", text + "\n")
        self.log.see("end")

    def set_busy(self, busy):
        self.dl_btn.config(state="disabled" if busy else "normal")
        self.stop_btn.config(state="normal" if busy else "disabled")

    # ---------- run yt-dlp ----------
    def run(self, args, label):
        self.set_busy(True)
        self.pbar["value"] = 0
        self.status.set(label)
        self.write("─" * 60)

        def worker():
            try:
                self.proc = subprocess.Popen(
                    [YTDLP] + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    creationflags=NO_WINDOW, encoding="utf-8", errors="replace", bufsize=1)
                for line in self.proc.stdout:
                    self.q.put(("line", line.rstrip()))
                code = self.proc.wait()
                self.q.put(("done", code))
            except Exception as e:  # noqa: BLE001
                self.q.put(("line", f"ERROR: {e}"))
                self.q.put(("done", 1))

        threading.Thread(target=worker, daemon=True).start()

    def start(self):
        url = self.url.get().strip()
        if not url.startswith("http"):
            messagebox.showwarning("Link", "Please paste a valid video link (https://…)")
            return
        out = self.outdir.get()
        os.makedirs(out, exist_ok=True)
        args = [
            "--newline", "--encoding", "utf-8",
            "--ffmpeg-location", BIN,
            "--js-runtimes", f"deno:{DENO}",
            "-P", out,
            "-o", "%(title).120B [%(id)s].%(ext)s",
            "--progress-template",
            "download:PROG %(progress._percent_str)s | %(progress._speed_str)s | %(progress._eta_str)s",
        ]
        args += QUALITIES[self.quality.get()]
        args += ["--yes-playlist"] if self.playlist.get() else ["--no-playlist"]
        if self.cookies.get() != "None":
            args += ["--cookies-from-browser", self.cookies.get()]
        args.append(url)
        self.write(f"Link: {url}")
        self.run(args, "Downloading…")

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            self.write("Stopped by user.")

    def update_engine(self):
        self.write("Updating yt-dlp…")
        self.run(["-U"], "Updating engine…")

    def poll(self):
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == "line":
                    m = PROG_RE.match(val.strip())
                    if m:
                        pct = float(m.group(1))
                        self.pbar["value"] = pct
                        self.status.set(f"{pct:.1f}%   speed {m.group(2)}   ETA {m.group(3)}")
                    elif val:
                        self.write(val)
                else:
                    self.set_busy(False)
                    if val == 0:
                        self.pbar["value"] = 100
                        self.status.set("✔ Done! File saved.")
                    else:
                        self.status.set("✖ Failed — see log above. (Try 'Update engine' or login cookies.)")
        except queue.Empty:
            pass
        self.after(100, self.poll)


if __name__ == "__main__":
    App().mainloop()
