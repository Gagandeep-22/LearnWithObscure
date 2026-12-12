"""Visual follow-on: bytecode transformation, realistic multi-class app, and final map.

Extra dialogue is separate from the 53 existing recorded cues. No new character assets.
The bytecode disassembly corresponds to the illustrative main() body below;
native instructions are deliberately not fabricated as a one-to-one translation.
"""
from manim import *

EXTRA_CUES = [
    ("extra-01", "robot",
     "The same Java bytecode can run on different operating systems when a compatible Java runtime is available. Each runtime ultimately executes native instructions for its own processor.",
     "Compatible runtimes bring bytecode to different systems."),
    ("extra-02", "student",
     "Okay, but can we actually watch code change form instead of seeing another row of arrows?",
     "Show me the code changing form!"),
    ("extra-03", "robot",
     "We decoded the bytecode instructions earlier. Now watch that same Hello, World statement change form. Its class file contains getstatic, ldc, and invokevirtual for the print call, followed by return to finish main.",
     "Watch Hello, World become JVM bytecode."),
    ("extra-04", "robot",
     "These are still JVM bytecode instructions, not processor machine code. The JVM interprets them or uses JIT-compiled code at runtime. Next, let's see how the same process scales to several Java files.",
     "JVM runtime execution, then multi-class projects."),
    ("extra-05", "student",
     "Cool! But a real Java application has lots of classes. What happens to all those files?",
     "What about a project with many classes?"),
    ("extra-06", "robot",
     "Let's use a tiny app with three Java files. App calls Greeter, and Greeter calls Formatter. All three belong to the package named com dot L W O. That package maps to the com slash L W O folder structure shown below.",
     "Three Java classes in package com.lwo."),
    ("extra-07", "robot",
     "We compile the source files together. Java C creates separate class files under the corresponding package directory. In larger projects, Maven or Gradle often automates compilation and packaging.",
     "Three source files become three class files."),
    ("extra-08", "student",
     "So how do we turn all those compiled files into something easy to run and share?",
     "Can we package the class files?"),
    ("extra-09", "robot",
     "We can put the class files into a JAR archive with a manifest specifying App as the main class. For a project with external libraries, we must also manage those dependencies.",
     "JAR: classes plus Main-Class manifest."),
    ("extra-10", "robot",
     "The command java dash jar hello dash app dot jar starts a compatible Java runtime, which finds the main class, loads other classes when needed, and executes the application.",
     "java -jar starts the JVM and main()."),
    ("extra-11", "student",
     "But even an executable JAR isn't the same thing as a Windows executable file, right?",
     "JAR is not automatically a native EXE."),
    ("extra-12", "robot",
     "Exactly. For a desktop application, jpackage can produce a platform-specific app image or installer with a launcher and a bundled Java runtime. That packaging step is optional and happens after building the app.",
     "jpackage can bundle a launcher and runtime."),
    ("extra-13", "robot",
     "Let's connect the full journey. Source files compile into class files; optional packaging groups them. A compatible JVM loads and links classes, initializes them as required, then interprets or JIT compiles code, and the CPU executes native instructions.",
     "Full journey: source files to native CPU execution."),
    ("extra-14", "student",
     "Now I get it! Whether it's one class or a big project, the same Java runtime ideas are underneath. That's actually pretty amazing.",
     "One class or many: the same core journey!"),
    ("extra-15", "student",
     "Wait, our flowchart reaches the CPU, but where does Hello, World actually appear? There must be something after those instructions run.",
     "Where does the output appear?"),
    ("extra-16", "robot",
     "Exactly! As the CPU executes the program, Java's print stream writes the text to standard output. The runtime uses operating system input and output services, and a connected terminal displays the result.",
     "Java output, standard output, terminal."),
    ("extra-17", "student",
     "So when I click Run, our Java example compiles and executes, and finally Hello, World appears in the console! We've come full circle.",
     "Run to Hello, World! Full circle."),
    ("extra-18", "student",
     "And if you enjoyed understanding what really happens behind one click of Run, subscribe to Learn With Obscure! Zeno and I have more Java, coding, and computer science topics coming. See you in the next video!",
     "Subscribe to Learn With Obscure for more!"),
    ("extra-19", "robot",
     "And tell us in the comments what we should explore next. Bye for now!",
     "What should we explore next?"),
]


def _ui():
    # Imported lazily so the existing scene may import EXTRA_CUES without
    # circular imports, and original branding stays defined in one place.
    from learnwithobscure.scenes.java_internals_preview import (
        DARK, PURPLE, LAVENDER, PINK, WHITE, CODE_FONT,
        label, panel, framed_label, mascot,
    )
    return DARK, PURPLE, LAVENDER, PINK, WHITE, CODE_FONT, label, panel, framed_label, mascot


def _heading(title, subtitle):
    _, PURPLE, _, _, _, _, label, _, _, _ = _ui()
    return (
        label(title, 38, PURPLE, width=12.0, height=.60).move_to(UP*2.95),
        label(subtitle, 21, width=11.5, height=.40, bold=False).move_to(UP*2.35),
    )


def _cast():
    *_, mascot = _ui()
    return mascot("student", 1.58, -5.85, -1.63), mascot("robot", 1.58, 5.83, -1.63)


def _tile(title, body, x, y=0, width=3.13, height=1.38, fill=None):
    DARK, PURPLE, _, _, WHITE, _, label, panel, _, _ = _ui()
    shell = panel(width, height, fill=fill or WHITE)
    head = label(title, 23, PURPLE, width=width-.28, height=.34).move_to(
        shell.get_center()+UP*(height*.22))
    text = label(body, 18, DARK, width=width-.32,
                 height=height*.48, bold=False).move_to(
        shell.get_center()+DOWN*(height*.15))
    return VGroup(shell, head, text).move_to(RIGHT*x+UP*y)


def _codebox(title, code, x, y=.17, width=5.05, height=2.5, font_size=20):
    DARK, PURPLE, _, _, WHITE, CODE_FONT, label, panel, _, _ = _ui()
    shell = panel(width, height, fill=WHITE)
    name = label(title, 22, PURPLE, width=width-.36).move_to(
        shell.get_top()+DOWN*.34)
    code_lines = label(code, font_size, DARK, width=width-.45,
                       height=height-.88, bold=False, font=CODE_FONT)
    code_lines.move_to(shell.get_center()+DOWN*.19)
    return VGroup(shell, name, code_lines).move_to(RIGHT*x+UP*y)


def _portability(scene):
    scene.clear_stage()
    _, PURPLE, _, PINK, _, _, label, _, framed_label, _ = _ui()
    h, sub = _heading("ONE BYTECODE / MANY COMPUTERS",
                      "The JVM provides the platform-specific runtime")
    common = framed_label("HelloWorld.class  /  JVM bytecode", 8.1, .75,
                          size=24).move_to(UP*1.48)
    targets = VGroup(*[
        framed_label(t, 3.1, .94, size=22).move_to(RIGHT*x+DOWN*.33)
        for x, t in [(-3.5, "Windows JVM"), (0, "Linux JVM"), (3.5, "macOS JVM")]
    ])
    arrows = VGroup(*[
        Arrow(common.get_bottom()+RIGHT*x*.40,
              target.get_top(), buff=.09, color=PURPLE, stroke_width=3)
        for x, target in zip([-3.5, 0, 3.5], targets)
    ])
    cpu = label("Each CPU executes native instructions for its platform",
                22, PURPLE, width=9.2, height=.50).move_to(DOWN*1.48)
    obscure, zeno = _cast()
    scene.say("extra-01", FadeIn(h), FadeIn(sub), FadeIn(common),
              LaggedStart(*[FadeIn(t) for t in targets],lag_ratio=.15),
              FadeIn(arrows), FadeIn(cpu), FadeIn(obscure),FadeIn(zeno),
              animation_seconds=2.0)
    scene.say("extra-02", Indicate(common,color=PINK))


def _conversion(scene):
    scene.clear_stage()
    DARK, PURPLE, _, PINK, WHITE, CODE_FONT, label, panel, framed_label, _ = _ui()
    h, sub = _heading("WATCH JAVA CHANGE FORM",
                      "One source statement expands into multiple JVM instructions")
    # Reuse the actual opening example, not a conflicting App.java / "Hi".
    source = _codebox("HelloWorld.java  /  main()",
                      'public static void main(String[] args) {\n'
                      '  System.out.println("Hello, World!");\n'
                      '}', -3.33, y=.42, width=5.35, height=2.45, font_size=19)

    # Unlike a static flow box, individual javap instructions appear as
    # copies morphing from the actual source code. The offsets have been
    # checked with javac/javap for this exact print statement.
    shell = panel(5.35, 2.45, fill=WHITE).move_to(RIGHT*3.33+UP*.42)
    heading = label("HelloWorld.class  /  javap -c", 22, PURPLE,
                    width=4.92, height=.34).move_to(shell.get_top()+DOWN*.34)
    instructions = (
        '0: getstatic   // System.out',
        '3: ldc         // "Hello, World!"',
        '5: invokevirtual // println',
        '8: return',
    )
    rows = VGroup(*[
        label(value,19,DARK,width=4.82,height=.29,bold=False,
              font=CODE_FONT).move_to(shell.get_center()+UP*.43+DOWN*(.38*i))
        for i,value in enumerate(instructions)
    ])
    # Explicit foreground order, without a negative z-index for panel
    # backgrounds. Stage the scene as: header -> source -> target shell ->
    # code transforming. The output text must never appear before its shell.
    source[0].set_z_index(1)
    source[1].set_z_index(4)
    source[2].set_z_index(4)
    shell.set_z_index(1)
    heading.set_z_index(5)
    rows.set_z_index(6, family=True)
    bytecode = VGroup(shell,heading,rows)
    marker = Arrow(source.get_right(),shell.get_left(),
                   buff=.06,color=PURPLE,stroke_width=3).set_z_index(3)
    program = framed_label("javac", 1.05, .50, fill="#FCE7F1",
                           size=17).move_to(UP*.49)
    program.set_z_index(8, family=True)
    execution = framed_label(
        "RUNTIME: interpreter OR JIT-compiled native code", 9.2, .74,
        size=21, fill="#FCE7F1").move_to(DOWN*1.50)
    obscure, zeno = _cast()
    # Panel shells appear BEFORE the bytecode transformation. A nested
    # Succession can add instructions before their panel has even entered.
    scene.say("extra-03",
              FadeIn(h),FadeIn(sub),FadeIn(source),
              FadeIn(obscure),FadeIn(zeno),animation_seconds=1.15,
              timed_beats=[
                  (.23,.90,lambda: [
                      FadeIn(shell),FadeIn(heading),GrowArrow(marker),
                      FadeIn(program),
                  ]),
                  (.41,2.20,lambda: [
                      LaggedStart(*[
                          TransformFromCopy(source[2], item)
                          for item in rows
                      ], lag_ratio=.34),
                  ]),
              ])
    # Panels and instructions remain together after the conversion.
    scene.add(h,sub,source,shell,heading,rows,marker,program)
    scene.say("extra-04",FadeIn(execution),
              Circumscribe(bytecode,color=PINK,run_time=.8))


def _project_sources(scene):
    scene.clear_stage()
    _, PURPLE, _, PINK, _, _, label, _, framed_label, _ = _ui()
    h,sub = _heading("REAL PROJECT / THREE CLASSES",
                     "A tiny example: App -> Greeter -> Formatter")
    source = VGroup(
        _codebox("App.java",
                 'main(String[] args)\n'
                 'System.out.println(\n'
                 '  Greeter.greet("World"));',
                 -3.57, y=.61, width=3.36, height=2.36, font_size=16),
        _codebox("Greeter.java",
                 'greet(String name)\n'
                 'return Formatter.addBang(\n'
                 '  "Hello, " + name);',
                 0, y=.61, width=3.36, height=2.36, font_size=16),
        _codebox("Formatter.java",
                 'addBang(String text)\n'
                 'return text + "!";',
                 3.57, y=.61, width=3.36, height=2.36, font_size=16)
    )
    arrows=VGroup(*[
        Arrow(source[i].get_right(),source[i+1].get_left(),
              buff=.10,color=PURPLE,stroke_width=3)
        for i in range(2)
    ])
    package=framed_label("package com.lwo;  /  source tree: src/com/lwo/",
                         9.9,.72,size=21).move_to(DOWN*1.58)
    obscure,zeno=_cast()
    scene.say("extra-05",FadeIn(h),FadeIn(sub),FadeIn(obscure),FadeIn(zeno))
    scene.say("extra-06",LaggedStart(*[FadeIn(t) for t in source],
                                    lag_ratio=.20),FadeIn(arrows),
              FadeIn(package),animation_seconds=1.9)


def _compile_package(scene):
    scene.clear_stage()
    _, PURPLE, _, PINK, _, _, label, _, framed_label, _ = _ui()
    h,sub = _heading("FROM PROJECT TO CLASS FILES",
                     "One compiled .class per example source class")
    src = _tile("JAVA SOURCES","App.java\nGreeter.java\nFormatter.java",
                -4.1,y=.68,width=3.40,height=1.90)
    tool = framed_label("javac -d out ...",2.55,.76,fill="#FCE7F1",
                        size=20).move_to(UP*.68)
    files = _tile("OUT/COM/LWO","App.class\nGreeter.class\nFormatter.class",
                  4.1,y=.68,width=3.40,height=1.90)
    arrows=VGroup(
        Arrow(src.get_right(),tool.get_left(),buff=.15,color=PURPLE),
        Arrow(tool.get_right(),files.get_left(),buff=.15,color=PURPLE)
    )
    note=framed_label("Maven or Gradle often handles this in real projects",
                      9.2,.72,size=20).move_to(DOWN*1.55)
    obscure,zeno=_cast()
    scene.say("extra-07",FadeIn(h),FadeIn(sub),FadeIn(src),
              FadeIn(tool),FadeIn(files),
              GrowArrow(arrows[0]),GrowArrow(arrows[1]),FadeIn(note),
              FadeIn(obscure),FadeIn(zeno),
              animation_seconds=2.0)
    scene.say("extra-08",Indicate(files,color=PINK))


def _jar_run(scene):
    scene.clear_stage()
    _, PURPLE, _, PINK, _, _, label, _, framed_label, _ = _ui()
    h,sub = _heading("PACKAGE / THEN RUN",
                     "The executable JAR is an archive, not CPU machine code")
    classes=_tile("CLASS FILES","com/lwo/App.class\nGreeter.class\nFormatter.class",
                  -4.05,y=.72,width=3.40,height=1.95)
    jar=_tile("hello-app.jar","META-INF/MANIFEST.MF\nMain-Class: com.lwo.App",
              0,y=.72,width=3.55,height=1.95,fill="#FCE7F1")
    runtime=_tile("java -jar","JVM loads classes\nthen calls main()",
                  4.05,y=.72,width=3.40,height=1.95)
    arrows=VGroup(
        Arrow(classes.get_right(),jar.get_left(),buff=.13,color=PURPLE),
        Arrow(jar.get_right(),runtime.get_left(),buff=.13,color=PURPLE)
    )
    output=framed_label('OUTPUT: Hello, World!',7.1,.72,
                        fill="#FCE7F1",size=24).move_to(DOWN*1.55)
    obscure,zeno=_cast()
    scene.say("extra-09",FadeIn(h),FadeIn(sub),
              FadeIn(classes),FadeIn(jar),GrowArrow(arrows[0]),
              FadeIn(obscure),FadeIn(zeno),
              animation_seconds=1.8)
    scene.say("extra-10",FadeIn(runtime),GrowArrow(arrows[1]),
              FadeIn(output),animation_seconds=1.5)
    scene.say("extra-11",Indicate(jar,color=PINK))


def _native_package(scene):
    scene.clear_stage()
    _, PURPLE, _, PINK, _, _, label, _, framed_label, _ = _ui()
    h,sub=_heading("OPTIONAL / NATIVE APP PACKAGE",
                   "An executable JAR and a native launcher are different things")
    jar=_tile("JAR","Class files + manifest",-3.88,y=.72,width=3.12)
    pkg=_tile("jpackage","Creates app image\nor OS installer",0,y=.72,
              width=3.12,fill="#FCE7F1")
    image=_tile("APP IMAGE","OS launcher +\nbundled Java runtime",
                3.88,y=.72,width=3.12)
    arrows=VGroup(
        Arrow(jar.get_right(),pkg.get_left(),buff=.14,color=PURPLE),
        Arrow(pkg.get_right(),image.get_left(),buff=.14,color=PURPLE))
    note=framed_label("Windows .exe launcher / macOS app / Linux launcher",
                      10.0,.77,size=20).move_to(DOWN*1.45)
    obscure,zeno=_cast()
    scene.say("extra-12",FadeIn(h),FadeIn(sub),FadeIn(jar),
              FadeIn(pkg),FadeIn(image),FadeIn(arrows),
              FadeIn(note),FadeIn(obscure),FadeIn(zeno),
              animation_seconds=1.95)


def _full_recap(scene):
    scene.clear_stage()
    _, PURPLE, _, PINK, WHITE, _, label, _, framed_label, _ = _ui()
    h,sub=_heading("THE COMPLETE JAVA JOURNEY",
                   "A full project, from source code to instructions the CPU executes")
    top=VGroup(*[
        framed_label(t,2.43,.88,size=21,fill="#FCE7F1" if i==3 else WHITE)
        for i,t in enumerate([".java sources","javac",".class bytecode","JAR (optional)"])
    ]).arrange(RIGHT,buff=.42).move_to(UP*1.24)
    # Bottom row reads from right to left to create a simple serpentine path.
    bottom=VGroup(*[
        framed_label(t,2.43,.88,size=19,fill="#FCE7F1" if i==1 else WHITE)
        for i,t in enumerate(["CPU","Native execution","Interpret / JIT","JVM load / link"])
    ]).arrange(RIGHT,buff=.42).move_to(DOWN*.83)
    horizontal=VGroup()
    for i in range(3):
        horizontal.add(Arrow(top[i].get_right(),top[i+1].get_left(),
                             buff=.06,color=PURPLE,stroke_width=3))
        horizontal.add(Arrow(bottom[i+1].get_left(),bottom[i].get_right(),
                             buff=.06,color=PURPLE,stroke_width=3))
    down=Arrow(top[-1].get_bottom(),bottom[-1].get_top(),
               buff=.10,color=PINK,stroke_width=3)
    note=label("JAR packaging is optional; a compatible runtime executes the bytecode",
               20,PURPLE,width=10.8,height=.38).move_to(DOWN*1.90)
    obscure,zeno=_cast()
    scene.say("extra-13",FadeIn(h),FadeIn(sub),
              LaggedStart(*[FadeIn(t) for t in top],lag_ratio=.12),
              FadeIn(horizontal),FadeIn(down),FadeIn(bottom),
              FadeIn(note),FadeIn(obscure),FadeIn(zeno),
              animation_seconds=2.25)
    scene.say("extra-14",Circumscribe(bottom[0],color=PINK,run_time=.60))
    scene.wait(.35)




def _output_full_circle(scene):
    """Finish the *observable* execution path, then revisit the opening Run."""
    scene.clear_stage()
    _, PURPLE, _, PINK, WHITE, _, label, panel, framed_label, _ = _ui()
    h, sub = _heading("WHAT HAPPENS AFTER THE CPU?",
                      "The CPU executes instructions; the running program has effects")
    cpu = _tile("CPU EXECUTION", "Runs native JVM / JIT code", -4.18,
                y=.35, width=2.48, height=1.62, fill="#FCE7F1")
    stream = _tile("JAVA PRINTSTREAM", "System.out.println", -1.39,
                   y=.35, width=2.48, height=1.62)
    output = _tile("STANDARD OUTPUT", "Runtime + OS I/O", 1.39,
                   y=.35, width=2.48, height=1.62)
    terminal = _tile("TERMINAL", "Displays printed text", 4.18,
                     y=.35, width=2.48, height=1.62, fill="#FCE7F1")
    arrows=VGroup(*[
        Arrow(a.get_right(),b.get_left(),buff=.04,
              color=PURPLE,stroke_width=3)
        for a,b in zip((cpu,stream,output),(stream,output,terminal))
    ])
    note = framed_label("Illustrative chain of effects, not bytecode moving back from the CPU",
                        10.20,.73,size=19).move_to(DOWN*1.53)
    obscure, zeno = _cast()
    scene.say("extra-15", FadeIn(h), FadeIn(sub), FadeIn(cpu),
              FadeIn(obscure), FadeIn(zeno))
    scene.say("extra-16", LaggedStart(FadeIn(stream),FadeIn(output),
                                      FadeIn(terminal),lag_ratio=.25),
              LaggedStart(*[GrowArrow(a) for a in arrows],lag_ratio=.25),
              FadeIn(note),animation_seconds=2.0)

    # Return to the *actual opening example*. Only show RUN alongside code.
    scene.clear_stage()
    h, sub = _heading("BACK WHERE WE STARTED",
                      "One small Java program, a lot happening underneath")
    editor = panel(9.17,2.23,fill=WHITE).move_to(UP*.73)
    filename = label("HelloWorld.java", 21,PURPLE,width=3.1).move_to(
        editor.get_top()+DOWN*.34+LEFT*3.0)
    code = label('System.out.println("Hello, World!");', 27,
                 width=7.92,height=.60,bold=False).move_to(
                     editor.get_center()+DOWN*.26)
    run_button = panel(1.08,.49,fill=PINK,stroke=PINK)
    run_text = label("RUN",19,color=WHITE,width=.76,height=.28).move_to(run_button)
    run = VGroup(run_button,run_text).move_to(
        editor.get_corner(UR)+LEFT*.90+DOWN*.46)
    console = panel(9.17,.79,fill="#30223D",stroke=PURPLE).move_to(
        DOWN*1.18)
    printout = label("Hello, World!",29,color=WHITE,bold=False).move_to(
        console.get_center()+RIGHT*.04)
    obscure,zeno=_cast()
    # RUN fades in with the editor, presses and releases as the spoken
    # narration calls for it, and remains through console output and exit.
    # No nested Succession, which can pre-add/remove objects unexpectedly.
    run.set_z_index(5, family=True)
    scene.say("extra-17",FadeIn(h),FadeIn(sub),FadeIn(editor),
              FadeIn(filename),FadeIn(code),FadeIn(run),FadeIn(console),
              FadeIn(obscure),FadeIn(zeno),animation_seconds=1.10,
              timed_beats=[
                  (.23,.18,lambda: [run.animate.scale(.92)]),
                  (.27,.23,lambda: [run.animate.scale(1/.92)]),
                  (.61,.80,lambda: [Write(printout)]),
              ])
    scene.add(run,printout)


def _subscribe_outro(scene):
    """Obscure speaks the call to action, Zeno closes the lesson."""
    scene.clear_stage()
    _, PURPLE, _, PINK, WHITE, _, label, panel, framed_label, _ = _ui()
    heading = label("JAVA EXPLAINED!",47,color=PURPLE,
                    width=10.8,height=.85).move_to(UP*2.50)
    sub = label("More coding mysteries with Obscure & Zeno Sensei",
                25,width=10.8,height=.55,bold=False).move_to(UP*1.78)
    obscure = _ui()[-1]("student",3.06,-5.02,-.55)
    zeno = _ui()[-1]("robot",2.68,5.14,-.66)
    shape=panel(6.10,1.03,fill=PINK,stroke=PINK).move_to(UP*.36)
    subscribe=label("SUBSCRIBE",35,color=WHITE,
                    width=5.2,height=.65).move_to(shape)
    button=VGroup(shape,subscribe)
    channel = label("LEARN WITH OBSCURE",28,color=PURPLE,
                    width=7.2).move_to(DOWN*.71)
    endnote=label("Which Java topic should we explore next?",
                  23,width=9.5,height=.46,bold=False).move_to(DOWN*1.78)
    scene.say("extra-18",FadeIn(heading),FadeIn(sub),FadeIn(obscure),
              FadeIn(zeno),FadeIn(channel),GrowFromCenter(button),
              animation_seconds=1.75)
    scene.say("extra-19",FadeIn(endnote),Indicate(zeno,color=PINK,
                                                   scale_factor=1.06))
    scene.wait(.35)


def play_extra_chapters(scene):
    _portability(scene)
    _conversion(scene)
    _project_sources(scene)
    _compile_package(scene)
    _jar_run(scene)
    _native_package(scene)
    _full_recap(scene)
    _output_full_circle(scene)
    _subscribe_outro(scene)
