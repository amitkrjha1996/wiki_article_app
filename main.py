"""Entry point for the Wiki Article App."""

from __future__ import annotations

import webbrowser
from datetime import date
from threading import Thread

from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import AsyncImage
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView

from app.services.wikipedia import WikipediaService, WikipediaServiceError


BACKGROUND = (0.035, 0.055, 0.09, 1)
SURFACE = (0.075, 0.105, 0.16, 1)
SURFACE_ALT = (0.10, 0.14, 0.21, 1)
INK = (0.92, 0.95, 0.99, 1)
MUTED = (0.64, 0.70, 0.79, 1)
ACCENT = (0.38, 0.66, 1.0, 1)
ACCENT_DARK = (0.12, 0.27, 0.48, 1)
WHITE = (1, 1, 1, 1)


class WikiArticleApp(App):
    title = "Wiki Article | Daily discovery"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = WikipediaService()
        self.article_url = None
        self.request_in_progress = False

    def build(self):
        root = BoxLayout(
            orientation="vertical",
            padding=[dp(24), dp(20), dp(24), dp(20)],
            spacing=dp(16),
        )
        with root.canvas.before:
            Color(*BACKGROUND)
            self.background = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._sync_background, size=self._sync_background)

        header = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(88),
            spacing=dp(5),
        )
        header.add_widget(
            self.label("W I K I   /   DAILY EDITION", 11, ACCENT, True, dp(22))
        )
        header.add_widget(
            self.label("A little knowledge, every day.", 25, INK, True, dp(46))
        )
        root.add_widget(header)

        self.status = self.label(
            "TODAY'S FEATURED ARTICLE", 10, MUTED, True, dp(24)
        )
        root.add_widget(self.status)

        self.scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(4),
            scroll_type=["bars", "content"],
        )
        self.card = BoxLayout(
            orientation="vertical",
            padding=dp(22),
            spacing=dp(16),
            size_hint_y=None,
        )
        self.card.bind(minimum_height=self.card.setter("height"))
        with self.card.canvas.before:
            Color(*SURFACE)
            self.card_bg = RoundedRectangle(
                pos=self.card.pos,
                size=self.card.size,
                radius=[dp(20)],
            )
        self.card.bind(pos=self._sync_card, size=self._sync_card)
        self.scroll.add_widget(self.card)
        root.add_widget(self.scroll)

        footer = BoxLayout(
            size_hint_y=None,
            height=dp(54),
            spacing=dp(12),
        )
        self.refresh_button = Button(
            text="↻  Refresh article",
            background_normal="",
            background_down="",
            background_color=ACCENT_DARK,
            color=INK,
            bold=True,
            font_size=dp(14),
        )
        self.refresh_button.bind(on_release=lambda *_: self.load_article())

        self.open_button = Button(
            text="Read on Wikipedia  ↗",
            background_normal="",
            background_down="",
            background_color=SURFACE_ALT,
            color=ACCENT,
            bold=True,
            font_size=dp(14),
            disabled=True,
        )
        self.open_button.bind(on_release=lambda *_: self.open_article())

        footer.add_widget(self.refresh_button)
        footer.add_widget(self.open_button)
        root.add_widget(footer)

        self.show_message("Finding something interesting for you…")
        Clock.schedule_once(lambda _dt: self.load_article(), 0)
        return root

    @staticmethod
    def label(text, size, color, bold=False, height=None):
        options = {
            "text": text,
            "font_size": dp(size),
            "color": color,
            "bold": bold,
            "halign": "left",
            "valign": "middle",
            "size_hint_y": None,
        }
        if height is not None:
            options["height"] = height
        return Label(**options)

    def _sync_background(self, widget, *_):
        self.background.pos = widget.pos
        self.background.size = widget.size

    def _sync_card(self, widget, *_):
        self.card_bg.pos = widget.pos
        self.card_bg.size = widget.size

    def show_message(self, message):
        self.card.clear_widgets()
        item = self.label(message, 16, MUTED, height=dp(130))
        item.text_size = (self.card.width - dp(44), None)
        self.card.add_widget(item)

    def load_article(self):
        if self.request_in_progress:
            return

        self.request_in_progress = True
        self.refresh_button.disabled = True
        self.open_button.disabled = True
        self.status.text = "CONNECTING TO WIKIMEDIA"
        self.show_message("Finding something interesting for you…")

        def worker():
            try:
                article = self.service.get_featured_article(date.today())
                Clock.schedule_once(
                    lambda _dt: self.render_article(article), 0
                )
            except WikipediaServiceError as exc:
                message = str(exc)
                Clock.schedule_once(
                    lambda _dt: self.show_error(message), 0
                )
            finally:
                Clock.schedule_once(lambda _dt: self.finish_request(), 0)

        Thread(target=worker, daemon=True).start()

    def finish_request(self):
        self.request_in_progress = False
        self.refresh_button.disabled = False

    def render_article(self, article):
        self.article_url = article.url
        self.status.text = f"FEATURED ARTICLE  /  {article.date_label.upper()}"
        self.card.clear_widgets()

        if article.image_url:
            image_frame = BoxLayout(
                size_hint_y=None,
                height=dp(210),
                padding=0,
            )
            image = AsyncImage(
                source=article.image_url,
                size_hint=(1, 1),
                allow_stretch=True,
                keep_ratio=True,
            )
            image_frame.add_widget(image)
            self.card.add_widget(image_frame)

        title = self.label(
            article.title,
            28,
            INK,
            True,
            dp(82),
        )
        title.text_size = (self.card.width - dp(44), None)
        self.card.add_widget(title)

        summary_text = (
            article.summary or "Open the full article to discover more."
        )
        summary = self.label(summary_text, 16, MUTED)
        summary.size_hint_y = None
        summary.height = dp(max(150, min(420, 48 + len(summary_text) // 2)))
        summary.text_size = (self.card.width - dp(44), None)
        summary.valign = "top"
        self.card.add_widget(summary)

        self.card.add_widget(
            self.label(
                "CONTENT PROVIDED BY WIKIPEDIA CONTRIBUTORS",
                10,
                ACCENT,
                True,
                dp(28),
            )
        )
        self.open_button.disabled = not bool(article.url)

    def show_error(self, message):
        self.status.text = "ARTICLE UNAVAILABLE"
        self.show_message(
            "We couldn't load today's article.\n\n"
            f"{message}\n\n"
            "Check your connection and try again."
        )

    def open_article(self):
        if self.article_url:
            webbrowser.open(self.article_url)


if __name__ == "__main__":
    WikiArticleApp().run()
