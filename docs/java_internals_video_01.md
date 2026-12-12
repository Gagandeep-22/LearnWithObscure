# How Java Actually Works — video 01

Status: **Nine additional visual follow-on scenes committed, not yet rendered or visually verified.** Core chapters cover Run, javac/bytecode, JVM loading/linking/initialization, and JVM interpretation/JIT execution; the follow-on now adds portability, transforming code, multi-class compilation, JAR packaging, optional native launcher packaging, and a full source-to-CPU flowchart.
Scope: the Run-button mystery; javac and class files; `javap -c`; JVM loading, linking, initialization and resolution; interpretation, adaptive JIT, deoptimization and CPU execution; compatible JVM portability; then a compiled three-class project packaged as an executable JAR, optional `jpackage` launchers, and a complete flowchart.
Target: 16:9 YouTube explainer. Duration must be checked after all narration is generated; this is not yet the completed upload master.

## Render an API-free, silent first look

From the repository root in **VS Code PowerShell** (automatic Git sync is already configured):

~~~powershell
$env:LWO_DISABLE_VOICEOVER = "1"
uv run --env-file .env manim --disable_caching -pql -o JavaInternalsPreview_silent.mp4 src/learnwithobscure/scenes/java_internals_preview.py JavaInternalsPreview
Remove-Item Env:LWO_DISABLE_VOICEOVER
~~~

Manim's low-quality output is a layout and motion review, not the upload master.
To review at higher resolution use -pqh instead of -pql (still silent).

## Generate matching dialogue and render with narration

~~~powershell
uv run --env-file .env python scripts/prepare_java_internals_audio.py
~~~

The revised voice preparation has **76 distinct dialogue cues** (57 core cues plus 19 follow-on cues). Its default max is 8 new clips
per call and it waits at least 22 seconds between API requests. **Run it
again** to generate any remaining clips. It caches per spoken line, so
caption/layout changes will not consume TTS requests.

Then render:

~~~powershell
uv run --env-file .env manim --disable_caching -pqh -o JavaInternalsPreview_with_audio.mp4 src/learnwithobscure/scenes/java_internals_preview.py JavaInternalsPreview
~~~

If you get a Windows PermissionError combining the MP4, close your video player
or change the output filename. Never put Gemini keys in Git.

## New graphics in the visual review pass

- A compact five-stage progress strip above the caption: SOURCE / JAVAC / BYTECODE / JVM / EXECUTION. The last step now activates during execution-engine scenes.
- Source and class-file pictograms, plus an animated packet showing the flow through javac.
- Four compiler-check tiles (syntax, types, methods, class output), followed by class-file contents.
- `javap -c` instructions paired with a changing JVM operand-stack diagram. The `invokevirtual` illustration empties the stack after calling `println`; the return illustrates method completion.
- Loader station, optional later-loaded class badges, verification and preparation stations.
- A distinct `GameStats` example with `static int lives = 3`, showing preparation's zero followed by initialization's three.
- Symbolic field-reference to resolved field-metadata graphic. This is not the same as executing `getstatic`, and resolution timing can be deferred.

Silent-preview command remains the same but use a new output name such as `JavaInternals_v4_graphics.mp4` to avoid Windows file locks. **No narration lines changed in this graphics pass, so previously generated matching WAV clips remain reusable.**

## New execution-engine chapter (committed December 10, 2026)

The same `JavaInternalsPreview` Manim scene now continues past `jvm-14` into **16 new audio cues** (`exec-01` through `exec-16`). Old cue IDs and text are unchanged, so previously cached WAV files are reusable.

- **Interpreter:** Bytecode, the interpreter, and CPU are shown separately. The CPU executes the interpreter's native machine instructions, not JVM bytecode directly. A program-counter and operand-stack visual reinforces the earlier `javap` walkthrough.
- **Before/during execution:** Side-by-side pathways distinguish `javac` (source to bytecode) from the runtime JIT (hot bytecode to platform-native machine code).
- **HotSpot adaptive compilation:** Interpreter, C1, and C2 are depicted as possible runtime execution tiers; no guarantee that every method follows a fixed tier sequence. Warm-up cost and deoptimization are narrated.
- **CPU boundary:** Both the native interpreter and JIT-generated native code ultimately execute on CPU hardware; JVM and OS services support the program.
- **Recap and next hook:** Java source → javac → bytecode → JVM → CPU, followed by a tease about portability.

### Review the expanded preview

Use the existing audio preparation script above repeatedly until all 76 clips are ready. For a quick silent layout pass without API calls:

~~~powershell
$env:LWO_DISABLE_VOICEOVER = "1"
uv run --env-file .env manim --disable_caching -pql -o JavaInternals_v5_execution_silent.mp4 src/learnwithobscure/scenes/java_internals_preview.py JavaInternalsPreview
Remove-Item Env:LWO_DISABLE_VOICEOVER
~~~

Once the WAVs are ready:

~~~powershell
uv run --env-file .env python scripts/prepare_java_internals_audio.py --check
uv run --env-file .env manim --disable_caching -pqh -o JavaInternals_v5_execution_narrated.mp4 src/learnwithobscure/scenes/java_internals_preview.py JavaInternalsPreview
~~~

**Verification status:** GitHub commit and cue references have been checked. This is not yet a successful Manim render, audio-generation test, visual review, or finalized published video.

## Story coverage

| Beat | The question | On-screen action |
| --- | --- | --- |
| 1 | What happens when Obscure clicks Run? | Java file and code editor; Run button; Hello, World console |
| 2 | Does the CPU understand Java? | Zeno challenges that assumption; CPU vs. source |
| 3 | What does javac do besides translation? | Parse the source, check syntax and types, then generate class metadata, constants and method bytecode |
| 4 | Is bytecode the CPU's machine code? | No: the class file holds JVM bytecode, not processor-native instructions |
| 5 | Can we see the output? | `javap -c HelloWorld` shows main-method instructions: `getstatic`, `ldc`, `invokevirtual`, `return` |
| 6 | What happens inside the JVM? | Class loader locates and defines HelloWorld; classes may be loaded on demand |
| 7 | Didn't javac already check types? | Separate source checking and bytecode verification |
| 8 | Why does a static int have zero before three? | A **separate illustrative class** demonstrates preparation (default 0) versus initialization (3) |
| 9 | When are method and field references resolved? | Symbolic references can be resolved early or later; no universal rigid timeline |
| 10 | When does main run? | The entry class is loaded, linked, initialized, then main executes |
| 11 | How does the interpreter work? | Bytecode feeds JVM interpretation while the CPU executes native interpreter code |
| 12 | How is JIT different from javac? | Before-runtime `javac` vs runtime native-code compilation |
| 13 | Why doesn't every method get optimized immediately? | Interpreter, C1, C2, profiling, warm-up, and possible deoptimization |
| 14 | Who runs machine instructions? | CPU executes interpreter/JIT native code; JVM and OS supply runtime services |

**Accuracy guardrails:** The IDE's Run button may invoke a build or use
precompiled class files; the animation uses a freshly compiled toy example.
javac usually turns Java source into bytecode, not native CPU instructions.
Bytecode is not the CPU instruction set. The JVM may interpret or JIT-compile
code; exactly when and how depends on its implementation and runtime state.
Java's platform compatibility also depends on compatible runtime APIs/versions.

Sources:
- Java Virtual Machine Specification: https://docs.oracle.com/javase/specs/jvms/se25/html/index.html
- javap tool documentation: https://docs.oracle.com/en/java/javase/25/docs/specs/man/javap.html
- Loading, linking and initializing: https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-5.html
- Tiered compilation overview: https://devblogs.microsoft.com/java/how-tiered-compilation-works-in-openjdk/

## Production constraints

- Use the **original unchanged** assets/characters/student_chibi.png and robot_mentor.png. Do not use approximations or redesign the characters.
- Keep 16:9 and the channel's lavender, purple, pink palette.
- Obscure = youthful masculine Achird; Zeno = youthful feminine Leda.
- Captions are concise, distinct from full spoken text, with speaker labels.
- Each line is separately cached; animation holds until its actual audio clip finishes.
- Keep the original Tech Scout and Zeno Shorts code untouched.
- Avoid visual/audio claims of completion until the rendered preview is watched.

## Remaining production work

1. Review the newly added visual chapter and fix any overlap, timing, or readability issues observed in the actual render.
2. Return to Obscure's desk for a short closing scene, if the pacing merits it; tease memory and garbage collection as a later dedicated video.
3. Verify voiceover sync, then create and visually inspect the high-quality upload master.

## Review checklist

- [ ] Silent 16:9 preview rendered with canonical character artwork
- [ ] Check the persistent progress strip is not covering characters or captions
- [ ] Check individual compiler-check tiles, bytecode operand-stack changes, and resolution icon/panel alignment
- [ ] Check compiler check-stage label, class-file description and bytecode disassembly for readability
- [ ] Check four JVM tableaux: no overlap with captions or character art, no distorted card text, no clipped arrows
- [ ] Verify the `lives` static-field example is clearly marked as a different class from HelloWorld
- [ ] Ensure resolution is presented as potentially lazy, not a mandatory strictly-ordered pre-initialization step
- [ ] Confirm every Obscure question has a timely, complete Zeno reply
- [ ] Check code legibility, caption safe areas, no character overlaps
- [ ] Listen to real Achird/Leda audio and verify per-line reveal timing
- [ ] Check transitions for reappearing/deleted objects
- [ ] Render and visually review new execution chapter, including JIT and CPU paths
- [ ] Build and review the remaining chapters
- [ ] Produce full high-quality export and check end to end


## New follow-on chapter: code transformation, packaging, end-to-end recap, and console-outro (December 12, 2026)

Source files:

- `src/learnwithobscure/scenes/java_internals_extras.py` — adds nine illustrated sections and **19 distinct new narration cues** (`extra-01` to `extra-19`).
- `src/learnwithobscure/scenes/java_internals_preview.py` — imports that module and plays it immediately after execution-engine recap. The original **53 dialogue cues and artwork are unchanged**.
- `examples/java_internals_packaging/src/com/lwo/{App,Greeter,Formatter}.java` — real, compilable three-class reference project used in the demonstration.

What viewers will now see:

1. **Portability:** the same bytecode runs on distinct compatible Windows/Linux/macOS JVMs; CPU-specific native execution happens below the JVM boundary.
2. **Code morphing into bytecode:** the actual `System.out.println("Hi")` statement visually expands into four `javap -c` instructions: bytecode offsets `0: getstatic`, `3: ldc`, `5: invokevirtual`, `8: return`. Checked against `javac` and `javap -c`. Do not depict native machine code as if it were directly derived one-to-one from source text.
3. **A real three-class project:** `com.lwo.App` calls `Greeter.greet`, which calls `Formatter.addBang`; the project sources compile into three `.class` files within `out/com/lwo/`.
4. **Packaging and execution:** classes and a `Main-Class: com.lwo.App` manifest are put into `hello-app.jar`, then `java -jar hello-app.jar` launches it using an installed compatible JVM. For larger apps, dependency handling and build tooling matter.
5. **Native launcher (optional):** `jpackage` can produce a platform-specific application image or installer with a launcher and bundled Java runtime. A runnable JAR is not by itself a Windows `.exe`.
6. **Full animated flowchart:** `.java sources → javac → .class bytecode → optional JAR → JVM loading/linking → interpretation or JIT → native execution → CPU`. A compatible runtime is required.
7. **The full-circle payoff:** the CPU's native instructions run; Java's `System.out.println` writes to standard output through runtime and operating-system I/O services, and the connected terminal displays `Hello, World!`. The animation returns to Obscure's source-code editor, whose RUN button is only shown when code is visible.
8. **Subscribe outro:** Obscure invites viewers to subscribe for more Java and computer-science explanations; Zeno Sensei asks which topic the audience would like next. Both retain their original assets and voice identities.

The multi-class example was independently compiled and executed in a local JDK test, and `java -jar hello-app.jar` returned **`Hello, World!`**.

To reproduce the Java sample from VS Code **PowerShell**, run from repository root:

~~~powershell
cd examples/java_internals_packaging
javac -d out src/com/lwo/App.java src/com/lwo/Greeter.java src/com/lwo/Formatter.java
jar --create --file hello-app.jar --main-class com.lwo.App -C out .
java -jar hello-app.jar
cd ../..
~~~

To render the **new silent animation** without using TTS credits:

~~~powershell
$env:LWO_DISABLE_VOICEOVER = "1"
uv run --env-file .env manim --disable_caching -pql -o JavaInternals_v7_full_circle_silent.mp4 src/learnwithobscure/scenes/java_internals_preview.py JavaInternalsPreview
Remove-Item Env:LWO_DISABLE_VOICEOVER -ErrorAction SilentlyContinue
~~~

To prepare **only missing voice clips** (previous matching WAVs remain cached), run repeatedly until the check succeeds, then render with sound:

~~~powershell
uv run --env-file .env python scripts/prepare_java_internals_audio.py
uv run --env-file .env python scripts/prepare_java_internals_audio.py --check
uv run --env-file .env manim --disable_caching -pqh -o JavaInternals_v7_full_circle_narrated.mp4 src/learnwithobscure/scenes/java_internals_preview.py JavaInternalsPreview
~~~

**Verification boundary:** the Java example was compiled and run, and GitHub code/cue links were checked. Manim and the project's character assets are not available in this execution environment; the expanded MP4 **has not** been rendered, watched, or audio-synced here. Treat the scene as a first reviewable code draft, not the upload master.

Visual review priorities: watch text wrapping and character-safe margins in the four-node recap, code morphing timing, line readability on the three-class cards, and audio transitions between `exec-16` and `extra-01`, plus the new console-return and subscribe outro. Check that all 76 narration clips exist before narrated rendering.

References:
- `jar` documentation: https://docs.oracle.com/en/java/javase/25/docs/specs/man/jar.html
- `java` launcher documentation: https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html
- `jpackage` documentation: https://docs.oracle.com/en/java/javase/25/docs/specs/man/jpackage.html

## End-card revision (December 12, 2026)

The latest addition retains all 67 previous cues and adds five new cues (`extra-15` through `extra-19`), for **72 cues** in total. After the existing CPU recap, the animation shows the effects of the print call (`System.out.println` → standard output through runtime and OS I/O → terminal display). It then returns to `HelloWorld.java` with RUN correctly inset and displays `Hello, World!`. Obscure speaks the subscribe call to action for **Learn With Obscure**; Zeno asks what learners want to explore next. The outro follows the lesson rather than interrupting it. Voice cache keys for previously recorded lines are unchanged.

**Preview verification still required:** Manim render, character and caption overlap, the timeline of printed text in the editor-return scene, and narration alignment for all five new clips. The latest code was committed to GitHub but no new MP4 was produced or watched in this execution environment.


## December 13 final-review corrections (source updated; render pending)

The December 13 review changes were implemented in `src/learnwithobscure/scenes/java_internals_preview.py` and `src/learnwithobscure/scenes/java_internals_extras.py`:

1. **00:47 in the reviewed v7 video**: Spoken compiler command is now `Java C` (pronounced “Java see”). On-screen code remains `javac`.
2. **~03:53 Step 4 / Initialize**: The `lives = 3` and `INITIALIZATION` visual elements now have explicit foreground z-order and are retained after the transition. Verify they remain readable for the cue.
3. **~06:06 HotSpot Adapts**: Added individual interpreter, C1/client, C2/server, possible-paths and guarded-deoptimization narration beats. Corresponding visuals and arrows now advance cue by cue. These are possible runtime strategies, **not** a mandatory interpreter → C1 → C2 sequence.
4. **~07:08 Watch Java Change Form**: The right panel's bytecode output now has foreground z-order and is explicitly retained after source-to-bytecode transform. The moving-code effect and `javac` badge remain; check for unobstructed final output.
5. **Consistency / duplication**: The early compiler explanation is kept. The later animated bytecode scene now builds on that earlier walkthrough using `HelloWorld.java`, `HelloWorld.class`, and `"Hello, World!"`, rather than `App.java` printing `"Hi"`. The distinct `App / Greeter / Formatter` multi-class example is intentionally retained to illustrate a larger project.

**Static code check:** all 76 narration cue IDs are unique and referenced by corresponding scene calls. No Manim video render or audio playback has been validated in this execution environment.

**Required acceptance test** (PowerShell, repository root; generate missing audio in batches until check passes):

```powershell
uv run --env-file .env python scripts/prepare_java_internals_audio.py --check
uv run --env-file .env python scripts/prepare_java_internals_audio.py --max-new 8
uv run --env-file .env python scripts/prepare_java_internals_audio.py --max-new 8
uv run --env-file .env python scripts/prepare_java_internals_audio.py --check
uv run --env-file .env manim --disable_caching -pqh -o JavaInternals_v8_review_narrated.mp4 src/learnwithobscure/scenes/java_internals_preview.py JavaInternalsPreview
```

Only run missing-audio generation as needed; two `--max-new 8` batches cover the expected 16 new/modified narration clips if the previous v7 set is already cached. If older WAVs are absent, additional batches may be required. The screenshot timestamps refer to the earlier v7 render, and **may shift after updated narration**. Inspect the five named scenes in the new render, especially static-field text persistence, the HotSpot timing, and bytecode readability, before publishing.
