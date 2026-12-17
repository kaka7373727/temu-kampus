"""Reusable drawing/UI components: mix, round_rect, chip, make_entry, RButton, Card."""
import tkinter as tk
from tkinter import font as tkfont

import config as cfg
from config import T, INK


def mix(c1, c2, t):
    """Blend two #rrggbb colours; t=0 gives c1, t=1 gives c2."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def round_rect(canvas, x1, y1, x2, y2, r=14, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


def chip(parent, text, color, ink=None, size=8):
    """A small rounded pill label."""
    f = tkfont.Font(family=cfg.FONT, size=size, weight="bold")
    w, h = f.measure(text) + 22, f.metrics("linespace") + 10
    c = tk.Canvas(parent, width=w, height=h, bg=parent.cget("bg"), highlightthickness=0, bd=0)
    round_rect(c, 0, 0, w, h, h / 2, fill=color, outline=color)
    c.create_text(w / 2, h / 2, text=text, fill=ink or T["background"], font=f)
    return c


def make_entry(parent, show="", textvariable=None):
    return tk.Entry(parent, font=(cfg.FONT, 11), bg=T["field"], fg=INK, insertbackground=T["primary_hover"],
                    relief="flat", bd=0, show=show, textvariable=textvariable, highlightthickness=1,
                    highlightbackground=T["border"], highlightcolor=T["primary"])


class RButton(tk.Canvas):
    """Rounded, hoverable button drawn on a canvas. Kinds: primary, ghost, nav."""

    def __init__(self, parent, text, command, kind="primary", height=44, radius=12, align=None, width=0, size=10):
        super().__init__(parent, height=height, bg=parent.cget("bg"), highlightthickness=0, bd=0, cursor="hand2")
        if width:
            self.configure(width=width)
        self.text, self.command, self.kind, self.radius, self.size = text, command, kind, radius, size
        self.align = align or ("left" if kind == "nav" else "center")
        self.btn_h, self.hover, self.active, self.badge = height, False, False, 0
        self.bind("<Configure>", lambda _: self.draw())
        self.bind("<Enter>", lambda _: self.set_hover(True))
        self.bind("<Leave>", lambda _: self.set_hover(False))
        self.bind("<Button-1>", lambda _: self.command())

    def set_hover(self, value):
        self.hover = value
        self.draw()

    def set_active(self, value):
        self.active = value
        self.draw()

    def set_badge(self, value):
        self.badge = value
        self.draw()

    def set_kind(self, kind):
        self.kind = kind
        self.draw()

    def draw(self):
        self.delete("all")
        w, h = max(self.winfo_width(), 2), self.btn_h
        if self.kind == "primary":
            fill = T["primary_hover"] if self.hover else T["primary"]
            fg, outline = T["primary_ink"], fill
        elif self.kind == "ghost":
            fill = T["selected"] if self.hover else T["surface_alt"]
            fg, outline = INK, T["border"]
        else:
            if self.active:
                fill, fg = T["selected"], "#FFFFFF"
            elif self.hover:
                fill, fg = T["surface"], INK
            else:
                fill, fg = T["sidebar"], T["muted"]
            outline = fill
        round_rect(self, 1, 1, w - 1, h - 1, self.radius, fill=fill, outline=outline)
        if self.kind == "nav" and self.active:
            self.create_line(11, h / 2 - 9, 11, h / 2 + 9, fill=T["primary_hover"], width=3, capstyle="round")
        if self.align == "left":
            self.create_text(28, h / 2, text=self.text, anchor="w", fill=fg, font=(cfg.FONT, self.size, "bold"))
        else:
            self.create_text(w / 2, h / 2, text=self.text, fill=fg, font=(cfg.FONT, self.size, "bold"))
        if self.badge:
            self.create_oval(w - 38, h / 2 - 11, w - 16, h / 2 + 11, fill=T["coral"], outline="")
            self.create_text(w - 27, h / 2, text=str(self.badge), fill=T["background"], font=(cfg.MONO, 9, "bold"))


class Card(tk.Frame):
    """A rounded panel. Put content in `card.body`."""

    def __init__(self, parent, fill=None, outline=None, radius=18, pad=20, stripe=None):
        super().__init__(parent, bg=parent.cget("bg"))
        self.fill, self.outline, self.radius, self.stripe = fill or T["surface"], outline or T["border"], radius, stripe
        self.back = tk.Canvas(self, bg=parent.cget("bg"), highlightthickness=0, bd=0)
        self.back.place(x=0, y=0, relwidth=1, relheight=1)
        self.body = tk.Frame(self, bg=self.fill)
        self.body.pack(fill="both", expand=True, padx=pad, pady=pad)
        self.back.bind("<Configure>", self.redraw)

    def redraw(self, e):
        self.back.delete("all")
        round_rect(self.back, 1, 1, e.width - 1, e.height - 1, self.radius, fill=self.fill, outline=self.outline)
        if self.stripe:
            self.back.create_line(self.radius + 4, 2, e.width - self.radius - 4, 2, fill=self.stripe, width=3, capstyle="round")
