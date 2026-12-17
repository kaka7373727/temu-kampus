"""Theme and UI helpers: font picking, ttk styles, labels, display name."""
import re
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

import config as cfg
from config import T, BG, INK


class ThemeMixin:
    def pick_fonts(self):
        families = set(tkfont.families(self))
        cfg.FONT = next((f for f in ("Segoe UI", "SF Pro Text", "Helvetica Neue", "Inter", "DejaVu Sans", "Arial") if f in families), "Helvetica")
        cfg.MONO = next((f for f in ("Consolas", "Menlo", "DejaVu Sans Mono", "Courier New") if f in families), "Courier")

    def configure_theme(self):
        self.configure(bg=BG)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background=BG, foreground=INK, font=(cfg.FONT, 10), bordercolor=T["border"])
        style.configure("TFrame", background=BG)
        style.configure("TCombobox", fieldbackground=T["field"], background=T["surface_alt"], foreground=INK,
                        arrowcolor=T["primary_hover"], bordercolor=T["border"], lightcolor=T["field"],
                        darkcolor=T["field"], padding=8, arrowsize=16)
        style.map("TCombobox", fieldbackground=[("readonly", T["field"])], foreground=[("readonly", INK)],
                  selectbackground=[("readonly", T["field"])], selectforeground=[("readonly", INK)],
                  bordercolor=[("focus", T["primary"])])
        style.configure("Treeview", background=T["surface"], fieldbackground=T["surface"], foreground=INK,
                        rowheight=46, borderwidth=0, font=(cfg.FONT, 10))
        style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        style.configure("Treeview.Heading", background=T["surface_alt"], foreground=T["muted"],
                        font=(cfg.FONT, 9, "bold"), padding=(12, 12), relief="flat", borderwidth=0)
        style.map("Treeview", background=[("selected", T["selected"])], foreground=[("selected", "#FFFFFF")])
        style.map("Treeview.Heading", background=[("active", T["selected"])])
        for orient in ("Vertical", "Horizontal"):
            style.configure(f"{orient}.TScrollbar", background=T["surface_alt"], troughcolor=T["surface"],
                            bordercolor=T["surface"], arrowcolor=T["muted"], lightcolor=T["surface_alt"],
                            darkcolor=T["surface_alt"], gripcount=0, arrowsize=12)
            style.map(f"{orient}.TScrollbar", background=[("active", T["selected"])])
        self.option_add("*TCombobox*Listbox.background", T["field"])
        self.option_add("*TCombobox*Listbox.foreground", INK)
        self.option_add("*TCombobox*Listbox.selectBackground", T["selected"])
        self.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
        self.option_add("*TCombobox*Listbox.font", (cfg.FONT, 10))

    def label(self, parent, text="", size=10, color=None, bold=False, **kwargs):
        return tk.Label(parent, text=text, font=(cfg.FONT, size, "bold" if bold else "normal"),
                        bg=parent.cget("bg"), fg=color or INK, **kwargs)

    def display_name(self):
        first = re.split(r"[._\-0-9]+", self.email.split("@")[0])[0].title()
        return first or "there"
