# How Java Actually Works — video 01

Status: **Execution-engine chapter committed, but not yet rendered or visually verified.** Four chapters: Run, javac/bytecode, JVM loading/linking/initialization, and JVM interpretation/JIT execution.
Scope: the Run-button mystery; javac and the class file; `javap -c` bytecode; JVM loading, linking, initialization and resolution; then interpretation, adaptive JIT compilation, deoptimization and execution on the CPU.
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

The revised voice preparation has 53 distinct dialogue cues (including 16 new execution cues). Its default max is 8 new clips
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

Use the existing audio preparation script above repeatedly until all 53 clips are ready. For a quick silent layout pass without API calls:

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

## Next planned chapters (not yet implemented)

1. Why the same `.class` file can run on compatible JVMs across platforms.
2. Return to Obscure's desk for an explanation in his own words; tease memory and garbage collection for a later dedicated video.
3. Finish transitions, verify narration, and export the full upload master.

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
