"""
app.py
------
FileOrganizerApp — the main Tkinter window.
Imports core logic from organizer.py and the report UI from report_window.py.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from organizer import organize_folder
from report_window import ReportWindow


class FileOrganizerApp(tk.Tk):

    # ── Colour palette ────────────────────────────────────────────────
    BG        = "#1E1E2E"
    SURFACE   = "#2A2A3E"
    ACCENT    = "#7C6AF7"
    ACCENT2   = "#56CFE1"
    SUCCESS   = "#50FA7B"
    WARNING   = "#FFB86C"
    ERROR_CLR = "#FF5555"
    TEXT      = "#F8F8F2"
    SUBTEXT   = "#6E6E8E"

    def __init__(self):
        super().__init__()
        self.title("Automated File Organizer")
        self.geometry("700x600")
        self.resizable(False, False)
        self.configure(bg=self.BG)

        self.selected_folder = tk.StringVar(value="No folder selected")
        self.status_text     = tk.StringVar(value="Ready to organise your files ✦")
        self.progress_var    = tk.DoubleVar(value=0)
        self._last_records   = []
        self._last_folder    = ""
        self._toast_frame    = None

        self._build_ui()
        self._center_window()

    # ── UI construction ───────────────────────────────────────────────

    def _build_ui(self):
        # Header stripe
        tk.Frame(self, bg=self.ACCENT, height=6).pack(fill="x")

        # Title
        title_frame = tk.Frame(self, bg=self.BG, pady=18)
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="⚡  Automated File Organizer",
                 font=("Segoe UI", 22, "bold"),
                 bg=self.BG, fg=self.TEXT).pack()
        tk.Label(title_frame, text="Sort your messy folder in one click",
                 font=("Segoe UI", 10),
                 bg=self.BG, fg=self.SUBTEXT).pack()

        # Folder picker
        self._build_folder_picker()

        # Category legend
        self._build_category_legend()

        # Toast slot (reserved space between legend and progress bar)
        self._toast_slot = tk.Frame(self, bg=self.BG)
        self._toast_slot.pack(fill="x", padx=30)

        # Progress bar
        self._build_progress_bar()

        # Status label
        self.status_label = tk.Label(self, textvariable=self.status_text,
                                     font=("Segoe UI", 9),
                                     bg=self.BG, fg=self.SUBTEXT,
                                     wraplength=640)
        self.status_label.pack(pady=(4, 8))

        # Footer (pack before buttons so it stays at the bottom)
        tk.Label(self, text="Python Internship Project  •  Built with Tkinter",
                 font=("Segoe UI", 8),
                 bg=self.BG, fg=self.SUBTEXT).pack(side="bottom", pady=8)

        # Action buttons
        self._build_action_buttons()

    def _build_folder_picker(self):
        card = tk.Frame(self, bg=self.SURFACE, padx=24, pady=16)
        card.pack(fill="x", padx=30, pady=(0, 12))
        tk.Label(card, text="📂  Select a Folder",
                 font=("Segoe UI", 11, "bold"),
                 bg=self.SURFACE, fg=self.ACCENT2).pack(anchor="w")

        row = tk.Frame(card, bg=self.SURFACE)
        row.pack(fill="x", pady=(8, 0))
        tk.Entry(row, textvariable=self.selected_folder,
                 font=("Segoe UI", 9),
                 bg="#1A1A2E", fg=self.SUBTEXT,
                 relief="flat", bd=0, state="readonly",
                 readonlybackground="#1A1A2E"
                 ).pack(side="left", fill="x", expand=True, ipady=8, ipadx=8)
        tk.Button(row, text="  Browse  ",
                  font=("Segoe UI", 9, "bold"),
                  bg=self.ACCENT, fg=self.TEXT,
                  activebackground="#5A4FD0", activeforeground=self.TEXT,
                  relief="flat", cursor="hand2", bd=0,
                  command=self._browse_folder
                  ).pack(side="left", padx=(10, 0), ipady=8, ipadx=6)

    def _build_category_legend(self):
        legend = tk.Frame(self, bg=self.SURFACE, padx=24, pady=12)
        legend.pack(fill="x", padx=30, pady=(0, 12))
        tk.Label(legend, text="📋  Categories",
                 font=("Segoe UI", 11, "bold"),
                 bg=self.SURFACE, fg=self.ACCENT2).pack(anchor="w", pady=(0, 8))

        items = [
            ("🖼️", "Images",    ".jpg  .jpeg  .png  .gif"),
            ("📄", "Documents", ".pdf  .docx  .txt  .xlsx  .pptx"),
            ("🎬", "Videos",    ".mp4  .mkv  .avi  .mov"),
            ("🎵", "Audio",     ".mp3  .wav  .flac  .aac"),
            ("🗜️", "Archives",  ".zip  .rar  .tar  .7z"),
            ("📦", "Others",    "everything else"),
        ]
        grid = tk.Frame(legend, bg=self.SURFACE)
        grid.pack(fill="x")
        for i, (icon, name, exts) in enumerate(items):
            r, c = divmod(i, 2)
            cell = tk.Frame(grid, bg="#1A1A2E", padx=10, pady=6)
            cell.grid(row=r, column=c, padx=4, pady=3, sticky="ew")
            grid.columnconfigure(c, weight=1)
            tk.Label(cell, text=f"{icon} {name}",
                     font=("Segoe UI", 9, "bold"),
                     bg="#1A1A2E", fg=self.TEXT).pack(anchor="w")
            tk.Label(cell, text=exts,
                     font=("Segoe UI", 8),
                     bg="#1A1A2E", fg=self.SUBTEXT).pack(anchor="w")

    def _build_progress_bar(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Custom.Horizontal.TProgressbar",
                        troughcolor=self.SURFACE, background=self.ACCENT,
                        thickness=8, bordercolor=self.SURFACE,
                        lightcolor=self.ACCENT, darkcolor=self.ACCENT)
        prog = tk.Frame(self, bg=self.BG, padx=30)
        prog.pack(fill="x", pady=(0, 4))
        ttk.Progressbar(prog, variable=self.progress_var, maximum=100,
                        style="Custom.Horizontal.TProgressbar",
                        length=640).pack(fill="x")

    def _build_action_buttons(self):
        btn_row = tk.Frame(self, bg=self.BG)
        btn_row.pack(pady=(0, 12))

        self.organise_btn = tk.Button(
            btn_row,
            text="✦   ORGANIZE FILES   ✦",
            font=("Segoe UI", 12, "bold"),
            bg=self.ACCENT, fg=self.TEXT,
            activebackground="#5A4FD0", activeforeground=self.TEXT,
            relief="flat", cursor="hand2", bd=0,
            pady=13, padx=28,
            command=self._run_organizer
        )
        self.organise_btn.pack(side="left", padx=(0, 12))

        self.report_btn = tk.Button(
            btn_row,
            text="📋  View Report",
            font=("Segoe UI", 10, "bold"),
            bg=self.SURFACE, fg=self.ACCENT2,
            activebackground="#1A1A2E", activeforeground=self.ACCENT2,
            relief="flat", cursor="hand2", bd=0,
            pady=13, padx=18,
            state="disabled",
            command=self._open_report
        )
        self.report_btn.pack(side="left")

    # ── Toast banner ──────────────────────────────────────────────────

    def _clear_toast(self):
        if self._toast_frame and self._toast_frame.winfo_exists():
            self._toast_frame.destroy()
        self._toast_frame = None

    def _show_done_toast(self, line1: str, line2: str,
                         color: str = "#3DDC84", dim: str = "#6AAD7A",
                         border: str = "#1A5C34", bg: str = "#0A1A0F",
                         check: str = "\u2714"):
        """Render an inline terminal-style result banner."""
        self._clear_toast()

        toast = tk.Frame(self._toast_slot, bg=bg,
                         highlightbackground=border, highlightthickness=1,
                         padx=14, pady=10)
        toast.pack(fill="x", pady=(6, 0))
        self._toast_frame = toast

        ic = tk.Canvas(toast, width=34, height=34, bg=bg, highlightthickness=0)
        ic.pack(side="left", padx=(0, 12))
        ic.create_oval(2, 2, 32, 32, fill="#0D3320", outline=border, width=1)
        ic.create_text(17, 17, text=check, fill=color,
                       font=("Segoe UI", 12, "bold"))

        tb = tk.Frame(toast, bg=bg)
        tb.pack(side="left", fill="x", expand=True)
        tk.Label(tb, text=line1, font=("Courier New", 9, "bold"),
                 bg=bg, fg=color, anchor="w", justify="left").pack(fill="x")
        tk.Label(tb, text=line2, font=("Courier New", 8),
                 bg=bg, fg=dim, anchor="w", justify="left"
                 ).pack(fill="x", pady=(2, 0))

        tk.Button(toast, text="✕", font=("Segoe UI", 10),
                  bg=bg, fg=color,
                  activebackground="#0D3320", activeforeground=color,
                  relief="flat", cursor="hand2", bd=0,
                  command=self._clear_toast).pack(side="right", padx=(12, 0))

    # ── Handlers ──────────────────────────────────────────────────────

    def _browse_folder(self):
        folder = filedialog.askdirectory(title="Select a folder to organise")
        if folder:
            self.selected_folder.set(folder)
            self.status_text.set(f"Folder selected: {folder}")
            self.status_label.config(fg=self.ACCENT2)
            self.progress_var.set(0)
            self.report_btn.config(state="disabled")
            self._clear_toast()

    def _update_progress(self, current: int, total: int):
        self.progress_var.set((current / total) * 100)
        self.update_idletasks()

    def _update_status(self, message: str):
        self.status_text.set(message)
        self.status_label.config(fg=self.SUBTEXT)
        self.update_idletasks()

    def _run_organizer(self):
        folder = self.selected_folder.get()
        if folder == "No folder selected" or not __import__("os").path.isdir(folder):
            messagebox.showwarning("No Folder Selected",
                                   "Please browse and select a valid folder first.")
            return

        self.organise_btn.config(state="disabled",
                                  text="⏳   Organizing…", bg=self.SUBTEXT)
        self.report_btn.config(state="disabled")
        self.progress_var.set(0)
        self.status_text.set("Starting organizer…")
        self._clear_toast()
        self.update_idletasks()

        try:
            result = organize_folder(
                folder_path=folder,
                progress_callback=self._update_progress,
                status_callback=self._update_status,
            )
        except Exception as exc:
            messagebox.showerror("Unexpected Error", str(exc))
            self._restore_button()
            return

        self._last_records = result["records"]
        self._last_folder  = folder
        self.progress_var.set(100)
        self._restore_button()

        # Already arranged — no loose files found
        if result.get("already_arranged"):
            self.status_text.set("All files are already arranged — nothing to move.")
            self.status_label.config(fg=self.ACCENT2)
            self._show_done_toast(
                "✦ Files are already arranged — nothing to move.",
                f"Log saved → {result['log_path']}",
                color="#56CFE1", dim="#3A8FA0",
                border="#1A4A5C", bg="#0A131A",
                check="✦"
            )
            self.report_btn.config(state="disabled")
            return

        # Normal completion
        total_p = result["moved"] + result["skipped"] + result["errors"]
        summary = (f"Done! {result['moved']} moved, {result['skipped']} skipped, "
                   f"{result['errors']} errors  —  {total_p} files total.")
        log_line = f"Log saved → {result['log_path']}"

        self.status_text.set(summary + "  " + log_line)
        self.status_label.config(fg=self.SUCCESS)
        self._show_done_toast(summary, log_line)

        self.report_btn.config(state="normal")
        self._open_report()

    def _open_report(self, filter_status: str = None):
        if not self._last_records:
            messagebox.showinfo("No Data", "Run the organizer first.")
            return
        ReportWindow(self, self._last_records, self._last_folder,
                     filter_status=filter_status)

    def _restore_button(self):
        self.organise_btn.config(state="normal",
                                  text="✦   ORGANIZE FILES   ✦",
                                  bg=self.ACCENT)

    def _center_window(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
