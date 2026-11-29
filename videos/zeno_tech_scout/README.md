# Zeno Tech Scout — Manim scene package

These scenes create the animated **intro**, optional chapter bumper, and **outro** for our 16:9 Learn With Obscure AI-agent tutorial. The actual VS Code screen recording is intentionally kept as footage and synchronized separately to narration.

The unchanged original characters are loaded from:
- `assets/characters/student_chibi.png` — Obscure
- `assets/characters/robot_mentor.png` — Zeno Sensei

Render from the repository root with Manim installed via `uv sync`:

```powershell
uv run manim -pqh videos/zeno_tech_scout/manim_scenes.py TechScoutIntro
uv run manim -pqh videos/zeno_tech_scout/manim_scenes.py TechScoutOutro
```

The intro is timed to **21.08 seconds** of the first four dialogue cues. The outro lasts approximately **38.3 seconds**. Both are **silent on purpose**: retain the narration in the master video timeline to avoid TTS duplication and keep synchronization consistent.

For coding sections, start the screen footage at the actual command being narrated. For example, show `python --version`, `uv --version`, `uv init`, then `uv add` in that order. Use held frames on important lines so beginners can read code. Do not reveal code before the line that teaches it.

The Part Two teaser promises verification of source reporting, ranking candidate stories, and choosing an item for the next Zeno's Brief Short. Human fact-checking remains required.
