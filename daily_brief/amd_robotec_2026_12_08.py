"""Zeno's Brief | AMD + Robotec.ai | December 8, 2026.
Uses real press/blog imagery when licensed assets are present. Falls back to
original Manim graphics offline. Same Gemini narration cache and Zeno sprite.
"""
import os
import sys
from pathlib import Path
from manim import *
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("ZENO_EPISODE", str(ROOT / "episodes" / "amd_robotec_2026_12_08.json"))
from daily_brief import (
    ZenoDailyBrief, SILENT, load_episode, narration_plan, voice_settings,
    at, text, headline, caption, pill, sprite, BG, PURPLE, LAVENDER,
    PINK, DARK, WHITE,
)

MEDIA = ROOT / "assets" / "robotec_2026_12_08"

def media(name, width=6.15, height=4.55):
    path = MEDIA / name
    if not path.is_file():
        return None
    image = ImageMobject(str(path))
    # Contain image so it cannot overlap the title, caption or Zeno.
    image.scale_to_fit_width(width)
    if image.height > height:
        image.scale_to_fit_height(height)
    return image

def framed_image(name, y=0.75, source="AMD / Robotec.ai"):
    img = media(name)
    if img is None:
        return None
    img.move_to(at(0, y))
    border = SurroundingRectangle(img, color=PURPLE, buff=.12, stroke_width=4)
    # Tiny legible source label for factual/editorial imagery.
    credit = text("IMAGE: " + source, size=25, width=6.2, height=.4,
                  color=DARK, bold=False).move_to(at(0, y-img.height/2-.43))
    return Group(img, border, credit)

def robot_symbol():
    head = RoundedRectangle(width=1.5, height=1.05, corner_radius=.23,
                            color=PURPLE, stroke_width=5,
                            fill_color=WHITE, fill_opacity=1)
    eyes = VGroup(*[Dot(RIGHT*x, radius=.105, color=PURPLE) for x in (-.38,.38)])
    antenna = Line(UP*.53, UP*.90, color=PURPLE, stroke_width=5)
    bulb = Dot(UP*.96, radius=.11, color=PINK)
    body = RoundedRectangle(width=1.27, height=.96, corner_radius=.22,
                            color=PURPLE, stroke_width=4,
                            fill_color=LAVENDER, fill_opacity=.78).shift(DOWN*1.04)
    return VGroup(body, head, eyes, antenna, bulb)

class ZenoRobotecBrief(ZenoDailyBrief):
    def construct(self):
        episode = load_episode()
        if episode["id"] != "2026-12-08-amd-robotec-physical-ai":
            raise ValueError("Select amd_robotec_2026_12_08.json with ZENO_EPISODE")
        if len(episode["segments"]) != 5:
            raise ValueError("Expected five narration beats")
        clips = None if SILENT else narration_plan(episode, *voice_settings())
        shots = (self.hook_robot, self.deal_robot, self.warehouse,
                 self.bridge, self.outro_robot)
        for i, (segment, shot) in enumerate(zip(episode["segments"], shots)):
            wav, duration = (None, float(segment["seconds"])) if SILENT else clips[i]
            self.start_beat(duration, wav, i == len(shots)-1)
            self.background(i)
            shot(segment)
            self.finish_beat()

    def hook_robot(self, segment):
        title = headline("ROBOTS TRAIN\\nIN VIRTUAL WORLDS?!",
                         y=5.1, size=82, height=2.0, color=PURPLE)
        bot = robot_symbol().scale(1.08).move_to(at(1.1, 1.1))
        sim = VGroup(*[
            Line(at(-2.6,y), at(2.6,y), color=LAVENDER,
                 stroke_width=2, stroke_opacity=.65)
            for y in (-.6,.0,.6,1.2,1.8)
        ], *[
            Line(at(x,-.6),at(x,1.8),color=LAVENDER,
                 stroke_width=2, stroke_opacity=.6)
            for x in (-2.4,-1.2,0,1.2,2.4)
        ])
        zeno = sprite(3.15, -1.8, -2.4, max_width=3.0)
        self.phase(.33, FadeIn(title), Create(sim), FadeIn(zeno))
        self.phase(.72, GrowFromCenter(bot), bot.animate.shift(UP*.18))
        self.phase(1, FadeIn(caption(segment["caption"]).move_to(at(0,-5.52))))

    def deal_robot(self, segment):
        title = headline("AMD + ROBOTEC.AI", y=5.25, size=78,
                         height=1.3, color=PURPLE)
        photo = framed_image("amd_press.jpg", y=1.12, source="AMD")
        zeno = sprite(2.75, -2.0, -3.1, max_width=2.55)
        fallback = VGroup(pill("AMD",color=PURPLE),
                          pill("ROBOTEC.AI",color=PINK,ink=DARK))
        fallback.arrange(DOWN,buff=.55).move_to(at(0,1.1))
        self.phase(.28, FadeIn(title))
        self.phase(.72, FadeIn(photo) if photo is not None
                   else FadeIn(fallback,shift=UP*.3), FadeIn(zeno))
        self.phase(1, FadeIn(caption(segment["caption"]).move_to(at(0,-5.52))))

    def warehouse(self, segment):
        title = headline("TEST ROBOTS\\nBEFORE DEPLOYMENT", y=5.2,
                         size=77, height=1.9, color=PURPLE)
        photo = framed_image("warehouse_robot.jpg", y=1.1, source="AMD / Robotec.ai")
        if photo is None:
            border = RoundedRectangle(width=6.1,height=3.95,corner_radius=.25,
                        stroke_color=PURPLE,stroke_width=4,
                        fill_color=WHITE,fill_opacity=1).move_to(at(0,1.05))
            shelves=VGroup(*[
                RoundedRectangle(width=.8,height=2.3,corner_radius=.1,
                    color=PURPLE,fill_color=LAVENDER,fill_opacity=.5)
                    .move_to(at(x,1.1)) for x in (-2.1,.0,2.1)
            ])
            bot=robot_symbol().scale(.52).move_to(at(-1.03,.1))
            picture=VGroup(border,shelves,bot)
        else:
            picture=photo
        zeno=sprite(2.6,-2.05,-3.25,max_width=2.4)
        self.phase(.3,FadeIn(title),FadeIn(picture,shift=UP*.25))
        self.phase(.74,FadeIn(zeno),
                   GrowFromCenter(pill("SIMULATE FIRST",color=PINK,ink=DARK)
                                  .scale(.73).move_to(at(1.1,-2.7))))
        self.phase(1,FadeIn(caption(segment["caption"]).move_to(at(0,-5.52))))

    def bridge(self, segment):
        title=headline("VIRTUAL TESTS\\nREAL-WORLD ROBOTS",y=5.2,
                       size=76,height=2.0,color=PURPLE)
        photo=framed_image("robotec_simulation.jpg",y=1.2,source="Robotec.ai")
        if photo is None:
            virtual=robot_symbol().scale(.72).move_to(at(-1.65,1.3))
            reality=robot_symbol().scale(.72).move_to(at(1.65,1.3))
            arrow=Arrow(at(-.5,1.3),at(.5,1.3),buff=0,
                        color=PINK,stroke_width=7)
            picture=VGroup(virtual,arrow,reality)
        else:
            picture=photo
        zeno=sprite(2.55,-2.05,-3.12,max_width=2.45)
        self.phase(.28,FadeIn(title),FadeIn(picture,shift=UP*.18))
        self.phase(.74,FadeIn(zeno),
                   GrowFromCenter(pill("PHYSICAL AI").scale(.85).move_to(at(1.2,-2.7))))
        self.phase(1,FadeIn(caption(segment["caption"]).move_to(at(0,-5.52))))

    def outro_robot(self,segment):
        title=headline("WOULD YOU TRUST\\nA ROBOT?",y=5.15,
                       size=88,height=2.0,color=PURPLE)
        zeno=sprite(4.0,0,.25,max_width=3.8)
        question=pill("COMMENT BELOW",color=PINK,ink=DARK).move_to(at(0,-2.8))
        brand=text("LEARN WITH OBSCURE",size=42,width=6.2,
                   color=PURPLE).move_to(at(0,-4.15))
        cap=caption(segment["caption"]).move_to(at(0,-5.5))
        self.phase(.33,FadeIn(title),FadeIn(zeno,shift=UP*.3))
        self.phase(.72,GrowFromCenter(question))
        self.phase(1,FadeIn(brand),FadeIn(cap))
