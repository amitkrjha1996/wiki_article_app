"""Entry point for Wiki Article App."""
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
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView

from app.services.wikipedia import WikipediaService, WikipediaServiceError

BACKGROUND=(0.965,0.973,0.988,1); INK=(0.10,0.16,0.25,1); MUTED=(0.39,0.45,0.54,1); BLUE=(0.12,0.35,0.78,1); WHITE=(1,1,1,1)

class WikiArticleApp(App):
    title = "Wiki Article | Daily discovery"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = WikipediaService()
        self.article_url = None
        self.request_in_progress = False

    def build(self):
        root=BoxLayout(orientation="vertical",padding=dp(22),spacing=dp(14))
        with root.canvas.before:
            Color(*BACKGROUND); self.background=Rectangle(pos=root.pos,size=root.size)
        root.bind(pos=self._sync_background,size=self._sync_background)
        header=BoxLayout(orientation="vertical",size_hint_y=None,height=dp(82),spacing=dp(4))
        header.add_widget(self.label("WIKI ARTICLE",13,BLUE,True,22))
        header.add_widget(self.label("A little knowledge, every day.",24,INK,True,46))
        root.add_widget(header)
        self.status=self.label("YOUR DAILY FEATURED ARTICLE",11,MUTED,True,24); root.add_widget(self.status)
        self.scroll=ScrollView(do_scroll_x=False,bar_width=dp(4))
        self.card=BoxLayout(orientation="vertical",padding=dp(22),spacing=dp(14),size_hint_y=None)
        self.card.bind(minimum_height=self.card.setter("height"))
        with self.card.canvas.before:
            Color(*WHITE); self.card_bg=RoundedRectangle(pos=self.card.pos,size=self.card.size,radius=[dp(18)])
        self.card.bind(pos=self._sync_card,size=self._sync_card)
        self.scroll.add_widget(self.card); root.add_widget(self.scroll)
        footer=BoxLayout(size_hint_y=None,height=dp(52),spacing=dp(10))
        self.refresh_button=Button(text="Refresh article",background_normal="",background_color=BLUE,color=WHITE,bold=True)
        self.refresh_button.bind(on_release=lambda *_:self.load_article())
        self.open_button=Button(text="Read on Wikipedia",background_normal="",background_color=(0.88,0.92,0.98,1),color=BLUE,bold=True,disabled=True)
        self.open_button.bind(on_release=lambda *_:self.open_article())
        footer.add_widget(self.refresh_button); footer.add_widget(self.open_button); root.add_widget(footer)
        self.show_message("Loading today's featured article…")
        Clock.schedule_once(lambda _dt:self.load_article(),0)
        return root

    @staticmethod
    def label(text,size,color,bold=False,height= None):
        return Label(text=text,font_size=dp(size),color=color,bold=bold,halign="left",valign="middle",size_hint_y=None,height=dp(height) if height else None)

    def _sync_background(self,widget,*_): self.background.pos=widget.pos; self.background.size=widget.size
    def _sync_card(self,widget,*_): self.card_bg.pos=widget.pos; self.card_bg.size=widget.size

    def show_message(self,message):
        self.card.clear_widgets(); item=self.label(message,16,MUTED,height=dp(130)); item.text_size=(self.card.width-dp(44),None); self.card.add_widget(item)

    def load_article(self):
        if self.request_in_progress: return
        self.request_in_progress=True; self.refresh_button.disabled=True; self.open_button.disabled=True
        self.status.text="CONNECTING TO WIKIMEDIA"; self.show_message("Finding something interesting for you…")
        def worker():
            try:
                article=self.service.get_featured_article(date.today())
                Clock.schedule_once(lambda _dt:self.render_article(article),0)
            except WikipediaServiceError as exc:
                message=str(exc); Clock.schedule_once(lambda _dt:self.show_error(message),0)
            finally: Clock.schedule_once(lambda _dt:self.finish_request(),0)
        Thread(target=worker,daemon=True).start()

    def finish_request(self): self.request_in_progress=False; self.refresh_button.disabled=False
    def render_article(self,article):
        self.article_url=article.url; self.status.text=f"FEATURED ARTICLE  ·  {article.date_label.upper()}"; self.card.clear_widgets()
        title=self.label(article.title,25,INK,True,dp(86)); title.text_size=(self.card.width-dp(44),None); self.card.add_widget(title)
        summary=self.label(article.summary or "Open the full article to discover more.",16,MUTED)
        summary.size_hint_y=None; summary.height=dp(max(150,min(360,40+len(article.summary)//2))); summary.text_size=(self.card.width-dp(44),None); summary.valign="top"
        self.card.add_widget(summary); self.card.add_widget(self.label("Content provided by Wikipedia contributors.",12,MUTED,False,34))
        self.open_button.disabled=not bool(article.url)
    def show_error(self,message):
        self.status.text="ARTICLE UNAVAILABLE"; self.show_message(f"We couldn't load today's article.\n\n{message}\n\nCheck your connection and try again.")
    def open_article(self):
        if self.article_url: webbrowser.open(self.article_url)

if __name__ == "__main__": WikiArticleApp().run()
