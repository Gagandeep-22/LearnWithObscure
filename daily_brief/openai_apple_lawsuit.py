"""Standalone Zeno's Brief: OpenAI and Apple legal dispute (29 Nov 2026).

Run from repository root:
  $env:ZENO_PREVIEW="1"; $env:ZENO_SILENT="1"
  uv run manim -p daily_brief/openai_apple_lawsuit.py ZenoOpenAIApple
For narration:
  $env:ZENO_EPISODE="daily_brief/episodes/openai_apple_lawsuit.json"
  uv run --env-file .env python daily_brief/prepare_audio.py
  Remove-Item Env:ZENO_PREVIEW, Env:ZENO_SILENT -ErrorAction SilentlyContinue
  uv run manim -p daily_brief/openai_apple_lawsuit.py ZenoOpenAIApple

News source: https://www.reuters.com/technology/openai-countersues-apple-stealing-trade-secrets-ft-reports-2026-11-27/
All allegations are disputed; this animation makes no finding of wrongdoing.
"""
import os
import sys
from pathlib import Path
from urllib.request import urlretrieve

from manim import *

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.environ["ZENO_EPISODE"] = str(ROOT / "episodes" / "openai_apple_lawsuit.json")

from daily_brief import (  # noqa: E402
    ZenoDailyBrief, SILENT, load_episode, narration_plan, voice_settings,
    at, text, headline, caption, pill, sprite, burst,
    BG, DARK, PURPLE, LAVENDER, PINK, WHITE,
)


class ZenoOpenAIApple(ZenoDailyBrief):
    """Episode-specific full-screen graphics with the original Zeno sprite."""

    def construct(self):
        episode = load_episode()
        if episode["id"] != "2026-11-29-openai-apple-lawsuit":
            raise ValueError("Incorrect Zeno's Brief episode selected")
        clips = None if SILENT else narration_plan(episode, *voice_settings())
        shots = {
            "hook": self.opening,
            "counter": self.counterclaim,
            "claims": self.allegations,
            "reverse": self.apple_first,
            "dispute": self.not_proven,
            "outro": self.signoff,
        }
        for index, segment in enumerate(episode["segments"]):
            wav, duration = (None, float(segment["seconds"])) if SILENT else clips[index]
            self.start_beat(duration, wav, index == len(episode["segments"]) - 1)
            self.background(index)
            shots[segment["visual"]](segment)
            self.finish_beat()

    @staticmethod
    def brand_mark(slug, label, x, y):
        """Load a cached SVG logo, using a text label if offline."""
        icon_dir = ROOT / "assets" / "brand_icons"
        icon = icon_dir / f"{slug}.svg"
        if not icon.is_file():
            try:
                icon_dir.mkdir(parents=True, exist_ok=True)
                urlretrieve(
                    f"https://cdn.jsdelivr.net/npm/simple-icons@v15/icons/{slug}.svg",
                    icon,
                )
            except (OSError, ValueError):
                icon.unlink(missing_ok=True)
        if icon.is_file():
            try:
                mark = SVGMobject(str(icon), fill_color=DARK, stroke_width=0)
                mark.set_fill(DARK, opacity=1)
                mark.scale_to_fit_height(1.2)
                if mark.width > 1.65:
                    mark.scale_to_fit_width(1.65)
                return mark.move_to(at(x, y))
            except (OSError, ValueError):
                pass
        return text(label, size=35, width=2.3, height=.7).move_to(at(x, y))

    def opening(self, segment):
        title = headline("AI TECH\\nSHOWDOWN!", y=5.05, size=89,
                         height=2.0, color=PURPLE)
        apple = self.brand_mark("apple", "APPLE", 1.68, 2.25)
        openai = self.brand_mark("openai", "OPENAI", -1.68, 2.25)
        versus = text("VS", size=62, color=PINK).move_to(at(0, 2.25))
        mascot = sprite(3.65, 0, -1.05)
        rays = burst(mascot.get_center(), 2.0)
        tag = pill("AI SECRETS?", color=PINK, ink=DARK).move_to(at(0, -3.45))
        self.phase(.34, GrowFromCenter(title),
                   FadeIn(openai, scale=.8), FadeIn(apple, scale=.8),
                   GrowFromCenter(versus))
        self.phase(.71, FadeIn(mascot, shift=UP*.3),
                   LaggedStart(*[GrowFromCenter(r) for r in rays],
                               lag_ratio=.05), GrowFromCenter(tag))
        self.phase(1, FadeIn(caption(segment["caption"])),
                   mascot.animate.shift(UP*.12))

    def counterclaim(self, segment):
        title = headline("OPENAI\nCOUNTERSUED\nAPPLE", y=4.7,
                         size=82, height=2.7, color=PURPLE)
        badge = pill("27 NOV 2026", color=DARK).move_to(at(0, 1.7))
        legal = self.document("COUNTERCLAIMS", 0, -.55)
        mascot = sprite(2.35, 0, -3.1)
        self.phase(.3, FadeIn(title, shift=DOWN*.25), FadeIn(badge))
        self.phase(.72, GrowFromCenter(legal), FadeIn(mascot, shift=UP*.2))
        self.phase(1, FadeIn(caption(segment["caption"])))

    def document(self, label, x, y):
        paper = RoundedRectangle(width=5.15, height=2.65, corner_radius=.18,
                                 stroke_color=PURPLE, stroke_width=4,
                                 fill_color=WHITE, fill_opacity=1)
        heading = text(label, size=39, width=4.7, height=.65).move_to(UP*.68)
        lines = VGroup(*[
            Line(LEFT*1.8 + DOWN*d, RIGHT*1.8 + DOWN*d,
                 color=LAVENDER, stroke_width=5)
            for d in (.05, .42, .79)
        ])
        return VGroup(paper, heading, lines).move_to(at(x, y))

    def allegations(self, segment):
        title = headline("OPENAI'S\nALLEGATIONS", y=4.8,
                         size=86, height=2.3, color=PURPLE)
        secret = pill("CONFIDENTIAL INFO", color=DARK).move_to(at(0, 2))
        suppliers = pill("SUPPLIER PRESSURE", color=PINK, ink=DARK).move_to(at(0, .45))
        caution = text("ALLEGED • NOT PROVEN", size=36, width=5.85,
                       color=PURPLE).move_to(at(0, -1.3))
        mascot = sprite(2.6, 0, -3.05)
        self.phase(.28, FadeIn(title), FadeIn(secret, shift=RIGHT*.4))
        self.phase(.60, FadeIn(suppliers, shift=LEFT*.4))
        self.phase(.82, FadeIn(caution), FadeIn(mascot))
        self.phase(1, FadeIn(caption(segment["caption"])))

    def apple_first(self, segment):
        title = headline("BUT APPLE\nSUED FIRST!", y=4.8,
                         size=83, height=2.25, color=PURPLE)
        old = self.document("APPLE'S LAWSUIT", 0, .85)
        date = pill("JULY 2026", color=DARK).move_to(at(0, -1.2))
        mascot = sprite(2.2, 0, -3.15)
        self.phase(.3, GrowFromCenter(title), FadeIn(date))
        self.phase(.72, FadeIn(old, scale=.84), FadeIn(mascot))
        self.phase(1, FadeIn(caption(segment["caption"])))

    def not_proven(self, segment):
        title = headline("CLAIMS ARE\nDISPUTED", y=4.7,
                         size=99, height=2.4, color=PURPLE)
        left = pill("APPLE", color=DARK).move_to(at(-1.55, 1.4))
        right = pill("OPENAI", color=DARK).move_to(at(1.55, 1.4))
        versus = text("VS", size=52, color=PINK).move_to(at(0, .5))
        caution = pill("NOT A VERDICT", color=PINK, ink=DARK).move_to(at(0, -1))
        mascot = sprite(2.15, 0, -3.3)
        self.phase(.32, FadeIn(title), FadeIn(left), FadeIn(right))
        self.phase(.66, GrowFromCenter(versus), FadeIn(caution))
        self.phase(1, FadeIn(mascot), FadeIn(caption(segment["caption"])))

    def signoff(self, segment):
        title = headline("THE AI DEVICE\nRACE HEATS UP!", y=4.65,
                         size=85, height=2.2, color=PURPLE)
        mascot = sprite(4.3, 0, .15)
        halo = Circle(radius=2.34, color=PINK, stroke_width=5).move_to(mascot)
        mascot.set_z_index(2)
        sub = pill("SUBSCRIBE", color=PINK, ink=DARK).move_to(at(0, -2.9))
        channel = headline("LEARN WITH OBSCURE", y=-4.12,
                           size=41, height=.65)
        self.phase(.28, FadeIn(title), Create(halo), FadeIn(mascot, scale=.88))
        self.phase(.65, GrowFromCenter(sub), FadeIn(channel))
        # Omit the duplicate subscribe caption that overlapped channel text.
        self.phase(1, Indicate(sub, color=PURPLE))
