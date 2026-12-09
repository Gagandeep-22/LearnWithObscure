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
 ("hook-06a","robot","Good question! For this example, javac compiles the Java source into bytecode. Then the Java Virtual Machine loads and executes it. Let's explore each step.","Zeno Sensei: Source, compiler, bytecode, JVM."),
 ("hook-07","robot","First stop: the compiler. Let's see exactly what it creates.","Zeno Sensei: First stop: javac."),
 ("compile-01","student","We start with HelloWorld dot Java, right?","Obscure: Our source is HelloWorld.java."),
 ("compile-02","robot","Exactly. We run javac on the Java source file. It produces a class file containing Java Virtual Machine bytecode.","Zeno Sensei: javac produces a .class file."),
 ("compile-02a","robot","But compilation isn't a simple word replacement. The compiler parses your code and checks rules such as syntax, types, and method calls.","Zeno Sensei: Parse and check the source."),
 ("compile-02b","student","So if I pass the wrong type to a method, javac can stop with a compilation error?","Obscure: Type mistakes can stop compilation?"),
 ("compile-02c","robot","Exactly! When compilation succeeds, HelloWorld dot class contains class information, constants, and bytecode instructions for methods. Not the original Java text.","Zeno Sensei: The class file stores JVM bytecode."),
 ("compile-03","student","So is that class file machine code my AMD or Intel processor can execute directly?","Obscure: Can a CPU execute a .class file?"),
 ("compile-04","robot","No. Those instructions are for the Java Virtual Machine, not a specific processor. The JVM runs them, for example by interpreting bytecode or compiling code just in time.","Zeno Sensei: Bytecode targets the JVM, not the CPU."),
 ("compile-04a","student","Can we actually see the instructions the compiler generated?","Obscure: Can we see those instructions?"),
 ("compile-04b","robot","Yes! The JDK tool javap, with its dash c option, displays a readable disassembly of the bytecode from a class file.","Zeno Sensei: javap -c shows bytecode."),
 ("compile-04c","robot","First, getstatic retrieves the System dot out field, the output stream we'll print to.","getstatic: obtain System.out"),
 ("compile-04d","robot","Next, ldc loads the Hello, World string constant onto the JVM's operand stack.","ldc: load the string constant"),
 ("compile-04e","robot","Then invokevirtual calls println on that output stream and passes it the string.","invokevirtual: call println"),
 ("compile-04f","robot","Finally, return ends the main method. Our one Java statement became multiple JVM instructions!","return: finish main"),
 ("compile-05","student","Now I get it! The compiler checked my code and produced bytecode. The JVM, not javac, actually runs that bytecode.","Obscure: Compilation is not execution!"),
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
 ("jvm-06","student","Wait. Didn't javac already check my types when I compiled the source?","Obscure: Didn't javac check types?"),
 ("jvm-07","robot","It did check the Java source. But the JVM might receive class files compiled elsewhere. Bytecode verification is a separate check, and it doesn't guarantee the program has no logical bugs.","Zeno Sensei: Source checks and bytecode checks differ."),
 ("jvm-08","robot","Linking also includes preparation. For an ordinary static integer field, preparation gives it the default value, zero, before its Java initializer runs.","Zeno Sensei: Preparation sets default values."),
 ("jvm-09","student","So, suppose a class declares static int lives equals three. Why would lives start at zero?","Obscure: Why zero before three?"),
 ("jvm-10","robot","In this separate example, preparation gives lives zero. Later, when that class initializes, its field initializer assigns three. Our HelloWorld class doesn't declare this field.","Zeno Sensei: Preparation: 0. Initialization: 3."),
 ("jvm-11","student","And method calls refer to other classes. When does the JVM figure out what those references mean?","Obscure: When are references resolved?"),
 ("jvm-12","robot","That's resolution. The JVM can turn symbolic names into runtime references as they're needed. Some references may be resolved lazily, so this isn't always one strict step before initialization.","Zeno Sensei: Resolution can happen later."),
 ("jvm-13","student","Got it. For our program, the JVM loads, links, and initializes the entry class before calling main?","Obscure: Then main can begin?"),
 ("jvm-14","robot","Exactly! Once the entry class is ready, main begins. Next we'll follow those bytecode instructions through interpretation and just-in-time compilation.","Zeno Sensei: Next, the execution engine!"),
])


CUE_MAP = {cue[0]}: cue for cue in CUES}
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
        self.jvm_loading()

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
        journey=label("SOURCE  →  JAVAC  →  BYTECODE  →  JVM  →  CPU",
                      29,color=PURPLE,width=8.6,height=.66).move_to(question)
        self.say("hook-06a",ReplacementTransform(question,journey))
        self.say("hook-07",Circumscribe(editor,color=PINK,run_time=.65))
        self.clear_stage()

    def compiler(self):
        title=label("STEP 1 / SOURCE TO BYTECODE",42,color=PURPLE,
                    width=12.8,height=.72).move_to(UP*2.90)
        subtitle=label("What does javac actually do?",27,bold=False).move_to(UP*2.26)
        source=VGroup(panel(3.48,1.60),label("HelloWorld.java",25,color=PURPLE,
                      width=3.12)).move_to(LEFT*4.6+UP*.7)
        javac=VGroup(panel(2.45,1.60,fill=PINK),label("javac",34)).move_to(UP*.7)
        output=VGroup(panel(3.58,1.60),label("HelloWorld.class",24,color=PURPLE,
                      width=3.25)).move_to(RIGHT*4.6+UP*.7)
        a=Arrow(source.get_right(),javac.get_left(),buff=.18,color=PURPLE,
                stroke_width=5)
        b=Arrow(javac.get_right(),output.get_left(),buff=.18,color=PURPLE,
                stroke_width=5)
        obscure=mascot("student",1.95,-5.65,-1.63)
        zeno=mascot("robot",1.95,5.65,-1.63)
        self.say("compile-01",FadeIn(title),FadeIn(subtitle),FadeIn(source),
                 FadeIn(obscure),FadeIn(zeno))
        self.say("compile-02",GrowArrow(a),FadeIn(javac),
                 GrowArrow(b),FadeIn(output))
        checks=VGroup(panel(8.0,1.12),label(
             "PARSE  →  TYPE CHECK  →  GENERATE BYTECODE",
             26,color=PURPLE,width=7.55,height=.55)).move_to(DOWN*1.55)
        self.say("compile-02a",FadeIn(checks,shift=UP*.1))
        self.say("compile-02b",Indicate(javac,color=PURPLE))
        contents=VGroup(panel(8.0,1.12),label(
             "CLASS INFO  +  CONSTANTS  +  METHOD BYTECODE",
             24,color=PURPLE,width=7.55,height=.55)).move_to(DOWN*1.55)
        self.say("compile-02c",ReplacementTransform(checks,contents))
        self.say("compile-03",Indicate(output,color=PINK))
        difference=VGroup(panel(8.0,1.12),label(
             "JVM BYTECODE  ≠  NATIVE CPU INSTRUCTIONS",
             26,color=PURPLE,width=7.55,height=.55)).move_to(DOWN*1.55)
        self.say("compile-04",ReplacementTransform(contents,difference))
        self.say("compile-04a",Indicate(output,color=PINK))
        self.clear_stage()

        # Human-readable disassembly example for the HelloWorld main method.
        heading=label("OPEN THE CLASS FILE",40,color=PURPLE,
                      width=11.5,height=.7).move_to(UP*2.91)
        command=label("javap -c HelloWorld",30,color=DARK,
                      font=CODE_FONT).move_to(UP*2.23)
        frame=panel(10.25,3.47).move_to(UP*.24)
        data=[
          ("0: getstatic", "get System.out"),
          ("3: ldc", 'load "Hello, World!"'),
          ("5: invokevirtual", "call PrintStream.println"),
          ("8: return", "end main"),
        ]
        rows=[]
        for i,(instruction,plain) in enumerate(data):
            left=label(instruction,28,color=PURPLE,font=CODE_FONT,width=4.65,height=.53)
            right=label(plain,25,bold=False,width=4.55,height=.53)
            left.move_to(LEFT*2.52)
            right.move_to(RIGHT*2.42)
            row=VGroup(left,right).move_to(UP*(1.42-i*.77))
            rows.append(row)
        rows_group=VGroup(*rows)
        foot=label("Simplified main() disassembly; constant-pool indices omitted",
                   20,bold=False,width=10.3,height=.43).move_to(DOWN*1.86)
        obscure2=mascot("student",1.60,-5.8,-1.60)
        zeno2=mascot("robot",1.60,5.8,-1.60)
        self.say("compile-04b",FadeIn(heading),FadeIn(command),FadeIn(frame),
                 FadeIn(rows_group),FadeIn(foot),FadeIn(obscure2),FadeIn(zeno2))
        self.say("compile-04c",Indicate(rows[0],color=PINK,scale_factor=1.035))
        self.say("compile-04d",Indicate(rows[1],color=PINK,scale_factor=1.035))
        self.say("compile-04e",Indicate(rows[2],color=PINK,scale_factor=1.035))
        self.say("compile-04f",Indicate(rows[3],color=PINK,scale_factor=1.035))
        self.say("compile-05",Circumscribe(frame,color=PINK,run_time=.6))
        next_scene=VGroup(panel(9.55,1.10,fill=PINK,stroke=PINK),
                         label("NEXT  →  INSIDE THE JVM",
                               34,color=DARK,width=8.8)).move_to(UP*.25)
        self.say("compile-06",FadeOut(rows_group),FadeOut(foot),
                 FadeOut(command),FadeIn(next_scene))
        self.wait(.5)

    def jvm_loading(self):
        """The JVM's startup phases, in four readable narrated tableaux.

        This is a conceptual sequence, not a promise that resolution always
        precedes initialization. Resolution is explicitly shown as flexible.
        """
        self.clear_stage()

        def title_line(top, sub):
            h = label(top, 43, color=PURPLE, width=12.3, height=.70)
            h.move_to(UP*2.91)
            s = label(sub, 25, color=DARK, width=11.8, height=.50, bold=False)
            s.move_to(UP*2.28)
            return h, s

        def card(main, detail, x, y=.55, width=3.10, fill=WHITE):
            shell = panel(width, 1.80, fill=fill)
            head = label(main, 26, color=PURPLE, width=width-.32, height=.43)
            head.move_to(shell.get_top()+DOWN*.48)
            body = label(detail, 22, color=DARK, width=width-.32,
                         height=.75, bold=False)
            body.move_to(shell.get_center()+DOWN*.36)
            return VGroup(shell, head, body).move_to(RIGHT*x+UP*y)

        # 1 — The loader creates a usable class definition from class bytes.
        h, sub = title_line("STEP 2 / ENTER THE JVM", "Loading comes before execution")
        file_card = card("CLASS FILE", "HelloWorld.class", -3.65)
        loader_card = card("CLASS LOADER", "find and define", 0, fill="#F8E3F0")
        defined_card = card("JVM CLASS", "metadata + code", 3.65)
        left_arrow = Arrow(file_card.get_right(), loader_card.get_left(),
                           color=PURPLE, buff=.15, stroke_width=4)
        right_arrow = Arrow(loader_card.get_right(), defined_card.get_left(),
                            color=PURPLE, buff=.15, stroke_width=4)
        obscure = mascot("student", 1.74, -5.65, -1.65)
        zeno = mascot("robot", 1.74, 5.65, -1.65)
        self.say("jvm-01", FadeIn(h), FadeIn(sub), FadeIn(file_card),
                 FadeIn(obscure), FadeIn(zeno))
        self.say("jvm-02", GrowArrow(left_arrow), FadeIn(loader_card),
                 GrowArrow(right_arrow), FadeIn(defined_card))
        self.say("jvm-03", Indicate(loader_card, color=PINK))
        load_note = VGroup(panel(7.4,.72,fill="#F8E3F0"),
                           label("MORE CLASSES MAY LOAD LATER",23,color=PURPLE,
                                 width=6.9,height=.35)).move_to(DOWN*1.72)
        self.say("jvm-04", FadeIn(load_note, shift=UP*.10))

        # 2 — Link: bytecode verification and preparation. A *separate* class
        # with a non-final static field demonstrates 0 before its initializer.
        self.clear_stage()
        h, sub = title_line("STEP 3 / LINK THE CLASS", "Verification + preparation; resolution timing may vary")
        verify = card("VERIFY", "types + stack rules", -2.35, .48, width=4.3)
        prepare = card("PREPARE", "static int lives = 3;\ndefault value: 0", 2.35,
                       .48, width=4.3, fill="#FCE7F1")
        obscure = mascot("student",1.70,-5.70,-1.61)
        zeno = mascot("robot",1.70,5.70,-1.61)
        self.say("jvm-05", FadeIn(h), FadeIn(sub), FadeIn(verify),
                 FadeIn(obscure), FadeIn(zeno))
        self.say("jvm-06", Indicate(verify,color=PINK))
        distinction = VGroup(panel(9.4,.74),
                             label("javac: SOURCE   |   JVM: BYTECODE",
                                   23,color=PURPLE,width=8.8,height=.40)).move_to(DOWN*1.74)
        self.say("jvm-07", FadeIn(distinction,shift=UP*.12))
        self.say("jvm-08", FadeIn(prepare,shift=UP*.16))
        self.say("jvm-09", Indicate(prepare,color=PINK))

        # 3 — Class initialization, distinct from allocating defaults.
        self.clear_stage()
        h, sub = title_line("STEP 4 / INITIALIZE", "Illustrative example — not a field in HelloWorld")
        before = card("PREPARATION", "static int lives\ndefault: 0", -2.55,
                      .55, width=3.72)
        after = card("INITIALIZATION", "run initializer\nlives: 3", 2.55,
                     .55, width=3.72, fill="#FCE7F1")
        step_arrow = Arrow(before.get_right(), after.get_left(),
                           color=PINK,stroke_width=6,buff=.17)
        obscure = mascot("student",1.70,-5.70,-1.61)
        zeno = mascot("robot",1.70,5.70,-1.61)
        note = label("Preparation is NOT the same as initialization.",
                     26,color=PURPLE,width=9.9,height=.52).move_to(DOWN*1.73)
        self.say("jvm-10", FadeIn(h), FadeIn(sub), FadeIn(before),
                 GrowArrow(step_arrow), FadeIn(after), FadeIn(note),
                 FadeIn(obscure), FadeIn(zeno))
        self.say("jvm-11", Indicate(after,color=PINK))

        # 4 — Resolution has flexible timing; avoid teaching it as a hard
        # sequential gate. Return to the current HelloWorld example at the end.
        self.clear_stage()
        h, sub = title_line("WHERE DOES RESOLUTION FIT?", "A JVM may resolve some references on demand")
        symbolic = card("SYMBOLIC", "method or field\nreference", -2.55,
                        .63, width=3.76)
        target = card("RUNTIME", "resolved target", 2.55,
                      .63, width=3.76, fill="#FCE7F1")
        link = Arrow(symbolic.get_right(),target.get_left(),
                     buff=.16,color=PURPLE,stroke_width=5)
        lazy_note = VGroup(panel(8.35,.83),
                           label("Timing varies: eager or later on first use",
                                 23,color=PURPLE,width=7.8,height=.50)).move_to(DOWN*1.68)
        obscure = mascot("student",1.70,-5.70,-1.62)
        zeno = mascot("robot",1.70,5.70,-1.62)
        self.say("jvm-12", FadeIn(h), FadeIn(sub), FadeIn(symbolic),
                 GrowArrow(link), FadeIn(target), FadeIn(lazy_note),
                 FadeIn(obscure), FadeIn(zeno))

        self.clear_stage()
        h, sub = title_line("READY FOR MAIN()", "Simplified path for our entry class")
        loaded = card("LOAD", "define class", -3.68, .59, width=2.82)
        linked = card("LINK", "verify + prepare", 0, .59, width=2.82)
        initialized = card("INITIALIZE", "run class setup", 3.68,
                           .59, width=2.82, fill="#FCE7F1")
        arrow1 = Arrow(loaded.get_right(),linked.get_left(),
                       color=PURPLE,buff=.16,stroke_width=4)
        arrow2 = Arrow(linked.get_right(),initialized.get_left(),
                       color=PURPLE,buff=.16,stroke_width=4)
        main = VGroup(panel(5.35,.90,fill=PINK,stroke=PINK),
                      label("MAIN METHOD BEGINS",27,color=DARK,
                            width=4.85,height=.55)).move_to(DOWN*1.69)
        obscure = mascot("student",1.70,-5.70,-1.61)
        zeno = mascot("robot",1.70,5.70,-1.61)
        self.say("jvm-13",FadeIn(h),FadeIn(sub),FadeIn(loaded),GrowArrow(arrow1),
                 FadeIn(linked),GrowArrow(arrow2),FadeIn(initialized),
                 FadeIn(obscure),FadeIn(zeno))
        self.say("jvm-14",FadeIn(main,shift=UP*.14),
                 Indicate(initialized,color=PINK))
        self.wait(.45)
