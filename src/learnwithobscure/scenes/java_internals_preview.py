"""How Java Actually Works — first reviewable chapter (16:9, 2026).

Preserves original Obscure and Zeno art. Preview silently with
LWO_DISABLE_VOICEOVER=1, or render with prepared Achird/Leda narration.
Audio is never generated implicitly during a video render.
"""
import hashlib
import os
import wave
from pathlib import Path
from math import ceil

from manim import *
from manimpango import list_fonts

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / "assets" / "characters"
AUDIO = ROOT / "media" / "audio_files" / "java_internals_preview"
BG, DARK = "#E6D9F2", "#352044"
PURPLE, LAVENDER, PINK, WHITE = "#7B3FA1", "#A987C5", "#FF75AC", "#FFFFFF"
FONTS = {x.casefold(): x for x in list_fonts()}
FONT = next((FONTS[n.casefold()] for n in
             ("Poppins", "Montserrat", "Inter", "Segoe UI", "Lato",
              "DejaVu Sans", "Arial", "Liberation Sans", "Noto Sans")
             if n.casefold() in FONTS), "sans-serif")
CODE_FONT = next((FONTS[n.casefold()] for n in
                  ("Consolas", "Cascadia Code", "DejaVu Sans Mono", "Courier New")
                  if n.casefold() in FONTS), FONT)
VOICES = {"student": "Achird", "robot": "Leda"}

# Each line is a separate clip, so visuals can be revised without re-recording
# unrelated dialogue. Speech is not identical to the shorter caption.
CUES = [
 ("hook-01", "student", "Okay, Java program finished. Let's press Run!",
  "Obscure: Let's press Run."),
 ("hook-02", "student", "There it is! Hello, World. Easy!",
  "Obscure: Hello, World!"),
 ("hook-03", "robot", "Quick question, Obscure. Does your computer's CPU actually understand Java?",
  "Zeno Sensei: Does the CPU understand Java?"),
 ("hook-04", "student", "Well, my code just ran. So, yes?",
  "Obscure: It ran... so yes?"),
 ("hook-05", "robot", "Not quite! The CPU executes machine instructions. It doesn't directly read Java source code.",
  "Zeno Sensei: CPUs execute machine instructions."),
 ("hook-06", "student", "Then how did a line of Java become something the processor could execute?",
  "Obscure: How does Java reach the CPU?"),
 ("hook-07", "robot", "Let's follow that one program, from the code editor to the machinery underneath.",
  "Zeno Sensei: Follow the code!"),
 ("compile-01", "student", "We start with HelloWorld dot Java, right?",
  "Obscure: Our source is HelloWorld.java."),
 ("compile-02", "robot", "Exactly. The Java compiler, javac, translates that source file into a class file containing JVM bytecode.",
  "Zeno Sensei: javac produces .class bytecode."),
 ("compile-03", "student", "So the class file is machine code the CPU can run?",
  "Obscure: Is bytecode CPU machine code?"),
 ("compile-04", "robot", "No. Bytecode is for the Java Virtual Machine. A compatible JVM loads it and executes it, using techniques such as interpretation and just-in-time compilation.",
  "Zeno Sensei: Bytecode runs through the JVM."),
 ("compile-05", "student", "So there's another world between the code I write and the CPU!",
  "Obscure: There's a whole world in between!"),
 ("compile-06", "robot", "There is. Next stop: inside the JVM. That's where the journey gets really interesting!",
  "Zeno Sensei: Next stop — the JVM!"),
]
CUE_MAP = {cue[0]: cue for cue in CUES}
assert len(CUE_MAP) == len(CUES), "Dialogue cue IDs must be unique."


def clip_path(cue):
    cue_id, speaker, speech, _ = cue
    # Preserve recordings when only a caption or visual changes.
    from learnwithobscure.scenes.ai_universe_audio import MODEL
    token = hashlib.sha256((MODEL + ":" + VOICES[speaker] + ":" + speech)
                           .encode("utf-8")).hexdigest()[:18]
    return AUDIO / (cue_id + "_" + token + ".wav")


def audio_duration(path):
    with wave.open(str(path), "rb") as wav:
        if not wav.getnframes() or not wav.getframerate():
            raise ValueError("Empty WAV: " + str(path))
        return wav.getnframes() / wav.getframerate()


def label(value, size=32, color=DARK, width=None, height=None, bold=True,
          font=None):
    mob = Text(value, font=font or FONT, font_size=size, color=color,
               weight="BOLD" if bold else "NORMAL", line_spacing=1.0)
    if width and mob.width > width:
        mob.scale_to_fit_width(width)
    if height and mob.height > height:
        mob.scale_to_fit_height(height)
    return mob


def panel(width, height, fill=WHITE, stroke=PURPLE):
    return RoundedRectangle(width=width, height=height, corner_radius=.22,
                            stroke_color=stroke, stroke_width=2.5,
                            fill_color=fill, fill_opacity=.98)


def mascot(name, height, x, y):
    original = ASSETS / ("student_chibi.png" if name == "student"
                         else "robot_mentor.png")
    if not original.is_file():
        raise FileNotFoundError("Original character asset missing: " + str(original))
    image = ImageMobject(str(original))
    image.scale_to_fit_height(height)
    image.move_to(RIGHT*x + UP*y)
    return image


class JavaInternalsPreview(Scene):
    """First two chapter beats: pressing Run and the compiler/bytecode reveal."""

    def construct(self):
        self.camera.background_color = BG
        self.current_caption = None
        self.opening()
        self.compiler()

    def caption_for(self, cue):
        _, speaker, _, short = cue
        shape = panel(10.65, .93, fill=WHITE, stroke=PINK if speaker == "student" else PURPLE)
        shape.move_to(DOWN*3.30)
        speaker_name = "OBSCURE" if speaker == "student" else "ZENO SENSEI"
        name = label(speaker_name, 19, PINK if speaker == "student" else PURPLE,
                     width=2.0, height=.28).move_to(shape.get_left()+RIGHT*1.18)
        message = label(short.split(": ", 1)[-1], 25, width=7.75,
                        height=.52, bold=False).move_to(shape.get_center()+RIGHT*.72)
        return VGroup(shape, name, message)

    def say(self, cue_id, *animations):
        cue = CUE_MAP[cue_id]
        new_caption = self.caption_for(cue)
        visuals = list(animations)
        if self.current_caption is not None:
            visuals.append(ReplacementTransform(self.current_caption, new_caption))
        else:
            visuals.append(FadeIn(new_caption, shift=UP*.13))
        self.current_caption = new_caption
        silent = os.getenv("LWO_DISABLE_VOICEOVER") == "1"
        if silent:
            words = len(cue[2].split())
            total = max(2.4, words/2.3 + .45)
        else:
            wav = clip_path(cue)
            if not wav.is_file():
                raise FileNotFoundError(
                    "Narration missing: " + wav.name +
                    ". Run: uv run --env-file .env python scripts/prepare_java_internals_audio.py"
                )
            total = audio_duration(wav) + .22
            self.add_sound(str(wav))
        start = self.time
        if visuals:
            self.play(*visuals, run_time=min(.72, total*.3))
        remainder = total - (self.time-start)
        if remainder > 0:
            self.wait(ceil(remainder * config.frame_rate)/config.frame_rate)

    def clear_stage(self):
        old = list(self.mobjects)
        if old:
            self.play(*(FadeOut(x) for x in old), run_time=.48)
            self.clear()
        self.current_caption = None

    def opening(self):
        eyebrow = label("LEARN WITH OBSCURE  /  TECH EXPLAINED", 22, color=PURPLE)
        eyebrow.to_edge(UP, buff=.22)
        heading = label("YOU CLICKED RUN... WHAT HAPPENS NEXT?", 39,
                        color=PURPLE, width=12.8, height=.75)
        heading.move_to(UP*2.90)

        editor = panel(9.25, 3.05)
        editor.move_to(UP*.58)
        filename = label("HelloWorld.java", 21, color=PURPLE)
        filename.move_to(editor.get_top()+DOWN*.28+LEFT*3.10)
        source = (
            'public class HelloWorld {\n'
            '    public static void main(String[] args) {\n'
            '        System.out.println("Hello, World!");\n'
            '    }\n'
            '}'
        )
        code = label(source, 26, width=8.65, height=2.3, bold=False,
                     font=CODE_FONT).move_to(editor.get_center()+DOWN*.24)
        run_shape = panel(1.15,.52,fill=PINK,stroke=PINK)
        run_label = label("RUN",20,color=DARK,width=.82,height=.3)
        run = VGroup(run_shape,run_label.move_to(run_shape))
        run.move_to(editor.get_top()+DOWN*.27+RIGHT*3.65)

        obscure = mascot("student",2.28,-5.55,-1.47)
        zeno = mascot("robot",2.3,5.48,-1.48)
        console_bg = panel(9.25,.76,fill="#30223D",stroke=LAVENDER)
        console_bg.move_to(DOWN*1.55)
        output = label("Hello, World!",27,color=WHITE,bold=False).move_to(console_bg)
        console = VGroup(console_bg,output)

        self.say("hook-01",FadeIn(eyebrow),FadeIn(heading),
                 FadeIn(editor),FadeIn(filename),FadeIn(code),FadeIn(run),
                 FadeIn(obscure),FadeIn(zeno))
        self.say("hook-02",Indicate(run,color=PURPLE,scale_factor=1.12),
                 FadeIn(console,shift=UP*.1))
        self.say("hook-03",Indicate(zeno,color=PINK,scale_factor=1.05))
        self.say("hook-04",Indicate(obscure,color=PINK,scale_factor=1.05))
        question = label("CPU  ≠  JAVA SOURCE",34,color=PURPLE,width=7.9,height=.68)
        question.move_to(UP*.08)
        self.say("hook-05",FadeOut(code),FadeOut(filename),FadeIn(question))
        self.say("hook-06",Indicate(question,color=PINK))
        self.say("hook-07",Circumscribe(editor,color=PINK,run_time=.65))
        self.clear_stage()

    def compiler(self):
        heading = label("STEP 1  /  SOURCE TO BYTECODE",43,
                        color=PURPLE,width=12.8,height=.68).move_to(UP*2.89)
        sub = label("The compiler is the first translator.",27,
                    color=DARK,bold=False).move_to(UP*2.25)

        source_box = panel(3.55,1.65)
        source_box.move_to(LEFT*4.6+UP*.65)
        source_name = label("HelloWorld.java",26,color=PURPLE,width=3.2)
        source_name.move_to(source_box)
        source_group = VGroup(source_box,source_name)

        javac_box = panel(2.55,1.65,fill=PINK)
        javac_box.move_to(UP*.65)
        javac_name = label("javac",36,width=2.2,color=DARK)
        javac_name.move_to(javac_box)
        javac_group = VGroup(javac_box,javac_name)

        byte_box = panel(3.6,1.65)
        byte_box.move_to(RIGHT*4.6+UP*.65)
        byte_name = label("HelloWorld.class",25,color=PURPLE,width=3.4)
        byte_name.move_to(byte_box)
        byte_group = VGroup(byte_box,byte_name)

        a = Arrow(source_box.get_right(),javac_box.get_left(),buff=.18,
                  stroke_width=5,color=PURPLE)
        b = Arrow(javac_box.get_right(),byte_box.get_left(),buff=.18,
                  stroke_width=5,color=PURPLE)
        obscure = mascot("student",2.0,-5.55,-1.72)
        zeno = mascot("robot",2.0,5.58,-1.72)

        self.say("compile-01",FadeIn(heading),FadeIn(sub),
                 FadeIn(source_group),FadeIn(obscure),FadeIn(zeno))
        self.say("compile-02",GrowArrow(a),FadeIn(javac_group),
                 GrowArrow(b),FadeIn(byte_group))
        self.say("compile-03",Indicate(byte_group,color=PINK))
        byte_panel = panel(7.7,1.40,fill=WHITE)
        byte_panel.move_to(DOWN*1.66)
        bytes_txt = label("getstatic  •  ldc  •  invokevirtual  •  return",21,
                          color=DARK,width=7.25,height=.45,bold=False)
        bytes_txt.move_to(byte_panel)
        byte_visual = VGroup(byte_panel,bytes_txt)
        self.say("compile-04",FadeIn(byte_visual,shift=UP*.12))
        self.say("compile-05",Indicate(byte_visual,color=PINK))
        # One question answered; tease the next section without pretending we
        # have already animated class loading, JIT or CPU execution.
        future = label("NEXT  →  INSIDE THE JVM",40,
                       color=PURPLE,width=8.5,height=.75)
        future.move_to(DOWN*1.62)
        self.say("compile-06",FadeOut(byte_visual),FadeIn(future))
        self.wait(.5)
