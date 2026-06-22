"""
report_window.py
----------------
ReportWindow — a tk.Toplevel that displays a filterable, sortable table
of all files processed in the last organiser run.
"""

import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk

from organizer import FILE_CATEGORIES, CATEGORY_ICONS


class ReportWindow(tk.Toplevel):

    # ── Colour palette ────────────────────────────────────────────────
    BG      = "#1E1E2E"
    SURFACE = "#2A2A3E"
    ACCENT  = "#7C6AF7"
    ACCENT2 = "#56CFE1"
    SUCCESS = "#50FA7B"
    WARNING = "#FFB86C"
    ERROR_C = "#FF5555"
    TEXT    = "#F8F8F2"
    SUBTEXT = "#6E6E8E"
    ROW_A   = "#23233A"
    ROW_B   = "#1E1E2E"

    def __init__(self, parent, records: list, folder_path: str,
                 filter_status: str = None):
        super().__init__(parent)
        self.title("📋  Organisation Report")
        self.geometry("900x560")
        self.resizable(True, True)
        self.configure(bg=self.BG)
        self.minsize(700, 400)

        self.all_records = records
        self.folder_path = folder_path
        self._record_map = {}

        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar(value="All")

        self._build_ui()
        self._populate_table(records)
        self._center_on_parent(parent)

        if filter_status:
            self.status_filter_var.set(filter_status)
            self._apply_filters()

        self.lift()
        self.focus_force()

    # ── UI construction ───────────────────────────────────────────────

    def _build_ui(self):
        tk.Frame(self, bg=self.ACCENT, height=5).pack(fill="x")

        # Title bar
        title_bar = tk.Frame(self, bg=self.BG, pady=14)
        title_bar.pack(fill="x", padx=20)
        tk.Label(title_bar, text="📋  Organisation Report",
                 font=("Segoe UI", 16, "bold"),
                 bg=self.BG, fg=self.TEXT).pack(side="left")
        tk.Label(title_bar, text=f"📁  {self.folder_path}",
                 font=("Segoe UI", 8),
                 bg=self.BG, fg=self.SUBTEXT,
                 wraplength=500, justify="left"
                 ).pack(side="left", padx=(14, 0), pady=(4, 0))

        # Toolbar
        toolbar = tk.Frame(self, bg=self.SURFACE, padx=16, pady=10)
        toolbar.pack(fill="x")
        self._build_toolbar(toolbar)

        # Table
        table_frame = tk.Frame(self, bg=self.BG)
        table_frame.pack(fill="both", expand=True, padx=16, pady=(10, 0))
        self._build_table(table_frame)

        # Summary bar
        self._build_summary_bar()

    def _build_toolbar(self, toolbar):
        tk.Label(toolbar, text="🔍 Search:",
                 font=("Segoe UI", 9), bg=self.SURFACE, fg=self.TEXT
                 ).pack(side="left")
        tk.Entry(toolbar, textvariable=self.search_var,
                 font=("Segoe UI", 9),
                 bg="#1A1A2E", fg=self.TEXT,
                 insertbackground=self.TEXT,
                 relief="flat", bd=0, width=20
                 ).pack(side="left", ipady=5, ipadx=8, padx=(6, 16))
        self.search_var.trace_add("write", lambda *_: self._apply_filters())

        # Shared combobox style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Filter.TCombobox",
                        fieldbackground="#2A2A3E",
                        background="#7C6AF7",
                        foreground="#F8F8F2",
                        selectbackground="#2A2A3E",
                        selectforeground="#F8F8F2",
                        insertcolor="#F8F8F2",
                        arrowcolor="#F8F8F2",
                        bordercolor="#7C6AF7",
                        lightcolor="#2A2A3E",
                        darkcolor="#2A2A3E",
                        font=("Segoe UI", 9))
        style.map("Filter.TCombobox",
                  fieldbackground=[("readonly", "#2A2A3E"),
                                   ("disabled", "#1A1A2E")],
                  foreground=[("readonly", "#F8F8F2"),
                              ("focus",    "#F8F8F2"),
                              ("!focus",   "#F8F8F2")],
                  selectbackground=[("readonly", "#2A2A3E")],
                  selectforeground=[("readonly", "#F8F8F2")],
                  background=[("active",  "#5A4FD0"),
                              ("!active", "#7C6AF7")])

        tk.Label(toolbar, text="📂 Category:",
                 font=("Segoe UI", 9), bg=self.SURFACE, fg=self.TEXT
                 ).pack(side="left")
        ttk.Combobox(toolbar, textvariable=self.filter_var,
                     values=["All"] + list(FILE_CATEGORIES.keys()),
                     state="readonly", width=12, style="Filter.TCombobox"
                     ).pack(side="left", padx=(6, 16), ipady=3)
        self.filter_var.trace_add("write", lambda *_: self._apply_filters())

        tk.Label(toolbar, text="🏷 Status:",
                 font=("Segoe UI", 9), bg=self.SURFACE, fg=self.TEXT
                 ).pack(side="left")
        self.status_filter_var = tk.StringVar(value="All")
        ttk.Combobox(toolbar, textvariable=self.status_filter_var,
                     values=["All", "Moved", "Skipped", "Error"],
                     state="readonly", width=10, style="Filter.TCombobox"
                     ).pack(side="left", padx=(6, 16), ipady=3)
        self.status_filter_var.trace_add("write", lambda *_: self._apply_filters())

        self.count_label = tk.Label(toolbar, text="",
                                    font=("Segoe UI", 9),
                                    bg=self.SURFACE, fg=self.SUBTEXT)
        self.count_label.pack(side="right")

    def _build_table(self, frame):
        style = ttk.Style()
        style.configure("Report.Treeview",
                        background=self.ROW_B, foreground=self.TEXT,
                        fieldbackground=self.ROW_B, rowheight=28,
                        font=("Segoe UI", 9), borderwidth=0)
        style.configure("Report.Treeview.Heading",
                        background=self.SURFACE, foreground=self.ACCENT2,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Report.Treeview",
                  background=[("selected", self.ACCENT)],
                  foreground=[("selected", self.TEXT)])

        columns = [
            ("no",       "#",         42,  "center"),
            ("filename", "File Name", 240, "w"),
            ("ext",      "Extension", 80,  "center"),
            ("category", "Category",  110, "center"),
            ("dest",     "Moved To",  230, "w"),
            ("status",   "Status",    80,  "center"),
        ]
        col_ids = [c[0] for c in columns]

        self.tree = ttk.Treeview(frame, columns=col_ids,
                                 show="headings", style="Report.Treeview",
                                 selectmode="browse")
        for col_id, heading, width, anchor in columns:
            self.tree.heading(col_id, text=heading,
                              command=lambda c=col_id: self._sort_column(c))
            self.tree.column(col_id, width=width, anchor=anchor,
                             minwidth=40, stretch=(col_id in ("filename", "dest")))

        vsb = ttk.Scrollbar(frame, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", self._on_row_double_click)
        self.tree.tag_configure("odd",     background=self.ROW_A)
        self.tree.tag_configure("even",    background=self.ROW_B)
        self.tree.tag_configure("moved",   foreground=self.SUCCESS)
        self.tree.tag_configure("skipped", foreground=self.WARNING)
        self.tree.tag_configure("error",   foreground=self.ERROR_C)

    def _build_summary_bar(self):
        moved_c   = sum(1 for r in self.all_records if r["status"] == "Moved")
        skipped_c = sum(1 for r in self.all_records if r["status"] == "Skipped")
        error_c   = sum(1 for r in self.all_records if r["status"] == "Error")

        bottom = tk.Frame(self, bg=self.SURFACE, pady=10, padx=16)
        bottom.pack(fill="x")
        tk.Label(bottom,
                 text=(f"  ✅ {moved_c} Moved    ⚠️ {skipped_c} Skipped    "
                       f"❌ {error_c} Errors    │  Total: {len(self.all_records)} files"),
                 font=("Segoe UI", 9),
                 bg=self.SURFACE, fg=self.TEXT).pack(side="left")
        tk.Button(bottom, text="  Close  ",
                  font=("Segoe UI", 9, "bold"),
                  bg=self.ACCENT, fg=self.TEXT,
                  activebackground="#5A4FD0",
                  relief="flat", cursor="hand2", bd=0,
                  pady=6, padx=12,
                  command=self.destroy).pack(side="right")

    # ── Table helpers ─────────────────────────────────────────────────

    def _populate_table(self, records: list):
        for row in self.tree.get_children():
            self.tree.delete(row)
        self._record_map = {}
        for i, rec in enumerate(records, start=1):
            icon       = CATEGORY_ICONS.get(rec["category"], "📦")
            status_tag = rec["status"].lower()
            row_tag    = "odd" if i % 2 else "even"
            iid = self.tree.insert("", "end",
                values=(i, rec["filename"], rec["ext"],
                        f"{icon} {rec['category']}", rec["dest_name"], rec["status"]),
                tags=(row_tag, status_tag))
            self._record_map[iid] = rec
        self.count_label.config(
            text=(f"Showing {len(records)} of {len(self.all_records)} files"
                  "  •  Double-click to open")
        )

    def _apply_filters(self):
        query         = self.search_var.get().lower().strip()
        category      = self.filter_var.get()
        status_filter = self.status_filter_var.get()
        filtered = [
            rec for rec in self.all_records
            if (category      == "All" or rec["category"] == category)
            and (status_filter == "All" or rec["status"]   == status_filter)
            and (not query or query in (
                rec["filename"] + rec["ext"] + rec["category"]
                + rec["dest_name"] + rec["status"]).lower())
        ]
        self._populate_table(filtered)

    def _sort_column(self, col_id: str):
        data = [(self.tree.set(child, col_id), child)
                for child in self.tree.get_children("")]
        data.sort(key=lambda t: t[0].lower() if t[0] else "")
        for index, (_, child) in enumerate(data):
            self.tree.move(child, "", index)
            existing = [t for t in self.tree.item(child, "tags")
                        if t not in ("odd", "even")]
            self.tree.item(child, tags=existing + ["odd" if index % 2 else "even"])

    def _on_row_double_click(self, _event):
        selected = self.tree.focus()
        if not selected:
            return
        rec = self._record_map.get(selected)
        if not rec or rec["status"] != "Moved":
            messagebox.showinfo("Cannot Open",
                                "Only successfully moved files can be opened.")
            return
        target = rec.get("destination", "")
        if not target or not os.path.exists(target):
            messagebox.showwarning("File Not Found",
                                   f"Could not locate:\n{target}")
            return
        try:
            if sys.platform == "win32":
                subprocess.Popen(["explorer", "/select,", os.path.normpath(target)])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-R", target])
            else:
                subprocess.Popen(["xdg-open", os.path.dirname(target)])
        except Exception as exc:
            messagebox.showerror("Open Error", str(exc))

    def _center_on_parent(self, parent):
        self.update_idletasks()
        pw = parent.winfo_x() + parent.winfo_width()  // 2
        ph = parent.winfo_y() + parent.winfo_height() // 2
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"{w}x{h}+{pw - w//2}+{ph - h//2}")
