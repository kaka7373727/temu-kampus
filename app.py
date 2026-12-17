"""Main TemuKampus window: combines all pages (mixins) into one application."""
import tkinter as tk

from database import connect
from theme import ThemeMixin
from pages.login import LoginMixin
from pages.shell import ShellMixin
from pages.home import HomeMixin
from pages.report import ReportMixin
from pages.items import ItemsMixin
from pages.notifications import NotificationsMixin
from pages.campus_map import MapMixin


class TemuKampus(ThemeMixin, LoginMixin, ShellMixin, HomeMixin, ReportMixin,
                 ItemsMixin, NotificationsMixin, MapMixin, tk.Tk):
    def __init__(self):
        super().__init__()
        self.pick_fonts()
        self.title("TemuKampus")
        self.geometry("1180x820")
        self.minsize(1040, 740)
        self.email = ""
        self.hover_tile = None
        self.selected_tile = None
        self.conn = connect()
        self.configure_theme()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.build_login()
        self.build_main()
        self.after(3000, self.poll)

    def poll(self):
        if self.email: self.update_badge()
        self.after(3000, self.poll)

    def close(self):
        self.conn.close()
        self.destroy()
