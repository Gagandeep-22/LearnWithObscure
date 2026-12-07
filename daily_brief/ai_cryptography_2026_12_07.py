"""Zeno's Brief: AI and cryptography, December 7, 2026.

Uses the established lavender Shorts palette, canonical Zeno sprite,
Gemini Leda voice cache, and measured WAV timing from daily_brief.py.
This episode is intentionally isolated from existing Shorts and Tech Scout.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("ZENO_EPISODE", str(ROOT / "episodes" / "ai_cryptography_2026_12_07.json"))

from manim import *
from daily_brief import (
    ZenoDailyBrief, SILENT, load_episode, narration_plan, voice_settings,
    at, text, headline, caption, pill, sprite, BG, PURPLE, LAVENDER,
    PINK, DARK, WHITE,
)


def lock_icon(scale=1.0):
    shackle = Arc(radius=.71, start_angle=0, angle=PI, color=PURPLE,
                  stroke_width=16).shift(UP*.30)
    body = RoundedRectangle(width=2.10, height=1.55, corner_radius=.20,
                            fill_color=WHITE, fill_opacity=1,
                            stroke_color=PURPLE, stroke_width=7).shift(DOWN*.48)
    hole = Circle(radius=.16, color=PINK, fill_color=PINK,
                  fill_opacity=1, stroke_width=0).shift(DOWN*.31)
    stem = Line(DOWN*.45, DOWN*.78, color=PINK, stroke_width=10)
    return VGroup(shackle, body, hole, stem).scale(scale)


class ZenoCryptoBrief(ZenoDailyBrief):
    def construct(self):
        episode = load_episode()
        if episode["id"] != "2026-12-07-ai-cryptography":
            raise ValueError("Expected episodes/ai_cryptography_2026_12_07.json")
        if len(episode["segments"]) != 5:
            raise ValueError("Expected exactly five narration segments")
        clips = None if SILENT else narration_plan(episode, *voice_settings())
        shots = (self.hook_crypto, self.discovery, self.explain_crypto,
                 self.caveat, self.outro_crypto)
        for i, (segment, shot) in enumerate(zip(episode["segments"], shots)):
            wav, duration = (None, float(segment["seconds"])) if SILENT else clips[i]
            self.start_beat(duration, wav, i == len(shots)-1)
            self.background(i)
            shot(segment)
            self.finish_beat()

    def hook_crypto(self, segment):
        title = headline("AI FOUND A\nWEAK SPOT?!", y=5.05, size=91,
                         height=2.0, color=PURPLE)
        zeno = sprite(3.8, -1.0, -.65, max_width=3.6)
        lock = lock_icon(.78).move_to(at(1.45, .4))
        alarm = pill("CRYPTOGRAPHY", color=PINK, ink=DARK).scale(.83).move_to(at(0, -3.1))
        self.phase(.32, FadeIn(title, shift=DOWN*.4), FadeIn(zeno, shift=UP*.25))
        self.phase(.72, GrowFromCenter(lock), GrowFromCenter(alarm))
        self.phase(1, Indicate(lock, color=PINK), FadeIn(caption(segment["caption"])))

    def discovery(self, segment):
        title = headline("TWO AI LABS\nONE WARNING", y=5.15,
                         size=86, height=1.9, color=PURPLE)
        a = pill("OPENAI", color=PURPLE).scale(1.1).move_to(at(0, 2.1))
        plus = text("+", size=80, color=PINK).move_to(at(0, .75))
        b = pill("ANTHROPIC", color=PURPLE).scale(1.1).move_to(at(0, -.65))
        date = text("DEC 5, 2026", size=40, color=DARK).move_to(at(0, -2.6))
        zeno = sprite(1.75, 2.25, -3.55, max_width=1.8)
        self.phase(.24, FadeIn(title), GrowFromCenter(a))
        self.phase(.74, FadeIn(plus), GrowFromCenter(b), FadeIn(zeno))
        self.phase(1, FadeIn(date), FadeIn(caption(segment["caption"])))

    def explain_crypto(self, segment):
        title = headline("THE MATH BEHIND\nTHE DIGITAL LOCK", y=5.13,
                         size=76, height=2.0, color=PURPLE)
        icon = lock_icon(.87).move_to(at(0, 2.15))
        items = VGroup(
            pill("PRIVATE MESSAGES", color=PURPLE).scale(.79).move_to(at(0, .05)),
            pill("ONLINE TRANSACTIONS", color=PINK, ink=DARK).scale(.79).move_to(at(0, -1.08)),
        )
        zeno = sprite(2.55, 0, -3.1, max_width=2.55)
        self.phase(.29, FadeIn(title), GrowFromCenter(icon))
        self.phase(.72, LaggedStart(*[FadeIn(x, shift=UP*.2) for x in items], lag_ratio=.25))
        self.phase(1, FadeIn(zeno), FadeIn(caption(segment["caption"]).move_to(at(0, -5.48))))

    def caveat(self, segment):
        title = headline("NOT A MASS HACK", y=5.2,
                         size=94, height=1.55, color=PURPLE)
        icon = lock_icon(.88).move_to(at(0, 2.22))
        safe = pill("NO GLOBAL BREACH CLAIM", color=PINK, ink=DARK).scale(.73)
        safe.move_to(at(0, -.10))
        qualifier = text("Not all encryption is broken", size=38,
                         width=6.2, height=.75).move_to(at(0, -1.20))
        zeno = sprite(2.55, 0, -3.18, max_width=2.55)
        self.phase(.32, FadeIn(title), GrowFromCenter(icon))
        self.phase(.72, GrowFromCenter(safe), FadeIn(qualifier))
        self.phase(1, FadeIn(zeno), FadeIn(caption(segment["caption"]).move_to(at(0, -5.48))))

    def outro_crypto(self, segment):
        title = headline("STRONGER LOCKS\nARE COMING", y=5.12,
                         size=83, height=1.9, color=PURPLE)
        future = pill("POST-QUANTUM SECURITY", color=PURPLE).scale(.82)
        future.move_to(at(0, 2.15))
        timeline = pill("TARGET: H1 2027", color=PINK, ink=DARK).scale(.9)
        timeline.move_to(at(0, .85))
        zeno = sprite(3.2, 0, -1.85, max_width=3.25)
        follow = text("LEARN WITH OBSCURE", size=41, width=6.2,
                      color=PURPLE).move_to(at(0, -4.15))
        self.phase(.28, FadeIn(title), GrowFromCenter(future))
        self.phase(.74, GrowFromCenter(timeline), FadeIn(zeno))
        # Keep the closing caption below the brand, with a visible vertical gap.
        closing_caption = caption(segment["caption"]).move_to(at(0, -5.45))
        self.phase(1, FadeIn(follow), FadeIn(closing_caption))
