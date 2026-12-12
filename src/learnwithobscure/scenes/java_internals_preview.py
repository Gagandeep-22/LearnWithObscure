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
 ("hook-01","student","Okay, Java program finished. Let's press Run!","Obscure: Let's press Run."),
 ("hook-02","student","There it is! Hello, World. Easy!","Obscure: Hello, World!"),
 ("hook-03","robot","Quick question, Obscure. Does your computer's CPU actually understand Java?","Zeno Sensei: Does the CPU understand Java?"),
 ("hook-04","student","Well, my code just ran. So, yes?","Obscure: It ran... so yes?"),
 ("hook-05","robot","Not quite! The CPU executes machine instructions. It doesn't directly read Java source code.","Zeno Sensei: CPUs execute machine instructions."),
 ("hook-06","student","Then how did a line of Java become something the processor could execute?","Obscure: How does Java reach the CPU?"),
 ("hook-06a","robot","Good question! For this example, Java C compiles the Java source into bytecode. Then the Java Virtual Machine loads and executes it. Let's explore each step.","Zeno Sensei: Source, compiler, bytecode, JVM."),
 ("hook-07","robot","First stop: the compiler. Let's see exactly what it creates.","Zeno Sensei: First stop: javac."),
 ("compile-01","student","We start with HelloWorld dot Java, right?","Obscure: Our source is HelloWorld.java."),
 ("compile-02","robot","Exactly. We run Java C on the Java source file. It produces a class file containing Java Virtual Machine bytecode.","Zeno Sensei: javac produces a .class file."),
 ("compile-02a","robot","But compilation isn't a simple word replacement. The compiler parses your code and checks rules such as syntax, types, and method calls.","Zeno Sensei: Parse and check the source."),
 ("compile-02b","student","So if I pass the wrong type to a method, Java C can stop with a compilation error?","Obscure: Type mistakes can stop compilation?"),
 ("compile-02c","robot","Exactly! When compilation succeeds, HelloWorld dot class contains class information, constants, and bytecode instructions for methods. Not the original Java text.","Zeno Sensei: The class file stores JVM bytecode."),
 ("compile-03","student","So is that class file machine code my AMD or Intel processor can execute directly?","Obscure: Can a CPU execute a .class file?"),
 ("compile-04","robot","No. Those instructions are for the Java Virtual Machine, not a specific processor. The JVM runs them, for example by interpreting bytecode or compiling code just in time.","Zeno Sensei: Bytecode targets the JVM, not the CPU."),
 ("compile-04a","student","Can we actually see the instructions the compiler generated?","Obscure: Can we see those instructions?"),
 ("compile-04b","robot","Yes! The JDK tool javap, with its dash c option, displays a readable disassembly of the bytecode from a class file.","Zeno Sensei: javap -c shows bytecode."),
 ("compile-04c","robot","First, getstatic retrieves the System dot out field, the output stream we'll print to.","getstatic: obtain System.out"),
 ("compile-04d","robot","Next, ldc loads the Hello, World string constant onto the JVM's operand stack.","ldc: load the string constant"),
 ("compile-04e","robot","Then invokevirtual calls println on that output stream and passes it the string.","invokevirtual: call println"),
 ("compile-04f","robot","Finally, return ends the main method. Our one Java statement became multiple JVM instructions!","return: finish main"),
 ("compile-05","student","Now I get it! The compiler checked my code and produced bytecode. The JVM, not Java C, actually runs that bytecode.","Obscure: Compilation is not execution!"),
 ("compile-06","robot","Exactly. Next, we'll go inside the JVM and see how those bytecode instructions get executed.","Zeno Sensei: Next stop: inside the JVM!"),
]


# Continue with a self-contained third chapter. Previous dialogue stays unchanged,
# and its generated WAV files remain reusable.
CUES.extend([
 ("jvm-01","student","Okay, we have HelloWorld dot class. Does the JVM run it immediately?","Obscure: Does the JVM run it right away?"),
 ("jvm-02","robot","Not immediately. A class loader locates the class bytes and defines the class inside the JVM. Now the runtime can work with its metadata and bytecode.","Zeno Sensei: A class loader defines the class."),
 ("jvm-03","student","Does that mean it loads every class in the whole application before starting?","Obscure: Does it load every class?"),
 ("jvm-04","robot","Not necessarily. Other classes can be loaded when they're needed, including during verification or while the program is running.","Zeno Sensei: Classes can be loaded on demand."),
 ("jvm-05","robot","After loading comes linking. One part is verification. The JVM checks whether the bytecode obeys its rules, including valid types and correct use of its operand stack.","Zeno Sensei: Verification checks bytecode rules."),
 ("jvm-06","student","Wait. Didn't Java C already check my types when I compiled the source?","Obscure: Didn't javac check types?"),
 ("jvm-07","robot","It did check the Java source. But the JVM might receive class files compiled elsewhere. Bytecode verification is a separate check, and it doesn't guarantee the program has no logical bugs.","Zeno Sensei: Source checks and bytecode checks differ."),
 ("jvm-08","robot","Linking also includes preparation. For an ordinary static integer field, preparation gives it the default value, zero, before its Java initializer runs.","Zeno Sensei: Preparation sets default values."),
 ("jvm-09","student","So, suppose a class declares static int lives equals three. Why would lives start at zero?","Obscure: Why zero before three?"),
 ("jvm-10","robot","In this separate example, preparation gives lives zero. Later, when that class initializes, its field initializer assigns three. Our HelloWorld class doesn't declare this field.","Zeno Sensei: Preparation: 0. Initialization: 3."),
 ("jvm-11","student","And method calls refer to other classes. When does the JVM figure out what those references mean?","Obscure: When are references resolved?"),
 ("jvm-12","robot","That's resolution. The JVM can turn symbolic names into runtime references as they're needed. Some references may be resolved lazily, so this isn't always one strict step before initialization.","Zeno Sensei: Resolution can happen later."),
 ("jvm-13","student","Got it. For our program, the JVM loads, links, and initializes the entry class before calling main?","Obscure: Then main can begin?"),
 ("jvm-14","robot","Exactly! Once the entry class is ready, main begins. Next we'll follow those bytecode instructions through interpretation and just-in-time compilation.","Zeno Sensei: Next, the execution engine!"),
])



# Fourth chapter: JVM execution; previous dialogue and WAV cache stay unchanged.
CUES.extend([
 ("exec-01","student","We're inside the JVM. Does main send bytecode straight to the processor?","Obscure: Does the CPU run bytecode?"),
 ("exec-02","robot","No. The JVM can interpret bytecode. The interpreter processes those JVM instructions, while the processor executes the interpreter's native machine code.","Zeno Sensei: The interpreter handles bytecode."),
 ("exec-03","robot","A program counter keeps track of the next instruction. The operand stack holds temporary values that the instructions use.","Zeno Sensei: Program counter and operand stack."),
 ("exec-04","student","So it can follow getstatic, ldc, invokevirtual, and return, one instruction at a time?","Obscure: It follows each bytecode instruction!"),
 ("exec-05","robot","Exactly. But when code runs frequently, a JVM such as HotSpot may compile it into native machine code for the current processor.","Zeno Sensei: Hot code may be JIT-compiled."),
 ("exec-06","student","Hang on. Isn't that the same compiler as Java C?","Obscure: JIT and javac are different?"),
 ("exec-07","robot","They're different stages. Java C produces portable bytecode before execution. Just in time compilation produces native machine code during runtime.","Zeno Sensei: javac first; JIT during runtime."),
 ("exec-08","robot","HotSpot can use several execution strategies. The interpreter starts quickly, running bytecode while the JVM observes which methods are used often.","Interpreter: quick startup and profiling."),
 ("exec-08a","robot","C1 stands for the client compiler. It can compile often-used methods into native instructions relatively quickly, while collecting information for later optimizations.","C1: fast JIT compilation and profiling."),
 ("exec-08b","robot","C2 is the server compiler, also called the optimizing compiler. It can spend more compilation time creating highly optimized native code for really hot methods.","C2: more aggressive optimization."),
 ("exec-08c","robot","These are possible paths, not a mandatory Interpreter, C1, C2 sequence. The JVM chooses based on its configuration and what the program is doing.","Possible tiers, not a fixed sequence."),
 ("exec-09","student","So every Java method gets optimized immediately?","Obscure: Everything is optimized instantly?"),
 ("exec-10","robot","Not necessarily. Compiling takes time, not every method benefits, and frequently used code may warm up before more optimization happens.","Zeno Sensei: Optimization takes time."),
 ("exec-11","robot","For example, C2 might optimize a call assuming it keeps seeing the same kind of object. If a different object type appears, that assumption may fail.","When an optimization assumption changes."),
 ("exec-11a","robot","HotSpot can then deoptimize, leaving the specialized native code and resuming along a safer path, such as the interpreter or a less optimized version.","Deoptimization: fall back safely."),
 ("exec-12","student","Then who finally executes those native instructions?","Obscure: Who runs the machine code?"),
 ("exec-13","robot","The CPU does. The JVM provides the execution environment and calls on operating system services for things such as input, output, and scheduling.","Zeno Sensei: Native instructions reach the CPU."),
 ("exec-14","student","So interpretation and JIT compiled execution both ultimately use the CPU?","Obscure: Both paths use the CPU?"),
 ("exec-15","robot","Exactly. The interpreter is native software executed by the CPU, and JIT generated code is native as well. The JVM coordinates both approaches.","Zeno Sensei: Both paths execute on hardware."),
 ("exec-16","robot","Next, we'll see why the same class file can run on different computers, provided a compatible Java runtime is available.","Zeno Sensei: Next, Java portability!"),
])

from learnwithobscure.scenes.java_internals_extras import EXTRA_CUES, play_extra_chapters
CUES.extend(EXTRA_CUES)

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




def framed_label(value, width, height, fill=WHITE, stroke=PURPLE,
                 size=22, ink=PURPLE):
    shell = panel(width, height, fill=fill, stroke=stroke)
    words = label(value, size, color=ink, width=width-.32,
                  height=height-.20)
    words.move_to(shell)
    return VGroup(shell, words)

def progress_strip(active):
    """Compact channel-colored journey, safely above the fixed caption zone."""
    steps = ("SOURCE", "JAVAC", "BYTECODE", "JVM", "EXECUTION")
    tiles = VGroup()
    for index, step in enumerate(steps):
        if index == active:
            fill, edge, ink = PURPLE, PURPLE, WHITE
        elif index < active:
            fill, edge, ink = "#D6B4E8", LAVENDER, DARK
        else:
            fill, edge, ink = WHITE, LAVENDER, "#806A8D"
        shell = RoundedRectangle(width=1.57, height=.43, corner_radius=.11,
                                 stroke_width=2, stroke_color=edge,
                                 fill_color=fill, fill_opacity=1)
        name = label(step, 16, color=ink, width=1.40, height=.27)
        name.move_to(shell)
        tiles.add(VGroup(shell, name))
    tiles.arrange(RIGHT, buff=.13).move_to(DOWN*2.47)
    return tiles.set_z_index(12)


def file_diagram(name, subtitle, x, kind):
    """Source and class files look different, rather than only being labels."""
    shell = panel(3.39, 1.70)
    sheet = RoundedRectangle(width=.72, height=.89, corner_radius=.085,
                             stroke_color=PURPLE, stroke_width=2,
                             fill_color="#F8E8FC", fill_opacity=1)
    sheet.move_to(shell.get_center()+LEFT*1.13+UP*.13)
    mark = label("{ }" if kind == "java" else "01",
                 23, color=PURPLE, width=.60, height=.38)
    mark.move_to(sheet)
    top = label(name, 24, color=PURPLE, width=2.17, height=.43)
    top.move_to(shell.get_center()+RIGHT*.35+UP*.23)
    bottom = label(subtitle, 18, color=DARK, width=2.30, height=.37, bold=False)
    bottom.move_to(shell.get_center()+RIGHT*.28+DOWN*.38)
    return VGroup(shell, sheet, mark, top, bottom).move_to(RIGHT*x+UP*.66)


def checklist_tile(caption):
    shell = panel(1.94, .76, fill=WHITE)
    circle = Circle(radius=.12, color=PURPLE, stroke_width=2)
    circle.move_to(shell.get_left()+RIGHT*.30)
    tick = VMobject(stroke_color=PINK, stroke_width=3.5)
    tick.set_points_as_corners([LEFT*.09+DOWN*.01, DOWN*.10, RIGHT*.14+UP*.12])
    tick.move_to(circle.get_center())
    name = label(caption, 19, color=PURPLE, width=1.38, height=.38)
    name.move_to(shell.get_center()+RIGHT*.20)
    return VGroup(shell, circle, tick, name)


def bytecode_stack(items=(), result=""):
    """Visual state of JVM operand stack after the highlighted instruction.

    Items are listed from top-of-stack to bottom-of-stack.
    """
    shell = panel(3.46, 3.15, fill=WHITE)
    head = label("OPERAND STACK", 24, color=PURPLE,
                 width=3.12, height=.43).move_to(shell.get_top()+DOWN*.38)
    elements = VGroup()
    if items:
        for value in items:
            slot = panel(3.03, .53, fill="#F4E5FC", stroke=LAVENDER)
            token = label(value, 20, color=DARK, width=2.76,
                          height=.36, bold=False).move_to(slot)
            elements.add(VGroup(slot, token))
        elements.arrange(DOWN, buff=.15).move_to(UP*.10)
    else:
        empty = label("stack empty", 24, color="#806A8D",
                      width=2.65, height=.42, bold=False)
        empty.move_to(UP*.13)
        elements.add(empty)
    foot = label(result, 21, color=PURPLE,
                 width=3.09, height=.40).move_to(shell.get_bottom()+UP*.47)
    view = VGroup(shell, head, elements, foot)
    return view.move_to(RIGHT*3.65+UP*.43)


def station_icon(kind):
    """Tiny meaningful pictograms, drawn in Manim (no new image assets)."""
    if kind == "loader":
        return VGroup(
            RoundedRectangle(width=.52,height=.44,corner_radius=.07,
                             stroke_color=PURPLE,stroke_width=2),
            Line(LEFT*.12,RIGHT*.12,color=PINK,stroke_width=4))
    if kind == "verify":
        shield = Polygon(LEFT*.25+UP*.23, RIGHT*.25+UP*.23,
                         RIGHT*.20+DOWN*.12, DOWN*.30,
                         LEFT*.20+DOWN*.12, color=PURPLE, stroke_width=2)
        tick = VMobject(stroke_color=PINK,stroke_width=3)
        tick.set_points_as_corners([LEFT*.12,DOWN*.08,RIGHT*.13+UP*.10])
        return VGroup(shield,tick)
    if kind == "prepare":
        boxes = VGroup(*[Square(side_length=.22,stroke_color=PURPLE,
                                stroke_width=2,fill_color="#F4E5FC",
                                fill_opacity=1).shift(RIGHT*(i-.5)*.28)
                         for i in (0,1)])
        return boxes
    if kind == "initialize":
        return VGroup(Circle(radius=.21,stroke_width=3,color=PURPLE),
                      Line(ORIGIN,UP*.33,color=PINK,stroke_width=4))
    if kind == "resolution":
        return VGroup(Circle(radius=.17,stroke_color=PURPLE,stroke_width=3).shift(LEFT*.14),
                      Circle(radius=.17,stroke_color=PINK,stroke_width=3).shift(RIGHT*.14))
    return Dot(radius=.13,color=PURPLE)


class JavaInternalsPreview(Scene):
    """Reviewable Java source, bytecode, JVM setup, and execution sequence."""

    def construct(self):
        self.camera.background_color = BG
        self.current_caption = None
        self.progress_hud = None
        self.progress_index = None
        self.opening()
        self.compiler()
        self.jvm_loading()
        self.jvm_execution()
        play_extra_chapters(self)

    def caption_for(self, cue):
        _, speaker, _, short = cue
        # Character color coding: Obscure is purple; Zeno Sensei is pink.
        shape = panel(10.65, .93, fill=WHITE, stroke=PURPLE if speaker == "student" else PINK)
        shape.move_to(DOWN*3.30)
        speaker_name = "OBSCURE" if speaker == "student" else "ZENO SENSEI"
        name = label(speaker_name, 19, PURPLE if speaker == "student" else PINK,
                     width=2.0, height=.28).move_to(shape.get_left()+RIGHT*1.18)
        message = label(short.split(": ", 1)[-1], 25, width=7.75,
                        height=.52, bold=False).move_to(shape.get_center()+RIGHT*.72)
        return VGroup(shape, name, message).set_z_index(22)

    def say(self, cue_id, *animations, animation_seconds=None,
            timed_beats=None):
        cue = CUE_MAP[cue_id]
        new_caption = self.caption_for(cue)
        visuals = list(animations)
        if cue_id.startswith("hook-"):
            step = 0
        elif cue_id.startswith("jvm-"):
            step = 3
        elif cue_id.startswith(("exec-", "extra-")):
            step = 4
        elif cue_id in ("compile-04b","compile-04c","compile-04d",
                        "compile-04e","compile-04f","compile-05","compile-06"):
            step = 2
        else:
            step = 1
        if self.progress_hud is None:
            self.progress_hud = progress_strip(step)
            visuals.append(FadeIn(self.progress_hud))
            self.progress_index = step
        elif step != self.progress_index:
            next_hud = progress_strip(step)
            visuals.append(ReplacementTransform(self.progress_hud,next_hud))
            self.progress_hud = next_hud
            self.progress_index = step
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
            planned = .72 if animation_seconds is None else animation_seconds
            self.play(*visuals, run_time=min(planned, max(.2, total-.14)))
        # Schedule later transitions as separate Scene.play calls. Manim
        # may add later objects too early inside a nested Succession.
        # Fractions are relative to the matching recorded WAV duration.
        for fraction, duration, make_animations in (timed_beats or ()):
            if not 0 <= fraction < 1:
                raise ValueError("A timed beat must start within its cue.")
            until_beat = start + total*fraction - self.time
            if until_beat > 0:
                self.wait(ceil(until_beat*config.frame_rate) /
                          config.frame_rate)
            remaining_for_animation = total - (self.time-start) - .10
            if remaining_for_animation < .15:
                raise ValueError("Cue too short for scheduled animation: " +
                                 cue_id)
            beat_animations = (make_animations() if callable(make_animations)
                               else make_animations)
            self.play(*beat_animations,
                      run_time=min(duration, remaining_for_animation))
        remainder = total - (self.time-start)
        if remainder > 0:
            self.wait(ceil(remainder * config.frame_rate)/config.frame_rate)

    def clear_stage(self):
        old = list(self.mobjects)
        if old:
            self.play(*(FadeOut(x) for x in old), run_time=.48)
            self.clear()
        self.current_caption = None
        self.progress_hud = None
        self.progress_index = None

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
        # Keep the button comfortably inset from the editor's top/right edge.
        # Run belongs to the source-code view, not the later explanation cards.
        run.move_to(editor.get_corner(UR)+LEFT*.96+DOWN*.49)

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
        self.say("hook-05",FadeOut(code),FadeOut(filename),FadeOut(run),
                 FadeIn(question))
        self.say("hook-06",Indicate(question,color=PINK))
        journey=label("SOURCE  →  JAVAC  →  BYTECODE  →  JVM  →  CPU",
                      29,color=PURPLE,width=8.6,height=.66).move_to(question)
        self.say("hook-06a",ReplacementTransform(question,journey))
        self.say("hook-07",Circumscribe(editor,color=PINK,run_time=.65))
        self.clear_stage()

    def compiler(self):
        # SOURCE / JAVAC / BYTECODE: familiar pipeline with *actual* visual
        # evidence of the transformation, not just three static words.
        title = label("STEP 1 / SOURCE TO BYTECODE", 42, color=PURPLE,
                      width=12.8,height=.72).move_to(UP*2.90)
        subtitle = label("What does javac actually do?",27,
                         bold=False).move_to(UP*2.26)
        source = file_diagram("HelloWorld.java","HUMAN-READABLE",-4.55,"java")
        compiler_shell = panel(2.38,1.70,fill="#FCE1ED",stroke=PINK)
        compiler_shell.move_to(UP*.66)
        compiler_name = label("javac",33,color=PURPLE,width=2.0)
        compiler_name.move_to(compiler_shell.get_center()+UP*.18)
        compiler_type = label("COMPILER",19,color=DARK,height=.32)
        compiler_type.move_to(compiler_shell.get_center()+DOWN*.34)
        javac = VGroup(compiler_shell,compiler_name,compiler_type)
        output = file_diagram("HelloWorld.class","JVM BYTECODE",4.55,"class")
        a = Arrow(source.get_right(),javac.get_left(),buff=.13,color=PURPLE,
                  stroke_width=5)
        b = Arrow(javac.get_right(),output.get_left(),buff=.13,color=PURPLE,
                  stroke_width=5)
        packet = Dot(source.get_center(),radius=.12,color=PINK).set_z_index(5)
        travel = VMobject().set_points_as_corners(
            [source.get_center(),javac.get_center(),output.get_center()])
        obscure = mascot("student",1.87,-5.75,-1.57)
        zeno = mascot("robot",1.87,5.75,-1.57)
        self.say("compile-01",FadeIn(title),FadeIn(subtitle),FadeIn(source),
                 FadeIn(obscure),FadeIn(zeno),FadeIn(packet))
        self.say("compile-02",GrowArrow(a),FadeIn(javac),
                 GrowArrow(b),FadeIn(output),MoveAlongPath(packet,travel),
                 animation_seconds=2.20)

        # One readable set of compiler checks, each marked as completed.
        checks = VGroup(*[checklist_tile(name) for name in
                          ("SYNTAX","TYPES","METHODS","EMIT .CLASS")])
        checks.arrange(RIGHT,buff=.12).move_to(DOWN*1.55)
        self.say("compile-02a",LaggedStart(
            *[FadeIn(item,shift=UP*.09) for item in checks],lag_ratio=.25),
            animation_seconds=1.95)
        self.say("compile-02b",Indicate(checks[1],color=PINK),
                 animation_seconds=1.5)

        # Class-file content is structured data + method instructions.
        contents = VGroup(*[
            framed_label(part,2.55,.77,fill="#FAF2FC",size=22)
            for part in ("CLASS INFO","CONSTANT POOL","BYTECODE")
        ]).arrange(RIGHT,buff=.17).move_to(DOWN*1.55)
        self.say("compile-02c",ReplacementTransform(checks,contents),
                 Indicate(output,color=PINK),animation_seconds=1.85)
        self.say("compile-03",Indicate(output,color=PINK),
                 animation_seconds=1.25)
        difference = framed_label("JVM BYTECODE  ≠  NATIVE CPU INSTRUCTIONS",
                                  8.05,.84,fill="#FCE1ED",stroke=PINK,size=24
                                  ).move_to(DOWN*1.55)
        self.say("compile-04",ReplacementTransform(contents,difference),
                 animation_seconds=1.8)
        self.say("compile-04a",Indicate(difference,color=PINK))
        self.clear_stage()

        # Human-readable javap main() disassembly. The diagram on the right
        # now responds to the precise instruction being explained.
        heading = label("DECODING A CLASS FILE",40,color=PURPLE,
                        width=11.5,height=.70).move_to(UP*2.91)
        command = label("javap -c HelloWorld",29,color=DARK,
                        font=CODE_FONT).move_to(UP*2.35)
        terminal = panel(7.14,3.15,fill="#FCF9FE")
        terminal.move_to(LEFT*1.88+UP*.43)
        code_rows = []
        instructions = ("0: getstatic", "3: ldc",
                        "5: invokevirtual", "8: return")
        for i,instruction in enumerate(instructions):
            shell = panel(6.65,.57,fill=WHITE,stroke=LAVENDER)
            content = label(instruction,25,color=PURPLE,font=CODE_FONT,
                            width=6.2,height=.38,bold=False)
            content.move_to(shell.get_left()+RIGHT*2.00)
            row = VGroup(shell,content).move_to(
                LEFT*1.88+UP*(1.42-i*.72))
            code_rows.append(row)
        code_list = VGroup(*code_rows)
        stack = bytecode_stack((),"Before main()")
        highlight = SurroundingRectangle(code_rows[0],color=PINK,
                                         buff=.015,stroke_width=4)
        mascot_left = mascot("student",1.36,-6.05,-1.63)
        mascot_right = mascot("robot",1.36,6.05,-1.63)

        self.say("compile-04b",FadeIn(heading),FadeIn(command),
                 FadeIn(terminal),FadeIn(code_list),FadeIn(stack),
                 FadeIn(mascot_left),FadeIn(mascot_right),
                 animation_seconds=1.8)
        state = bytecode_stack(("System.out",),"Stream on stack")
        self.say("compile-04c",FadeIn(highlight),
                 ReplacementTransform(stack,state),animation_seconds=1.6)
        stack = state
        state = bytecode_stack(('"Hello, World!"',"System.out"),
                               "String on top")
        next_box = SurroundingRectangle(code_rows[1],color=PINK,
                                        buff=.015,stroke_width=4)
        self.say("compile-04d",ReplacementTransform(highlight,next_box),
                 ReplacementTransform(stack,state),animation_seconds=1.6)
        highlight,stack = next_box,state
        state = bytecode_stack((),"Prints: Hello, World!")
        next_box = SurroundingRectangle(code_rows[2],color=PINK,
                                        buff=.015,stroke_width=4)
        self.say("compile-04e",ReplacementTransform(highlight,next_box),
                 ReplacementTransform(stack,state),animation_seconds=1.6)
        highlight,stack = next_box,state
        state = bytecode_stack((),"main() completed")
        next_box = SurroundingRectangle(code_rows[3],color=PINK,
                                        buff=.015,stroke_width=4)
        self.say("compile-04f",ReplacementTransform(highlight,next_box),
                 ReplacementTransform(stack,state),animation_seconds=1.6)
        highlight,stack = next_box,state
        self.say("compile-05",Circumscribe(terminal,color=PINK,
                                          run_time=.65))
        teaser = framed_label("NEXT / INSIDE THE JVM",9.35,.93,
                              fill="#FCE1ED",stroke=PINK,size=31
                              ).move_to(UP*.22)
        self.say("compile-06",FadeOut(code_list),FadeOut(highlight),
                 FadeOut(terminal),FadeOut(stack),FadeOut(command),
                 FadeIn(teaser),animation_seconds=1.45)
        self.wait(.4)

    def jvm_loading(self):
        """JVM phases: illustrated separately; resolution can be lazy."""
        self.clear_stage()

        def title_line(top, sub):
            h = label(top,43,color=PURPLE,width=12.3,height=.70)
            h.move_to(UP*2.91)
            s = label(sub,25,color=DARK,width=11.8,height=.50,bold=False)
            s.move_to(UP*2.28)
            return h,s

        def station(main,detail,x,y=.59,width=3.10,fill=WHITE,icon=""):
            shell = panel(width,1.84,fill=fill)
            name = label(main,26,color=PURPLE,
                         width=width-.28,height=.42)
            name.move_to(shell.get_center()+UP*.19)
            description = label(detail,21,color=DARK,width=width-.28,
                                height=.55,bold=False)
            description.move_to(shell.get_center()+DOWN*.43)
            parts = VGroup(shell,name,description)
            if icon:
                graphic = station_icon(icon).scale(.66)
                graphic.move_to(shell.get_top()+DOWN*.30)
                parts.add(graphic)
            return parts.move_to(RIGHT*x+UP*y)

        # Load: the class file is carried into a loader gate and a defined
        # runtime class is produced. Additional classes can load later.
        h, sub = title_line("STEP 2 / ENTER THE JVM", "Loading comes before execution")
        class_file = station("CLASS FILE","HelloWorld.class",-3.65,icon="loader")
        loader = station("CLASS LOADER","find and define",0,
                         fill="#F8E3F0",icon="loader")
        defined = station("JVM CLASS","metadata + code",3.65,
                          icon="prepare")
        a = Arrow(class_file.get_right(),loader.get_left(),color=PURPLE,
                  buff=.14,stroke_width=4)
        b = Arrow(loader.get_right(),defined.get_left(),color=PURPLE,
                  buff=.14,stroke_width=4)
        token = Dot(class_file.get_center(),radius=.12,color=PINK).set_z_index(5)
        path = VMobject().set_points_as_corners(
            [class_file.get_center(),loader.get_center(),defined.get_center()])
        obscure = mascot("student",1.72,-5.72,-1.59)
        zeno = mascot("robot",1.72,5.72,-1.59)
        self.say("jvm-01",FadeIn(h),FadeIn(sub),FadeIn(class_file),
                 FadeIn(obscure),FadeIn(zeno),FadeIn(token))
        self.say("jvm-02",GrowArrow(a),FadeIn(loader),GrowArrow(b),
                 FadeIn(defined),MoveAlongPath(token,path),
                 animation_seconds=2.1)
        self.say("jvm-03",Indicate(loader,color=PINK))
        extra_classes = VGroup(*[
            framed_label(name,1.54,.62,fill="#F4E5FC",size=19)
            for name in ("String","PrintStream","...")
        ]).arrange(RIGHT,buff=.16).move_to(DOWN*1.70)
        self.say("jvm-04",LaggedStart(
            *[FadeIn(item,shift=UP*.13) for item in extra_classes],
            lag_ratio=.3),animation_seconds=1.7)

        # Link: verification is not a repeat of source compilation.
        self.clear_stage()
        h,sub = title_line("STEP 3 / LINK THE CLASS",
                           "Verification + preparation; resolution may happen later")
        verify = station("VERIFY","bytecode safety rules",-2.45,.63,
                         width=4.30,icon="verify")
        prepare = station("PREPARE","static fields get defaults",2.45,.63,
                          width=4.30,fill="#FCE7F1",icon="prepare")
        obscure = mascot("student",1.70,-5.70,-1.61)
        zeno = mascot("robot",1.70,5.70,-1.61)
        self.say("jvm-05",FadeIn(h),FadeIn(sub),FadeIn(verify),
                 FadeIn(obscure),FadeIn(zeno))
        self.say("jvm-06",Indicate(verify,color=PINK))
        separate_checks = framed_label(
            "javac checks SOURCE  /  JVM checks BYTECODE",
            9.2,.78,fill="#FAF2FC",size=24).move_to(DOWN*1.68)
        self.say("jvm-07",FadeIn(separate_checks,shift=UP*.10))
        self.say("jvm-08",FadeIn(prepare,shift=UP*.10))
        self.say("jvm-09",Indicate(prepare,color=PINK))

        # Visual transformation of ONE illustrative static field.
        # A separate GameStats class prevents misattributing it to HelloWorld.
        self.clear_stage()
        h,sub = title_line("STEP 4 / INITIALIZE",
                           "Separate example: GameStats, not HelloWorld")
        sample_code = VGroup(
            panel(4.40,2.12),
            label("class GameStats {",23,font=CODE_FONT,
                  width=4.05,height=.42,bold=False).move_to(LEFT*2.65+UP*1.05),
            label("static int lives = 3;",22,color=PURPLE,font=CODE_FONT,
                  width=4.05,height=.42,bold=False).move_to(LEFT*2.65+UP*.47),
            label("}",23,font=CODE_FONT,width=4.05,height=.42,
                  bold=False).move_to(LEFT*2.65+DOWN*.08)
        )
        # Note: shell and text all share center x=-2.65 y=.48.
        sample_code[0].move_to(LEFT*2.65+UP*.48)
        # Background behind all value layers: never cover the value transition.
        memory_shell = panel(4.35,2.12,fill="#FAF2FC")
        memory_shell.move_to(RIGHT*2.64+UP*.48).set_z_index(1)
        memory_header = label("STATIC FIELD SLOT",24,color=PURPLE,
                              width=3.97,height=.38)
        memory_header.move_to(memory_shell.get_top()+DOWN*.39).set_z_index(3)
        before = framed_label("lives = 0",3.25,.63,fill=WHITE,
                              size=30).move_to(RIGHT*2.64+UP*.26)
        before.set_z_index(5, family=True)
        after = framed_label("lives = 3",3.25,.63,
                             fill="#FCE1ED",stroke=PINK,
                             size=30).move_to(RIGHT*2.64+UP*.26)
        after.set_z_index(5, family=True)
        before_caption = label("PREPARATION",21,color=PURPLE,
                               height=.40).move_to(RIGHT*2.64+DOWN*.40)
        before_caption.set_z_index(5)
        after_caption = label("INITIALIZATION",21,color=PURPLE,
                              height=.40).move_to(RIGHT*2.64+DOWN*.40)
        after_caption.set_z_index(5)
        arrow = Arrow(sample_code.get_right(),memory_shell.get_left(),
                      buff=.17,stroke_width=5,color=PINK)
        obscure = mascot("student",1.65,-5.80,-1.67)
        zeno = mascot("robot",1.65,5.80,-1.67)
        # The preparation field enters with its panel. Hold zero until Zeno
        # reaches "its field initializer assigns three", then transition.
        # Separate plays avoid premature appearance during a Succession.
        self.say("jvm-10",FadeIn(h),FadeIn(sub),FadeIn(sample_code),
                 FadeIn(memory_shell),FadeIn(memory_header),GrowArrow(arrow),
                 FadeIn(before),FadeIn(before_caption),
                 FadeIn(obscure),FadeIn(zeno),animation_seconds=1.25,
                 timed_beats=[
                     (.60,.78,lambda: [
                         ReplacementTransform(before,after),
                         ReplacementTransform(before_caption,after_caption),
                     ]),
                 ])
        # Explicitly retain the initialized field through the next cue.
        self.add(after,after_caption)
        self.say("jvm-11",Indicate(after,color=PINK))

        # Symbolic reference -> resolved runtime field metadata. The subsequent
        # getstatic instruction reads the value; it is not the resolution itself.
        self.clear_stage()
        h,sub = title_line("WHERE DOES RESOLUTION FIT?",
                           "A symbolic field reference finds a runtime target")
        symbolic = station("SYMBOLIC REF","java/lang/System.out",-2.55,.67,
                           width=4.03,icon="resolution")
        target = station("RESOLVED FIELD","System.out field metadata",2.55,.67,
                         width=4.03,fill="#FCE7F1",icon="verify")
        arrow = Arrow(symbolic.get_right(),target.get_left(),
                      color=PURPLE,buff=.15,stroke_width=5)
        note = framed_label("May resolve eagerly or when first used",
                            8.70,.77,fill="#FAF2FC",size=24
                            ).move_to(DOWN*1.72)
        obscure = mascot("student",1.70,-5.70,-1.62)
        zeno = mascot("robot",1.70,5.70,-1.62)
        self.say("jvm-12",FadeIn(h),FadeIn(sub),FadeIn(symbolic),
                 GrowArrow(arrow),FadeIn(target),FadeIn(note),
                 FadeIn(obscure),FadeIn(zeno),animation_seconds=1.85)

        # Back to the entry class. This is a simplified teaching overview,
        # NOT a claim of a universal resolution-before-initialization order.
        self.clear_stage()
        h,sub = title_line("READY FOR MAIN()", "Simplified entry-class path")
        loaded = station("LOAD","define class",-3.66,.58,
                         width=2.84,icon="loader")
        linked = station("LINK","verify + prepare",0,.58,
                         width=2.84,icon="verify")
        initialized = station("INITIALIZE","run class setup",3.66,.58,
                              width=2.84,fill="#FCE7F1",icon="initialize")
        arrow1 = Arrow(loaded.get_right(),linked.get_left(),
                       color=PURPLE,buff=.16,stroke_width=4)
        arrow2 = Arrow(linked.get_right(),initialized.get_left(),
                       color=PURPLE,buff=.16,stroke_width=4)
        main = framed_label("MAIN METHOD BEGINS",5.35,.89,
                            fill=PINK,stroke=PINK,size=27,ink=DARK
                            ).move_to(DOWN*1.70)
        obscure = mascot("student",1.70,-5.70,-1.61)
        zeno = mascot("robot",1.70,5.70,-1.61)
        self.say("jvm-13",FadeIn(h),FadeIn(sub),FadeIn(loaded),
                 GrowArrow(arrow1),FadeIn(linked),GrowArrow(arrow2),
                 FadeIn(initialized),FadeIn(obscure),FadeIn(zeno),
                 animation_seconds=1.9)
        self.say("jvm-14",FadeIn(main,shift=UP*.14),
                 Indicate(initialized,color=PINK))
        self.wait(.45)


    def jvm_execution(self):
        """Execution engine chapter: four illustrated tableaux and a recap."""
        self.clear_stage()

        def header(text, detail):
            title = label(text, 41, color=PURPLE, width=12.4,
                          height=.69).move_to(UP*2.91)
            subtitle = label(detail, 24, color=DARK, width=11.8,
                             height=.43, bold=False).move_to(UP*2.29)
            return title, subtitle

        def box(title, detail, x, y=.59, width=3.15, fill=WHITE):
            shell = panel(width, 1.69, fill=fill)
            heading = label(title, 25, color=PURPLE, width=width-.3,
                            height=.40).move_to(shell.get_center()+UP*.29)
            content = label(detail, 19, color=DARK, bold=False,
                            width=width-.34,
                            height=.67).move_to(shell.get_center()+DOWN*.29)
            return VGroup(shell, heading, content).move_to(RIGHT*x+UP*y)

        def cast():
            return (mascot("student",1.65,-5.75,-1.56),
                    mascot("robot",1.65,5.75,-1.56))

        def callout(message, width=9.0, y=-1.58, fill="#FAF2FC"):
            return framed_label(message,width,.77,fill=fill,size=23
                                ).move_to(UP*y)

        # The CPU doesn't understand JVM bytecode directly; its native
        # instructions run the interpreter program.
        h,sub = header("STEP 5 / EXECUTION ENGINE",
                       "What happens when main() starts?")
        bytecode = box("BYTECODE","getstatic / ldc /\ninvokevirtual / return",-3.82)
        interpreter = box("INTERPRETER","processes JVM\ninstructions",0,
                          fill="#FCE7F1")
        cpu = box("CPU","executes native\ninstructions",3.82)
        arrow1 = Arrow(bytecode.get_right(),interpreter.get_left(),
                       buff=.13,stroke_width=4,color=PURPLE)
        arrow2 = Arrow(interpreter.get_right(),cpu.get_left(),
                       buff=.13,stroke_width=4,color=PURPLE)
        obscure,zeno = cast()
        self.say("exec-01",FadeIn(h),FadeIn(sub),FadeIn(bytecode),
                 FadeIn(obscure),FadeIn(zeno))
        self.say("exec-02",GrowArrow(arrow1),FadeIn(interpreter),
                 GrowArrow(arrow2),FadeIn(cpu),animation_seconds=1.9)
        pc = callout("PROGRAM COUNTER  0 -> 3 -> 5 -> 8")
        self.say("exec-03",FadeIn(pc),Indicate(interpreter,color=PINK))
        stack = callout("OPERAND STACK: stream -> string -> call -> empty")
        self.say("exec-04",ReplacementTransform(pc,stack),
                 Indicate(bytecode,color=PINK))

        # Two compilers, two different points in the program's lifetime.
        self.clear_stage()
        h,sub = header("JAVAC IS NOT JIT",
                       "Before running versus while running")
        src = framed_label("JAVA SOURCE",2.50,.87,size=22
                           ).move_to(LEFT*3.84+UP*.85)
        javac = framed_label("javac",2.48,.87,fill="#FCE7F1",size=27
                             ).move_to(UP*.85)
        cls = framed_label("JVM BYTECODE",2.76,.87,size=22
                           ).move_to(RIGHT*3.84+UP*.85)
        hot = framed_label("HOT BYTECODE",2.57,.87,size=22
                           ).move_to(LEFT*3.84+DOWN*.66)
        jit = framed_label("JIT",2.48,.87,fill="#FCE7F1",size=27
                           ).move_to(DOWN*.66)
        native = framed_label("NATIVE CODE",2.76,.87,size=22
                              ).move_to(RIGHT*3.84+DOWN*.66)
        top_arrows = VGroup(
            Arrow(src.get_right(),javac.get_left(),buff=.14,color=PURPLE),
            Arrow(javac.get_right(),cls.get_left(),buff=.14,color=PURPLE))
        lower_arrows = VGroup(
            Arrow(hot.get_right(),jit.get_left(),buff=.14,color=PINK),
            Arrow(jit.get_right(),native.get_left(),buff=.14,color=PINK))
        timeline = callout("javac: BEFORE execution | JIT: DURING runtime",
                           width=9.40,y=-1.73)
        obscure,zeno = cast()
        self.say("exec-05",FadeIn(h),FadeIn(sub),FadeIn(hot),
                 FadeIn(jit),FadeIn(native),FadeIn(lower_arrows),
                 FadeIn(obscure),FadeIn(zeno))
        self.say("exec-06",FadeIn(src),FadeIn(javac),
                 FadeIn(cls),FadeIn(top_arrows))
        self.say("exec-07",FadeIn(timeline),Indicate(javac,color=PINK),
                 Indicate(jit,color=PINK))

        # Reveal interpreter, C1, C2 as Zeno names each one, preserving each
        # panel once it is introduced. Do not animate a new card's entrance
        # and its emphasis at the same time (Manim cleanup can hide it).
        # No horizontal arrows cluttering the code/tiers relationship.
        self.clear_stage()
        h,sub = header("HOTSPOT ADAPTS",
                       "Execution choices guided by runtime profiling")
        interp = box("INTERPRETER","runs bytecode now;\ncollects observations",
                     -3.76,y=.16,width=3.30)
        c1 = box("C1 / CLIENT","fast JIT compilation;\nprofiling support",
                 0,y=.16,width=3.30,fill="#FCE7F1")
        c2 = box("C2 / SERVER","more time for\ndeep optimization",
                 3.76,y=.16,width=3.30)
        for card in (interp,c1,c2):
            card.set_z_index(4,family=True)
        bytecode_source = framed_label("BYTECODE INSIDE THE JVM",
                                        4.55,.55,fill=WHITE,size=21
                                        ).move_to(UP*1.69)
        bytecode_source.set_z_index(5,family=True)
        note = callout("INTERPRETER: immediate execution + observations",
                       width=9.2)
        obscure,zeno = cast()
        self.say("exec-08",FadeIn(h),FadeIn(sub),
                 FadeIn(bytecode_source),FadeIn(interp),
                 FadeIn(note),FadeIn(obscure),FadeIn(zeno),
                 animation_seconds=1.75)
        self.add(interp)
        c1note = callout("C1: lower compile cost; gather profiling data",
                         width=9.2,fill="#FCE7F1")
        self.say("exec-08a",FadeIn(c1),
                 ReplacementTransform(note,c1note),
                 animation_seconds=1.5)
        self.add(interp,c1)
        c2note = callout("C2: more optimization for code that stays hot",
                         width=9.2,fill="#FCE7F1")
        self.say("exec-08b",FadeIn(c2),
                 ReplacementTransform(c1note,c2note),
                 animation_seconds=1.5)
        self.add(interp,c1,c2)
        paths_note = callout("ALTERNATIVE PATHS  /  not a required sequence",
                             width=9.2)
        self.say("exec-08c",ReplacementTransform(c2note,paths_note),
                 Circumscribe(VGroup(interp,c1,c2),color=PINK,run_time=.85),
                 animation_seconds=1.4)
        self.say("exec-09",Circumscribe(c2,color=PINK,run_time=.75))
        warm = callout("WARM-UP: compilation has a cost",
                       width=9.2,fill="#FCE7F1")
        self.say("exec-10",ReplacementTransform(paths_note,warm),
                 Circumscribe(c1,color=PINK,run_time=.85),
                 animation_seconds=1.35)
        assumption = callout("C2 GUARD: observed object type = A",
                             width=9.2,fill="#FCE7F1")
        self.say("exec-11",ReplacementTransform(warm,assumption),
                 Circumscribe(c2,color=PINK,run_time=.85),
                 animation_seconds=1.3)
        deopt = callout("Type B arrives → guard fails → DEOPTIMIZE",
                        width=9.2,fill="#FCE7F1")
        self.say("exec-11a",ReplacementTransform(assumption,deopt),
                 Circumscribe(c2,color=PINK,run_time=.65),
                 Circumscribe(interp,color=PINK,run_time=.75),
                 animation_seconds=1.4)

        # Interpreter software and JIT-generated code both execute as native
        # CPU instructions. OS and JVM provide runtime services.
        self.clear_stage()
        h,sub = header("THE CPU DOES THE WORK",
                       "Both paths ultimately execute native instructions")
        interpreter = box("JVM INTERPRETER","native runtime software",
                          -3.6,y=1.04,width=3.87)
        compiled = box("JIT OUTPUT","native machine code",
                       -3.6,y=-.69,width=3.87,fill="#FCE7F1")
        cpu = box("CPU HARDWARE","executes machine instructions",
                  2.90,y=.25,width=4.10)
        a = Arrow(interpreter.get_right(),cpu.get_left()+UP*.32,
                  buff=.13,color=PURPLE,stroke_width=4)
        b = Arrow(compiled.get_right(),cpu.get_left()+DOWN*.32,
                  buff=.13,color=PINK,stroke_width=4)
        services = callout("JVM runtime + OS services support execution",
                           width=9.10,y=-1.83)
        obscure,zeno = cast()
        self.say("exec-12",FadeIn(h),FadeIn(sub),
                 FadeIn(interpreter),FadeIn(compiled),
                 FadeIn(obscure),FadeIn(zeno))
        self.say("exec-13",FadeIn(cpu),GrowArrow(a),GrowArrow(b),
                 FadeIn(services),animation_seconds=2.0)
        self.say("exec-14",Indicate(interpreter,color=PINK),
                 Indicate(compiled,color=PINK))
        self.say("exec-15",Circumscribe(cpu,color=PINK,run_time=.65))

        self.clear_stage()
        h,sub = header("SOURCE TO CPU / RECAP",
                       "A simplified path through our Java example")
        cells = VGroup(*[
            framed_label(t,2.27,1.06,
                         fill="#FCE7F1" if t=="JVM" else WHITE,
                         size=22)
            for t in ("Source","javac","Bytecode","JVM","CPU")
        ]).arrange(RIGHT,buff=.23).move_to(UP*.42)
        arrows = VGroup(*[
            Arrow(cells[i].get_right(),cells[i+1].get_left(),
                  color=PURPLE,buff=.02,stroke_width=3)
            for i in range(4)
        ])
        next_up = callout("NEXT / One class file, different computers?",
                          width=9.50,fill="#FCE7F1")
        obscure,zeno = cast()
        self.say("exec-16",FadeIn(h),FadeIn(sub),
                 LaggedStart(*[FadeIn(x) for x in cells],lag_ratio=.18),
                 FadeIn(arrows),FadeIn(next_up),
                 FadeIn(obscure),FadeIn(zeno),
                 animation_seconds=1.95)
        self.wait(.45)
