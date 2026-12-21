"""Zeno's Brief, 21 December 2026: Meta Muse Glimmer 1.5.

Uses the established ZenoDailyBrief timing, portrait safe area, original
character PNG, lavender palette, sound-free wipes, and cached Leda narration.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("ZENO_EPISODE", str(ROOT / "episodes" / "muse_glimmer_1_5.json"))

from daily_brief import (
    ZenoDailyBrief, SILENT, load_episode, narration_plan, voice_settings,
    at, text, headline, caption, pill, sprite, burst, BG, DARK, PURPLE,
    LAVENDER, PINK, WHITE,
)
from manim import *


class ZenoMuseGlimmer15(ZenoDailyBrief):
    def construct(self):
        episode = load_episode()
        if episode["id"] != "2026-12-21-muse-glimmer-1-5":
            raise ValueError("Select episodes/muse_glimmer_1_5.json.")
        clips = None if SILENT else narration_plan(episode, *voice_settings())
        shots = {
            "hook": self.opening, "reveal": self.reveal,
            "agent": self.agent, "local": self.local,
            "hardware": self.hardware, "open": self.open_weights,
            "outro": self.subscribe_outro,
        }
        for index, segment in enumerate(episode["segments"]):
            wav, duration = (None, float(segment["seconds"])) if SILENT else clips[index]
            self.start_beat(duration, wav, index == len(episode["segments"])-1)
            self.background(index)
            shots[segment["visual"]](segment, episode)
            self.finish_beat()

    def header(self, words):
        return headline(words, y=4.9, size=89, height=2.2, color=PURPLE)

    def laptop(self, x=0, y=0, width=4.1):
        screen = RoundedRectangle(width=4.1, height=2.65, corner_radius=.16,
            color=DARK, stroke_width=5, fill_color=WHITE, fill_opacity=1)
        inner = RoundedRectangle(width=3.7, height=2.25, corner_radius=.08,
            stroke_width=0, fill_color=DARK, fill_opacity=1).move_to(screen)
        code = text("</>", size=107, width=2.25, height=1.2, color=PINK).move_to(inner)
        base = Polygon([-2.05,-1.31,0], [2.05,-1.31,0], [2.5,-1.75,0],
            [-2.5,-1.75,0], color=PURPLE, stroke_width=3,
            fill_color=LAVENDER, fill_opacity=1)
        return VGroup(screen, inner, code, base).scale_to_fit_width(width).move_to(at(x,y))

    def cloud(self, x, y):
        # Three circles and a rounded base form a recognizable cloud outline.
        fill = VGroup(
            RoundedRectangle(width=2.65,height=.95,corner_radius=.47,
                             fill_color=WHITE,fill_opacity=1,stroke_width=0),
            Circle(radius=.66,fill_color=WHITE,fill_opacity=1,stroke_width=0).shift(UP*.35+LEFT*.5),
            Circle(radius=.80,fill_color=WHITE,fill_opacity=1,stroke_width=0).shift(UP*.52+RIGHT*.24),
        )
        return VGroup(fill, text("CLOUD",size=34,height=.5,color=PURPLE).move_to(fill)).move_to(at(x,y))

    def gpu(self):
        card=RoundedRectangle(width=5.9,height=2.5,corner_radius=.18,
            color=DARK,stroke_width=4,fill_color=PURPLE,fill_opacity=1)
        fans=VGroup()
        for x in (-1.75,0,1.75):
            rotor=VGroup(Circle(radius=.73,fill_color=DARK,fill_opacity=1,stroke_color=WHITE,stroke_width=2),
                *[Line(ORIGIN,.54*np.array([np.cos(a),np.sin(a),0]), color=LAVENDER,stroke_width=8)
                  for a in np.linspace(0,TAU,7,endpoint=False)],
                Circle(radius=.19,fill_color=PINK,fill_opacity=1,stroke_width=0))
            fans.add(rotor.shift(RIGHT*x))
        # Connector is deliberately schematic; not a named product render.
        pins=Rectangle(width=2.1,height=.24,stroke_width=0,fill_color=PURPLE,fill_opacity=1).move_to(DOWN*1.37)
        return VGroup(card,fans,pins).move_to(at(0,.8))

    def opening(self, segment, episode):
        top = headline("AI CODING", y=5.25,size=105,height=1.25,color=PURPLE)
        question = headline("WITHOUT\nTHE CLOUD?", y=3.63,size=87,height=1.75)
        zeno = sprite(3.65, .25,-.2)
        halo = Circle(radius=2.0,color=PINK,stroke_width=5).move_to(zeno)
        badge = pill("OFFLINE?",color=PINK,ink=DARK).move_to(at(0,-3.0))
        self.add(top,question)
        self.phase(.37, FadeIn(zeno,scale=.77),Create(halo))
        self.phase(.7,GrowFromCenter(badge),zeno.animate.shift(UP*.1))
        self.phase(1,Indicate(badge,color=PURPLE),FadeIn(caption(segment["caption"])))

    def reveal(self,segment,episode):
        brand = pill("META",color=DARK).move_to(at(0,5.6))
        title=headline("MUSE GLIMMER\n1.5",y=3.82,size=106,height=2.1,color=PURPLE)
        number=headline("30B",y=1.17,size=165,height=2.0,color=PURPLE)
        subtitle=headline("PARAMETERS",y=-.06,size=42,height=.58)
        zeno=sprite(2.95,0,-2.55)
        self.phase(.23,FadeIn(brand),GrowFromCenter(title))
        self.phase(.58,GrowFromCenter(number),FadeIn(subtitle))
        self.phase(.82,FadeIn(zeno,shift=UP*.25))
        self.phase(1,FadeIn(caption(segment["caption"])),Indicate(number,color=PINK,scale_factor=1.025))

    def agent(self,segment,episode):
        title=self.header("MORE THAN\nCHAT")
        labels=["PLAN THE TASK","WRITE + DEBUG","CALL TOOLS"]
        cards=[pill(a,color=PURPLE if i!=1 else PINK,ink=WHITE if i!=1 else DARK)
               .move_to(at(0,2.6-i*1.45)) for i,a in enumerate(labels)]
        arrows=VGroup(*[Arrow(cards[i].get_bottom(),cards[i+1].get_top(),buff=.10,
                       stroke_width=4,color=PURPLE) for i in range(2)])
        zeno=sprite(2.55,0,-2.75)
        self.phase(.24,FadeIn(title),FadeIn(cards[0],shift=RIGHT*.45))
        self.phase(.50,Create(arrows[0]),FadeIn(cards[1],shift=LEFT*.45))
        self.phase(.76,Create(arrows[1]),FadeIn(cards[2]),FadeIn(zeno))
        self.phase(1,FadeIn(caption(segment["caption"])))

    def local(self,segment,episode):
        title=self.header("LOCAL\nFIRST")
        laptop=self.laptop(0,.1,5.25)
        cloud=self.cloud(0,2.95)
        path=DashedLine(cloud.get_bottom(),laptop.get_top(),color=PURPLE,stroke_width=4)
        cross=VGroup(Line(LEFT*.31+UP*.31,RIGHT*.31+DOWN*.31,color=PINK,stroke_width=10),
                     Line(RIGHT*.31+UP*.31,LEFT*.31+DOWN*.31,color=PINK,stroke_width=10)).move_to(cloud)
        zeno=sprite(2.15,-2.1,-2.7)
        local=pill("ON DEVICE",color=PINK,ink=DARK).move_to(at(.9,-2.52))
        self.phase(.25,FadeIn(title),FadeIn(cloud),FadeIn(laptop,scale=.9))
        self.phase(.53,Create(path))
        self.phase(.79,FadeOut(path),cloud.animate.set_opacity(.55),Create(cross),GrowFromCenter(local))
        self.phase(1,FadeIn(zeno),FadeIn(caption(segment["caption"])))

    def hardware(self,segment,episode):
        title=self.header("CHECK YOUR\nHARDWARE")
        gpu=self.gpu()
        precision=pill("4-BIT MODELS",color=DARK).move_to(at(0,2.8))
        metric=headline("24 GB GPU",y=-.93,size=89,height=1.0,color=PURPLE).next_to(gpu,DOWN,buff=.22)
        units=headline("32 GB COMPATIBLE MAC",y=-2.12,size=52,height=.92,color=DARK)
        zeno=sprite(1.75,0,-3.55)
        self.phase(.26,FadeIn(title),FadeIn(precision))
        self.phase(.53,FadeIn(gpu,shift=UP*.3),GrowFromCenter(metric))
        self.phase(.79,FadeIn(units),FadeIn(zeno))
        self.phase(1,FadeIn(caption(segment["caption"])))

    def open_weights(self,segment,episode):
        title=self.header("OPEN\nWEIGHTS")
        # Plain text instead of third-party logo lookalikes.
        box=RoundedRectangle(width=5.7,height=2.1,corner_radius=.19,
                             color=PURPLE,stroke_width=3,fill_color=WHITE,fill_opacity=1).move_to(at(0,1.82))
        hf=text("HUGGING FACE",size=48,height=.7).move_to(box.get_center()+UP*.35)
        license=text("APACHE 2.0",size=44,color=PURPLE,height=.66).move_to(box.get_center()+DOWN*.38)
        arrow=Arrow(at(0,.55),at(0,-.28),color=PURPLE,stroke_width=5)
        app=self.laptop(0,-1.28,3.55)
        zeno=sprite(2.0,-2.13,-3.25)
        local=pill("BUILD LOCALLY",color=PINK,ink=DARK).scale(.85).move_to(at(.92,-3.12))
        self.phase(.27,FadeIn(title),Create(box),FadeIn(hf))
        self.phase(.52,FadeIn(license))
        self.phase(.81,Create(arrow),FadeIn(app,shift=DOWN*.25),GrowFromCenter(local))
        self.phase(1,FadeIn(zeno),FadeIn(caption(segment["caption"])))

    def subscribe_outro(self,segment,episode):
        title=self.header("DAILY TECH\nNEWS")
        zeno=sprite(4,0,.55)
        halo=Circle(radius=2.2,color=PINK,stroke_width=5).move_to(zeno)
        zeno.set_z_index(2)
        subscribe=pill("SUBSCRIBE",color=PINK,ink=DARK).scale(1.22).move_to(at(0,-2.4))
        brand=headline("LEARN WITH OBSCURE",y=-3.5,size=42,height=.8)
        signoff=headline("STAY CURIOUS, CODE CREW!",y=-4.8,size=32,height=.65,color=PURPLE)
        self.phase(.25,FadeIn(title),Create(halo),FadeIn(zeno,scale=.8))
        self.phase(.60,GrowFromCenter(subscribe),FadeIn(brand))
        self.phase(1,Indicate(subscribe,color=PURPLE),FadeIn(signoff),zeno.animate.shift(UP*.1))
