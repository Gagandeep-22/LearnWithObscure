"""Manim intros, transitions and outro for the Zeno Tech Scout tutorial.

Run from repository root:
 uv run manim -pqh videos/zeno_tech_scout/manim_scenes.py TechScoutIntro
 uv run manim -pqh videos/zeno_tech_scout/manim_scenes.py TechScoutOutro

Scenes are silent: the final video's synchronized dialogue is added during
screen-recording assembly. Canonical character art is loaded unchanged.
"""
from pathlib import Path
from manim import *
from manimpango import list_fonts

ROOT = Path(__file__).resolve().parents[2]
OBSCURE_ASSET = ROOT / "assets" / "characters" / "student_chibi.png"
ZENO_ASSET = ROOT / "assets" / "characters" / "robot_mentor.png"
# Match the established Learn With Obscure palette used by AI Universe and Zeno's Brief.
BG, DARK = "#E6D9F2", "#352044"
PURPLE, LAVENDER, PINK, WHITE = "#7B3FA1", "#A987C5", "#FF75AC", "#FFFFFF"

# Same font priority as AI Universe and Zeno\'s Brief (avoid Manim\'s default font).
_AVAILABLE_FONTS = {name.casefold(): name for name in list_fonts()}
FONT = next((_AVAILABLE_FONTS[name.casefold()] for name in (
    "Poppins", "Montserrat", "Inter", "Segoe UI", "DejaVu Sans", "Arial",
    "Liberation Sans", "Noto Sans", "Sans"
) if name.casefold() in _AVAILABLE_FONTS), "sans-serif")


def mascot(path, height):
    if not path.is_file():
        raise FileNotFoundError(f"Missing original mascot art: {path}")
    img = ImageMobject(str(path))
    img.scale_to_fit_height(min(height, img.height))
    return img


def label(text, color=DARK, size=30):
    return Text(text, color=color, font_size=size, font=FONT, weight=BOLD)


class ScoutTheme(Scene):
    def setup_stage(self):
        self.camera.background_color = BG
        for direction, thickness in ((UP, 0.11), (DOWN, 0.08)):
            bar = Rectangle(width=config.frame_width, height=thickness,
                            stroke_width=0, fill_color=PURPLE, fill_opacity=1)
            bar.to_edge(direction, buff=0)
            self.add(bar)

    def characters(self):
        obscure = mascot(OBSCURE_ASSET, 3.95).to_edge(LEFT, buff=0.22)
        zeno = mascot(ZENO_ASSET, 3.78).to_edge(RIGHT, buff=0.29)
        obscure.shift(DOWN * 0.74)
        zeno.shift(DOWN * 0.72)
        return obscure, zeno

    def speech_card(self, speaker, lines):
        is_obscure = speaker == "Obscure"
        panel = RoundedRectangle(corner_radius=0.22, width=8.0, height=2.13,
                                 stroke_color=PINK if is_obscure else PURPLE,
                                 stroke_width=2.5, fill_color=WHITE,
                                 fill_opacity=0.97).move_to(UP * 0.06)
        who = label("OBSCURE" if is_obscure else "ZENO SENSEI",
                    PINK if is_obscure else PURPLE, 22)
        who.move_to(panel.get_top() + DOWN * 0.38)
        body = VGroup(*(label(line, DARK, 28) for line in lines))
        body.arrange(DOWN, buff=0.13).move_to(panel.get_center() + DOWN * 0.18)
        if body.width > panel.width - 0.25:
            body.scale_to_fit_width(panel.width - 0.25)
        return VGroup(panel, who, body)


class TechScoutIntro(ScoutTheme):
    """Match the original voiceover, 0–21.08 seconds; demo starts afterward."""

    def construct(self):
        self.setup_stage()
        brand = label("LEARN WITH OBSCURE", PURPLE, 31).to_edge(UP, buff=0.32)
        title = label("BUILDING OUR FIRST AI NEWS SCOUT", DARK, 31)
        title.next_to(brand, DOWN, buff=0.20)
        obscure, zeno = self.characters()
        self.add(brand, title)
        self.play(FadeIn(obscure, shift=RIGHT * .2),
                  FadeIn(zeno, shift=LEFT * .2), run_time=.28)
        cues = [
            (0.00, 5.74, "Obscure", ["Zeno Sensei! You promised we'd",
                                     "build an AI agent. Today's the day?"]),
            (6.10, 12.42, "Zeno Sensei", ["Meet Zeno Tech Scout!",
                                          "It discovers AI news for our channel."]),
            (12.78, 15.79, "Obscure", ["Like our daily Zeno's Brief Shorts?"]),
            (16.13, 20.35, "Zeno Sensei", ["Exactly! First, we build its brain.",
                                           "Superhero cape optional."]),
        ]
        elapsed, previous = .28, None
        for start, end, speaker, spoken in cues:
            if start > elapsed:
                self.wait(start - elapsed)
                elapsed = start
            current = self.speech_card(speaker, spoken)
            if previous is None:
                self.play(FadeIn(current, shift=UP * .12), run_time=.20)
            else:
                self.play(ReplacementTransform(previous, current), run_time=.20)
            elapsed += .20
            self.wait(max(0, end - elapsed))
            elapsed = end
            previous = current
        self.wait(max(0, 21.08 - elapsed))


class TechScoutChapter(ScoutTheme):
    """Optional ~2s bumper; set CHAPTER_TITLE in the environment."""

    def construct(self):
        import os
        self.setup_stage()
        title = label(os.getenv("CHAPTER_TITLE", "RSS FEEDS TO AI SHORTLIST"), DARK, 42)
        title.scale_to_fit_width(min(title.width, 11.7))
        line = Line(LEFT * 4.5, RIGHT * 4.5, color=PINK, stroke_width=4)
        line.next_to(title, DOWN, buff=.35)
        robot = mascot(ZENO_ASSET, 2.25).to_corner(DR, buff=.22)
        self.play(FadeIn(title, shift=UP * .25),
                  Create(line), FadeIn(robot), run_time=.4)
        self.wait(1.35)
        self.play(FadeOut(title), FadeOut(line), FadeOut(robot), run_time=.25)


class TechScoutOutro(ScoutTheme):
    """~38s closing card; add Obscure and Zeno Sensei VO in the editor."""

    def construct(self):
        self.setup_stage()
        title = label("TO BE CONTINUED...", DARK, 44).to_edge(UP, buff=.47)
        sub = label("ZENO TECH SCOUT  |  PART TWO", PURPLE, 27)
        sub.next_to(title, DOWN, buff=.23)
        obscure, zeno = self.characters()
        self.play(FadeIn(title), FadeIn(sub), FadeIn(obscure),
                  FadeIn(zeno), run_time=.5)
        points = VGroup(
            label("NEXT: VERIFY SOURCES", LAVENDER, 31),
            label("RANK STORIES & CHOOSE THE BEST", DARK, 27),
            label("FOR ZENO'S BRIEF SHORTS", PINK, 27),
        ).arrange(DOWN, buff=.21).move_to(DOWN * .1)
        panel = RoundedRectangle(width=8.05, height=2.85, corner_radius=.2,
                                 fill_color=WHITE, fill_opacity=.97,
                                 stroke_color=PURPLE, stroke_width=2).move_to(points)
        self.play(FadeIn(panel), LaggedStart(
            *(FadeIn(p, shift=UP * .12) for p in points), lag_ratio=.13),
            run_time=.8)
        self.wait(13)
        cta = VGroup(
            label("LIKE  •  SHARE  •  SUBSCRIBE", DARK, 37),
            label("LEARN WITH OBSCURE", PURPLE, 32),
            label("COMMENT WHAT WE SHOULD BUILD NEXT!", PINK, 22),
        ).arrange(DOWN, buff=.24).move_to(DOWN * .05)
        self.play(FadeOut(panel), FadeOut(points), FadeIn(cta), run_time=.55)
        self.wait(23.45)
