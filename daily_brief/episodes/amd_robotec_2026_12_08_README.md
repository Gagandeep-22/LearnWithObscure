# Zeno's Brief — AMD acquires Robotec.ai (8 December 2026)

**News source:** https://newsroom.amd.com/news/amd-deal-advances-physical-ai-robotics-simulation/

## Render from VS Code PowerShell (repository root)

```powershell
$env:ZENO_EPISODE = "daily_brief/episodes/amd_robotec_2026_12_08.json"
uv run --env-file .env python daily_brief/prepare_audio.py
uv run --env-file .env manim --disable_caching -p -o ZenoRobotecBrief_v1.mp4 daily_brief/amd_robotec_2026_12_08.py ZenoRobotecBrief
```

The first command chooses the **new** narration episode. The audio generation command reuses existing TTS settings and caches completed WAVs. Video output uses a new filename to avoid Windows file-lock errors. Close old previews before rerendering.

## Optional authentic news images

The animation supports **three optional local images**; it always falls back to original Manim graphics when they are absent:

- `daily_brief/assets/robotec_2026_12_08/amd_press.jpg` — official news/announcement image
- `daily_brief/assets/robotec_2026_12_08/warehouse_robot.jpg` — authentic robotics/warehouse photograph
- `daily_brief/assets/robotec_2026_12_08/robotec_simulation.jpg` — original robotics simulation screenshot

**Do not simply save images from an article and assume they can be uploaded to a monetized YouTube channel.** Obtain permission or confirm a suitable reuse license for each image, retain attribution and license records, and use only images depicting the correct entities. Suggested first-party research sources are the AMD announcement above and Robotec.ai official site. Real photos are attributed in the composition. These optional image files are **not currently committed**.

## Quality checklist

- 9:16, 1080 x 1920, 30 fps per `daily_brief.py`
- Preserve canonical Zeno sprite `daily_brief/assets/zeno.png`
- Check actual newline rendering in headings, clear spacing between Zeno and captions, clean final brand/caption gap
- Review synchronization using rendered narration, and do not publish as verified until the actual MP4 has been watched
- Story is about **simulation/testing capability**; do not claim AMD has already trained robots or launched products

## Fast silent layout preview

```powershell
$env:ZENO_EPISODE = "daily_brief/episodes/amd_robotec_2026_12_08.json"
$env:ZENO_PREVIEW = "1"
uv run --env-file .env manim --disable_caching -p -o ZenoRobotecBrief_preview.mp4 daily_brief/amd_robotec_2026_12_08.py ZenoRobotecBrief
Remove-Item Env:ZENO_PREVIEW
```
