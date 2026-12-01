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

## V11 — cue-locked 1080p edit (December 1, 2026)

The reproducible V11 editor is [edit_v11.py](edit_v11.py); the source-to-dialogue
map is [v11_shot_map.csv](v11_shot_map.csv). It reconstructs the demonstration
from the original 1920×1080, 60fps VS Code recording, not from the picture in
the earlier V10 review. The fixed narration track and editorial timestamps are
from V10. The 80 educational cues each occupy an exact integer number of 30fps
frames, keeping the dialogue from drifting at the end of a shot.

V11 displays both **unchanged canonical mascots** alongside the coding
window and gives the active speaker a branded subtitle panel. The frame shows
VS Code Explorer during setup, magnifies code in relevant sections, includes
terminal output during troubleshooting, holds on significant results, and
never intentionally replays or reverses prior typing. The palette matches
Learn With Obscure's lavender/purple/pink branding.

The working capture and review footage are private working assets, not stored
in Git. To regenerate from the repository root, with FFmpeg installed on PATH:

```powershell
uv run --with pillow python videos/zeno_tech_scout/edit_v11.py --source "C:\path\to\2026-11-29 18-33-47.mp4" --reference "C:\path\to\Zeno_Tech_Scout_V10_Live_Footage_Sync_Review.mp4" --output "C:\path\to\Zeno_Tech_Scout_V11_1080p.mp4" --workers 2
```

The session-rendered review export was **1920×1080, 30fps, 561.300 seconds
(9:21), 16,839 video frames, H.264/AAC**. A complete FFmpeg decode check passed.

**Editorial/release gate:** The retained V10 audio uses *temporary synthetic*
voices, not the approved final Obscure/Zeno Sensei voice tracks. The V11
export is therefore a complete video edit but **not yet an approved upload
master**. Before publishing: regenerate approved voices, precisely check
narration against each recording action during an end-to-end watch, verify
RSS/article facts and on-screen API-key placeholders, review subtitle
readability/audio levels, and render a final master. Do not publish actual
credentials, third-party copyrighted screenshots without permission, or
uncorroborated AI/news claims.
