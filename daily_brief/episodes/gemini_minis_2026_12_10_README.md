# Zeno's Brief — Google Gemini agent and minis (10 Dec 2026)

**Topic:** Google's **December 9** announcement of a phased worldwide rollout of its Gemini business agent, plus coworker agents called **minis** in preview. This is **not** a global launch of consumer Gemini minis or immediate availability to every account. The date of the Short is December 10.

- [Official Google Cloud announcement](https://cloud.google.com/blog/products/ai-machine-learning/whats-new-gemini-agent)
- [Official Google Workspace announcement](https://workspace.google.com/blog/product-announcements/introducing-the-gemini-agent-and-minis-in-google-workspace)
- [Google CEO announcement](https://blog.google/company-news/inside-google/message-ceo/gemini-agent-expansion/)

## Visual approach

Eight fast, **individual 9:16 scenes** with **five official Google press/product visuals** (opt-in local download), animated arrows and approval cues, original mini-robot illustrations, and the original Zeno illustration unchanged. The team-agent and privacy diagrams are **illustrations**, not screenshots of the shipped UI. Genuine imagery is displayed unaltered and labeled with its source. Avoid clutter and preserve readable caption safe zones. Full-screen wipes transition between shots.

**Important:** Official article images belong to their respective rights holders. They are not bundled with or redistributed in this repository. On-screen credit alone does not grant image reuse rights; assess your intended editorial use or obtain permission before public upload. If you do not want to use the official images, skip download and the scene renders original animations instead.

## Prepare real imagery (no paid API)

```powershell
uv run python daily_brief/prepare_gemini_minis_media.py
```

Files go into ignored `daily_brief/media/gemini_minis_2026_12_10/`. If downloading fails or usage is not cleared, a fully graphic-based fallback is rendered.

## Silent preview — zero Gemini calls

```powershell
$env:ZENO_EPISODE = "daily_brief/episodes/gemini_minis_2026_12_10.json"
$env:ZENO_PREVIEW = "1"
$env:ZENO_SILENT = "1"
try {
    uv run manim --disable_caching -p -o GeminiMinis_silent.mp4 daily_brief/gemini_minis_2026_12_10.py ZenoGeminiMinisBrief
} finally {
    Remove-Item Env:ZENO_PREVIEW, Env:ZENO_SILENT, Env:ZENO_EPISODE -ErrorAction SilentlyContinue
}
```

## Narration (eight original clips)

```powershell
$env:ZENO_EPISODE = "daily_brief/episodes/gemini_minis_2026_12_10.json"
try {
    uv run --env-file .env python daily_brief/prepare_audio.py
} finally {
    Remove-Item Env:ZENO_EPISODE -ErrorAction SilentlyContinue
}
```

The narration script is resumable and generates at most eight new clips per run. Audio files and keys remain local. The final narration duration determines the actual video length, and the visuals follow each WAV beat.

## Full-resolution render (1080 x 1920, 30 fps)

```powershell
$env:ZENO_EPISODE = "daily_brief/episodes/gemini_minis_2026_12_10.json"
Remove-Item Env:ZENO_PREVIEW, Env:ZENO_SILENT -ErrorAction SilentlyContinue
try {
    uv run manim --disable_caching -p -o GeminiMinis_1080x1920.mp4 daily_brief/gemini_minis_2026_12_10.py ZenoGeminiMinisBrief
} finally {
    Remove-Item Env:ZENO_EPISODE -ErrorAction SilentlyContinue
}
```

Check the final MP4 for legibility on a phone, Zeno's position, actual imagery rights, narration-to-graphics timing, clip transitions, and whether logos or UI images are too small. **The Manim render has not yet been visually executed or reviewed** in the authoring environment.

## Suggested upload

**Title:** Google Just Introduced AI Coworkers?! 🤖 | Zeno's Brief #Gemini #AI #Shorts

**Description:** Google announced a phased global expansion of Gemini agent for businesses on December 9, 2026, and introduced specialized AI coworkers called minis in preview. See how these agents could help with inbox tasks, meetings, and team workflows—with human approvals and access limits. Sources: official Google Workspace and Google Cloud links above. Learn With Obscure — Zeno's Brief.
