from __future__ import annotations

import os
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from config.settings import SettingsManager
from core.converter import PDFSettings, PNGToPDFConverter, collect_png_files


def supports_drag_and_drop(widget: object) -> bool:
    return hasattr(widget, "drop_target_register") and hasattr(widget, "dnd_bind")


def parse_margin_values(values: dict[str, str]) -> tuple[float, float, float, float]:
    parsed = []
    for name in ("left", "bottom", "right", "top"):
        raw = values.get(name, "10")
        try:
            parsed.append(float(str(raw).strip()))
        except ValueError:
            parsed.append(10.0)
    return tuple(parsed[0:4])


def parse_margin_percentages(values: dict[str, str]) -> tuple[float, float, float, float]:
    parsed = []
    for name in ("left", "bottom", "right", "top"):
        raw = values.get(name, "10")
        try:
            parsed.append(float(str(raw).strip()))
        except ValueError:
            parsed.append(10.0)
    return tuple(parsed[0:4])


class PNGToPDFApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PNG to PDF Converter")
        self.geometry("1100x700")
        self.minsize(900, 600)

        self.settings_manager = SettingsManager()
        self.settings = self.settings_manager.load()
        self.image_paths: list[Path] = []
        self.current_output_path: Path | None = None
        self.drop_enabled = False

        self._build_ui()
        self._restore_settings()
        self._apply_theme()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=0)
        self.rowconfigure(1, weight=1)

        self._configure_styles()

        header = tk.Frame(self, bd=0, highlightthickness=0)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.columnconfigure(0, weight=1)

        accent_bar = tk.Frame(header, height=4, bg="#4f46e5")
        accent_bar.grid(row=0, column=0, sticky="ew")

        self.content = tk.Frame(header, padx=16, pady=14, bg="#f8fafc")
        self.content.grid(row=1, column=0, sticky="ew")
        self.content.columnconfigure(0, weight=1)

        self.title_label = tk.Label(self.content, text="PNG to PDF Converter", font=("Segoe UI", 20, "bold"), fg="#2563eb", bg="#f8fafc")
        self.title_label.grid(row=0, column=0, sticky="w")
        self.subtitle_var = tk.StringVar(value="Fast, polished, and ready for batch conversions")
        self.subtitle_label = tk.Label(self.content, textvariable=self.subtitle_var, font=("Segoe UI", 10), fg="#64748b", bg="#f8fafc")
        self.subtitle_label.grid(row=1, column=0, sticky="w", pady=(2, 8))

        toolbar = ttk.Frame(self.content)
        toolbar.grid(row=2, column=0, sticky="ew")
        toolbar.columnconfigure(0, weight=1)

        action_buttons = [
            ("＋ Add Files", self.add_files, "Accent.TButton"),
            ("📁 Add Folder", self.add_folder, "Secondary.TButton"),
            ("🗑 Remove", self.remove_selected, "Secondary.TButton"),
            ("✕ Clear", self.clear_list, "Secondary.TButton"),
            ("↑ Move Up", self.move_up, "Secondary.TButton"),
            ("↓ Move Down", self.move_down, "Secondary.TButton"),
            ("⚡ Convert", self.convert, "Primary.TButton"),
        ]
        for index, (text, command, style_name) in enumerate(action_buttons):
            button = ttk.Button(toolbar, text=text, command=command, style=style_name)
            button.grid(row=0, column=index, padx=4, pady=2)
            button.bind("<Enter>", lambda event, widget=button: self._button_hover(widget, True))
            button.bind("<Leave>", lambda event, widget=button: self._button_hover(widget, False))

        left_panel = ttk.Frame(self, padding=(10, 0, 10, 10))
        left_panel.grid(row=1, column=0, sticky="nsew")
        left_panel.columnconfigure(0, weight=1)
        left_panel.rowconfigure(0, weight=1)

        header_row = ttk.Frame(left_panel)
        header_row.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        ttk.Label(header_row, text="Selected images", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w")
        self.status_badge = ttk.Label(header_row, text="Ready", foreground="#2563eb")
        self.status_badge.grid(row=0, column=1, sticky="e")

        self.tree = ttk.Treeview(left_panel, columns=("file", "size", "resolution"), show="headings", height=16)
        self.tree.heading("file", text="File")
        self.tree.heading("size", text="Size")
        self.tree.heading("resolution", text="Resolution")
        self.tree.column("file", width=320, anchor="w")
        self.tree.column("size", width=100, anchor="e")
        self.tree.column("resolution", width=140, anchor="center")
        self.tree.grid(row=1, column=0, sticky="nsew")
        self.tree.bind("<Delete>", lambda event: self.remove_selected())

        right_panel = ttk.LabelFrame(self, text="PDF Options", padding=12)
        right_panel.grid(row=1, column=1, sticky="nsew")
        right_panel.columnconfigure(1, weight=1)

        row = 0
        ttk.Label(right_panel, text="Paper size").grid(row=row, column=0, sticky="w", pady=4)
        self.paper_size_var = tk.StringVar(value=self.settings.paper_size)
        ttk.Combobox(right_panel, textvariable=self.paper_size_var, values=["Original", "A4", "A3", "Letter", "Legal", "Custom"], state="readonly", width=18).grid(row=row, column=1, sticky="ew", pady=4)
        row += 1

        ttk.Label(right_panel, text="Orientation").grid(row=row, column=0, sticky="w", pady=4)
        self.orientation_var = tk.StringVar(value=self.settings.orientation)
        ttk.Combobox(right_panel, textvariable=self.orientation_var, values=["Portrait", "Landscape"], state="readonly", width=18).grid(row=row, column=1, sticky="ew", pady=4)
        row += 1

        ttk.Label(right_panel, text="Margins (mm)").grid(row=row, column=0, sticky="w", pady=4)
        margin_frame = ttk.Frame(right_panel)
        margin_frame.grid(row=row, column=1, sticky="ew", pady=4)
        margin_frame.columnconfigure((0, 1, 2, 3), weight=1)

        self.margin_vars = {
            "left": tk.StringVar(value=str(self.settings.margins_mm[0])),
            "bottom": tk.StringVar(value=str(self.settings.margins_mm[1])),
            "right": tk.StringVar(value=str(self.settings.margins_mm[2])),
            "top": tk.StringVar(value=str(self.settings.margins_mm[3])),
        }

        ttk.Label(margin_frame, text="L").grid(row=0, column=0, padx=(0, 2))
        ttk.Entry(margin_frame, textvariable=self.margin_vars["left"], width=6).grid(row=0, column=1, padx=2)
        ttk.Label(margin_frame, text="B").grid(row=0, column=2, padx=(6, 2))
        ttk.Entry(margin_frame, textvariable=self.margin_vars["bottom"], width=6).grid(row=0, column=3, padx=2)
        ttk.Label(margin_frame, text="R").grid(row=1, column=0, padx=(0, 2), pady=(4, 0))
        ttk.Entry(margin_frame, textvariable=self.margin_vars["right"], width=6).grid(row=1, column=1, padx=2, pady=(4, 0))
        ttk.Label(margin_frame, text="T").grid(row=1, column=2, padx=(6, 2), pady=(4, 0))
        ttk.Entry(margin_frame, textvariable=self.margin_vars["top"], width=6).grid(row=1, column=3, padx=2, pady=(4, 0))
        row += 1

        ttk.Label(right_panel, text="Margin unit").grid(row=row, column=0, sticky="w", pady=4)
        self.margin_unit_var = tk.StringVar(value="mm")
        ttk.Combobox(right_panel, textvariable=self.margin_unit_var, values=["mm", "%"], state="readonly", width=8).grid(row=row, column=1, sticky="w", pady=4)
        self.margin_unit_var.trace_add("write", lambda *_: self._update_preview())
        row += 1

        margin_preview_frame = ttk.LabelFrame(right_panel, text="Preview", padding=8)
        margin_preview_frame.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(4, 0))
        margin_preview_frame.columnconfigure(0, weight=1)
        self.margin_preview_canvas = tk.Canvas(margin_preview_frame, height=140, bg="#f8fafc", highlightthickness=1, highlightbackground="#cbd5e1")
        self.margin_preview_canvas.grid(row=0, column=0, sticky="ew")
        row += 1

        ttk.Label(right_panel, text="DPI").grid(row=row, column=0, sticky="w", pady=4)
        self.dpi_var = tk.StringVar(value=str(self.settings.dpi))
        ttk.Combobox(right_panel, textvariable=self.dpi_var, values=["72", "150", "300", "600"], state="readonly", width=18).grid(row=row, column=1, sticky="ew", pady=4)
        row += 1

        ttk.Label(right_panel, text="Quality").grid(row=row, column=0, sticky="w", pady=4)
        self.quality_var = tk.StringVar(value=self.settings.quality)
        ttk.Combobox(right_panel, textvariable=self.quality_var, values=["Low", "Medium", "High", "Maximum"], state="readonly", width=18).grid(row=row, column=1, sticky="ew", pady=4)
        row += 1

        ttk.Label(right_panel, text="Output name").grid(row=row, column=0, sticky="w", pady=4)
        self.output_name_var = tk.StringVar(value=self.settings.output_name)
        ttk.Entry(right_panel, textvariable=self.output_name_var).grid(row=row, column=1, sticky="ew", pady=4)
        row += 1

        ttk.Label(right_panel, text="Output folder").grid(row=row, column=0, sticky="w", pady=4)
        self.output_folder_var = tk.StringVar(value=self.settings.output_folder or str(Path.cwd() / "output"))
        ttk.Entry(right_panel, textvariable=self.output_folder_var).grid(row=row, column=1, sticky="ew", pady=4)
        ttk.Button(right_panel, text="Browse", command=self.browse_output_folder, style="Secondary.TButton").grid(row=row, column=2, padx=4)
        row += 1

        self.open_after_var = tk.BooleanVar(value=self.settings.open_after_convert)
        ttk.Checkbutton(right_panel, text="Open PDF after conversion", variable=self.open_after_var).grid(row=row, column=0, columnspan=2, sticky="w", pady=4)
        row += 1

        self.timestamp_var = tk.BooleanVar(value=self.settings.timestamp_output)
        ttk.Checkbutton(right_panel, text="Timestamp output filename", variable=self.timestamp_var).grid(row=row, column=0, columnspan=2, sticky="w", pady=4)
        row += 1

        self.theme_var = tk.StringVar(value=self.settings.theme.capitalize())
        ttk.Label(right_panel, text="Theme").grid(row=row, column=0, sticky="w", pady=4)
        ttk.Combobox(right_panel, textvariable=self.theme_var, values=["Light", "Dark"], state="readonly", width=18).grid(row=row, column=1, sticky="ew", pady=4)
        row += 1

        self.theme_var.trace_add("write", lambda *_: self._apply_theme())
        for entry_var in self.margin_vars.values():
            entry_var.trace_add("write", lambda *_: self._update_preview())

        bottom_panel = ttk.Frame(self, padding=10)
        bottom_panel.grid(row=2, column=0, columnspan=2, sticky="ew")
        bottom_panel.columnconfigure(0, weight=1)
        self.progress = ttk.Progressbar(bottom_panel, mode="determinate")
        self.progress.grid(row=0, column=0, sticky="ew")
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(bottom_panel, textvariable=self.status_var).grid(row=1, column=0, sticky="w", pady=4)

        self.bind_all("<Control-o>", lambda event: self.add_files())
        self.bind_all("<Control-Shift-O>", lambda event: self.add_folder())
        self.bind_all("<Control-s>", lambda event: self.convert())
        self.bind_all("<Delete>", lambda event: self.remove_selected())
        self.bind_all("<Control-a>", lambda event: self.select_all())
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        if supports_drag_and_drop(self):
            try:
                self.drop_target_register("DND_Files")
                self.dnd_bind("<<Drop>>", self.on_drop)
                self.drop_enabled = True
            except Exception:
                self.drop_enabled = False

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#f8fafc")
        style.configure("TLabelframe", background="#f8fafc")
        style.configure("TLabelframe.Label", foreground="#0f172a")
        style.configure("TLabel", background="#f8fafc", foreground="#334155")
        style.configure("TButton", padding=(10, 8), font=("Segoe UI", 9, "bold"))
        style.configure("Primary.TButton", background="#2563eb", foreground="#ffffff", padding=(12, 8))
        style.map("Primary.TButton", background=[("active", "#1d4ed8"), ("!disabled", "#2563eb")], foreground=[("active", "#ffffff"), ("!disabled", "#ffffff")])
        style.configure("Accent.TButton", background="#4f46e5", foreground="#ffffff", padding=(12, 8))
        style.map("Accent.TButton", background=[("active", "#4338ca"), ("!disabled", "#4f46e5")], foreground=[("active", "#ffffff"), ("!disabled", "#ffffff")])
        style.configure("Secondary.TButton", background="#e2e8f0", foreground="#0f172a", padding=(10, 8))
        style.map("Secondary.TButton", background=[("active", "#cbd5e1"), ("!disabled", "#e2e8f0")], foreground=[("active", "#0f172a"), ("!disabled", "#0f172a")])
        style.configure("Treeview", rowheight=24, fieldbackground="#ffffff", background="#ffffff", foreground="#0f172a")
        style.configure("Treeview.Heading", background="#e2e8f0", foreground="#0f172a", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#2563eb")], foreground=[("selected", "#ffffff")])
        style.configure("Horizontal.TProgressbar", background="#2563eb")

    def _button_hover(self, widget: ttk.Button, active: bool) -> None:
        if active:
            widget.configure(style="Accent.TButton")
        else:
            widget.configure(style="Secondary.TButton")

    def _update_preview(self) -> None:
        self.margin_preview_canvas.delete("all")
        width = 320
        height = 110
        margin = 18
        page_x = 25
        page_y = 15
        page_w = width - 2 * page_x
        page_h = height - 2 * page_y
        self.margin_preview_canvas.create_rectangle(page_x, page_y, page_x + page_w, page_y + page_h, outline="#2563eb", width=2)

        if self.margin_unit_var.get() == "%":
            values = parse_margin_percentages({name: var.get() for name, var in self.margin_vars.items()})
            left = page_w * values[0] / 100
            top = page_h * values[3] / 100
            right = page_w * values[2] / 100
            bottom = page_h * values[1] / 100
            unit_text = "%"
        else:
            values = parse_margin_values({name: var.get() for name, var in self.margin_vars.items()})
            left = values[0] * 1.2
            top = values[3] * 0.8
            right = values[2] * 1.2
            bottom = values[1] * 0.8
            unit_text = "mm"

        content_x = page_x + left
        content_y = page_y + top
        content_w = page_w - left - right
        content_h = page_h - top - bottom
        self.margin_preview_canvas.create_rectangle(content_x, content_y, content_x + content_w, content_y + content_h, fill="#dbeafe", outline="#60a5fa", width=2)
        self.margin_preview_canvas.create_text(page_x + 8, page_y + 8, anchor="nw", text=f"Margins: L {self.margin_vars['left'].get()} {unit_text}  R {self.margin_vars['right'].get()} {unit_text}", font=("Segoe UI", 8), fill="#475569")
        self.margin_preview_canvas.create_text(page_x + 8, page_y + 24, anchor="nw", text=f"T {self.margin_vars['top'].get()} {unit_text}  B {self.margin_vars['bottom'].get()} {unit_text}", font=("Segoe UI", 8), fill="#475569")

    def _restore_settings(self) -> None:
        self.output_folder_var.set(self.settings.output_folder or str(Path.cwd() / "output"))
        self.output_name_var.set(self.settings.output_name)
        self.paper_size_var.set(self.settings.paper_size)
        self.orientation_var.set(self.settings.orientation)
        self.margin_vars["left"].set(str(self.settings.margins_mm[0]))
        self.margin_vars["bottom"].set(str(self.settings.margins_mm[1]))
        self.margin_vars["right"].set(str(self.settings.margins_mm[2]))
        self.margin_vars["top"].set(str(self.settings.margins_mm[3]))
        self.margin_unit_var.set("mm")
        self.dpi_var.set(str(self.settings.dpi))
        self._update_preview()
        self.quality_var.set(self.settings.quality)
        self.open_after_var.set(self.settings.open_after_convert)
        self.timestamp_var.set(self.settings.timestamp_output)
        self.theme_var.set(self.settings.theme.capitalize())

    def _apply_theme(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        if self.theme_var.get().lower() == "dark":
            self.configure(bg="#0f172a")
            style.configure("TFrame", background="#0f172a")
            if hasattr(self, "title_label"):
                self.title_label.configure(bg="#0f172a", fg="#60a5fa")
            if hasattr(self, "subtitle_label"):
                self.subtitle_label.configure(bg="#0f172a", fg="#cbd5e1")
            if hasattr(self, "content"):
                self.content.configure(bg="#0f172a")
            style.configure("TLabelframe", background="#0f172a")
            style.configure("TLabelframe.Label", foreground="#f8fafc")
            style.configure("TLabel", foreground="#e2e8f0", background="#0f172a")
            style.configure("Secondary.TButton", background="#334155", foreground="#f8fafc")
            style.map("Secondary.TButton", background=[("active", "#475569"), ("!disabled", "#334155")], foreground=[("active", "#f8fafc"), ("!disabled", "#f8fafc")])
            style.configure("Treeview", rowheight=24, fieldbackground="#111827", background="#111827", foreground="#f8fafc")
            style.configure("Treeview.Heading", background="#1f2937", foreground="#f8fafc")
            style.map("Treeview", background=[("selected", "#4f46e5")], foreground=[("selected", "#f8fafc")])
            self.subtitle_var.set("Dark mode is on — ready for late-night batch exporting")
        else:
            self.configure(bg="#f8fafc")
            style.configure("TFrame", background="#f8fafc")
            if hasattr(self, "title_label"):
                self.title_label.configure(bg="#f8fafc", fg="#2563eb")
            if hasattr(self, "subtitle_label"):
                self.subtitle_label.configure(bg="#f8fafc", fg="#64748b")
            if hasattr(self, "content"):
                self.content.configure(bg="#f8fafc")
            style.configure("TLabelframe", background="#f8fafc")
            style.configure("TLabelframe.Label", foreground="#0f172a")
            style.configure("TLabel", foreground="#334155", background="#f8fafc")
            style.configure("Secondary.TButton", background="#e2e8f0", foreground="#0f172a")
            style.map("Secondary.TButton", background=[("active", "#cbd5e1"), ("!disabled", "#e2e8f0")], foreground=[("active", "#0f172a"), ("!disabled", "#0f172a")])
            style.configure("Treeview", rowheight=24, fieldbackground="#ffffff", background="#ffffff", foreground="#0f172a")
            style.configure("Treeview.Heading", background="#e2e8f0", foreground="#0f172a")
            style.map("Treeview", background=[("selected", "#2563eb")], foreground=[("selected", "#ffffff")])
            self.subtitle_var.set("Fast, polished, and ready for batch conversions")

    def add_files(self) -> None:
        paths = filedialog.askopenfilenames(filetypes=[("PNG files", "*.png *.PNG")])
        if not paths:
            return
        self.add_paths(list(paths))

    def add_folder(self) -> None:
        folder = filedialog.askdirectory()
        if not folder:
            return
        self.settings.last_folder = folder
        self.settings_manager.save(self.settings)
        self.add_paths([folder])

    def add_paths(self, paths: list[str | os.PathLike[str]]) -> None:
        discovered = []
        for path in paths:
            p = Path(path).expanduser()
            if p.is_dir():
                discovered.extend(collect_png_files([p]))
            elif p.is_file() and p.suffix.lower() == ".png":
                discovered.append(p)
        for path in discovered:
            if path not in self.image_paths:
                self.image_paths.append(path)
        self.refresh_list()
        self.status_var.set(f"Added {len(discovered)} image(s)")

    def refresh_list(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        for path in self.image_paths:
            try:
                with Path(path).open("rb") as handle:
                    size_bytes = handle.seek(0, os.SEEK_END) or 0
                    handle.seek(0)
            except OSError:
                size_bytes = 0
            try:
                from PIL import Image
                with Image.open(path) as image:
                    width, height = image.size
                    resolution = f"{width}x{height}"
            except Exception:
                resolution = "unknown"
            self.tree.insert("", "end", values=(path.name, self._format_size(size_bytes), resolution))

    def remove_selected(self) -> None:
        selected_items = self.tree.selection()
        if not selected_items:
            return
        selected_indices = [self.tree.index(item) for item in selected_items]
        for index in sorted(selected_indices, reverse=True):
            del self.image_paths[index]
        self.refresh_list()

    def move_up(self) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        index = self.tree.index(selected[0])
        if index <= 0:
            return
        self.image_paths[index], self.image_paths[index - 1] = self.image_paths[index - 1], self.image_paths[index]
        self.refresh_list()
        self.tree.selection_set(self.tree.get_children()[index - 1])

    def move_down(self) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        index = self.tree.index(selected[0])
        if index >= len(self.image_paths) - 1:
            return
        self.image_paths[index], self.image_paths[index + 1] = self.image_paths[index + 1], self.image_paths[index]
        self.refresh_list()
        self.tree.selection_set(self.tree.get_children()[index + 1])

    def clear_list(self) -> None:
        self.image_paths.clear()
        self.refresh_list()

    def select_all(self) -> None:
        self.tree.selection_set(self.tree.get_children())

    def browse_output_folder(self) -> None:
        folder = filedialog.askdirectory(initialdir=self.output_folder_var.get())
        if folder:
            self.output_folder_var.set(folder)

    def convert(self) -> None:
        if not self.image_paths:
            messagebox.showwarning("No images", "Add at least one PNG image before converting.")
            return

        output_folder = Path(self.output_folder_var.get()).expanduser()
        output_folder.mkdir(parents=True, exist_ok=True)
        output_name = self.output_name_var.get().strip() or "converted.pdf"
        if self.timestamp_var.get():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            stem = Path(output_name).stem
            suffix = Path(output_name).suffix or ".pdf"
            output_name = f"{stem}_{timestamp}{suffix}"
        output_path = output_folder / output_name

        self.current_output_path = output_path
        self.progress["value"] = 0
        self.status_var.set("Starting conversion...")
        self.update_idletasks()

        thread = threading.Thread(target=self._convert_worker, args=(output_path,), daemon=True)
        thread.start()

    def _convert_worker(self, output_path: Path) -> None:
        try:
            settings = self._build_pdf_settings()
            converter = PNGToPDFConverter(output_path=output_path, settings=settings)
            converter.convert(
                self.image_paths,
                progress_callback=self._progress_callback,
            )
            self.after(0, lambda: self._conversion_finished(output_path))
        except Exception as exc:  # pragma: no cover - UI path
            self.after(0, lambda: self._conversion_failed(exc))

    def _build_pdf_settings(self) -> PDFSettings:
        margins = parse_margin_values({name: var.get() for name, var in self.margin_vars.items()})
        return PDFSettings(
            paper_size=self.paper_size_var.get().lower(),
            orientation=self.orientation_var.get().lower(),
            margins_mm=margins,
            dpi=int(self.dpi_var.get()),
            quality=self.quality_var.get().lower(),
            compression="none",
        )

    def _progress_callback(self, percent: int, current_image: str, message: str) -> None:
        self.after(0, lambda: self._update_progress(percent, current_image, message))

    def _update_progress(self, percent: int, current_image: str, message: str) -> None:
        self.progress["value"] = percent
        self.status_var.set(f"{message} ({current_image})")
        self.update_idletasks()

    def _conversion_finished(self, output_path: Path) -> None:
        self.progress["value"] = 100
        self.status_var.set(f"Finished: {output_path}")
        self.settings.output_folder = str(output_path.parent)
        self.settings.output_name = output_path.name
        self.settings.paper_size = self.paper_size_var.get().lower()
        self.settings.orientation = self.orientation_var.get().lower()
        self.settings.margins_mm = parse_margin_values({name: var.get() for name, var in self.margin_vars.items()})
        self.settings.dpi = int(self.dpi_var.get())
        self.settings.quality = self.quality_var.get().lower()
        self.settings.open_after_convert = self.open_after_var.get()
        self.settings.timestamp_output = self.timestamp_var.get()
        self.settings.theme = self.theme_var.get().lower()
        self.settings_manager.save(self.settings)
        if self.open_after_var.get():
            os.startfile(output_path) if os.name == "nt" else os.system(f"open '{output_path}'")

    def _conversion_failed(self, error: Exception) -> None:
        self.status_var.set(f"Conversion failed: {error}")
        messagebox.showerror("Conversion failed", str(error))

    def on_close(self) -> None:
        self.settings.output_folder = self.output_folder_var.get()
        self.settings.output_name = self.output_name_var.get() or "converted.pdf"
        self.settings.paper_size = self.paper_size_var.get().lower()
        self.settings.orientation = self.orientation_var.get().lower()
        self.settings.margins_mm = parse_margin_values({name: var.get() for name, var in self.margin_vars.items()})
        self.settings.dpi = int(self.dpi_var.get())
        self.settings.quality = self.quality_var.get().lower()
        self.settings.open_after_convert = self.open_after_var.get()
        self.settings.timestamp_output = self.timestamp_var.get()
        self.settings.theme = self.theme_var.get().lower()
        self.settings_manager.save(self.settings)
        self.destroy()

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        if size_bytes < 1024:
            return f"{size_bytes} B"
        if size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        return f"{size_bytes / (1024 * 1024):.1f} MB"

    def on_drop(self, event) -> None:
        if not event.data:
            return
        paths = [item for item in event.data.split("{") if item]
        self.add_paths(paths)


def run() -> None:
    app = PNGToPDFApp()
    app.mainloop()
