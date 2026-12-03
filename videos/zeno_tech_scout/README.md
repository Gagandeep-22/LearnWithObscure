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

## V12 — alignment refinement (December 1, 2026)

Following creator review, V12 corrects the function-argument/deduplication
and publication-date/calendar sections and the final testing/result reveal.

- Frames remain locked to the existing 80 spoken narration cues, with 15,071
  coding frames + 632 intro frames + 1,136 outro frames (16,839 total).
- During explanations and jokes, a held source frame replaces premature typing.
  Calendar/timestamp source code is not introduced until the calendar dialogue.
- The Gemini call is held before the final test, and the OpenAI–Apple result is
  visible during the spoken reaction to it.
- The H.264 concat now uses `setts=pts=N*512:dts=N*512:duration=512`
  for a **true continuous 30 FPS timeline**, fixing the approx. 2.7-second V11
  video timestamp mismatch against the narration master.
- The resulting review export was inspected at representative calendar,
  argument, and final-result timestamps and passed a full FFmpeg decode;
  video is exactly 561.300 seconds, audio 561.281 seconds.

Inputs: [edit_v12.py](edit_v12.py), [v12_shot_map.csv](v12_shot_map.csv).
Review asset: `Zeno_Tech_Scout_V12_1080p_Refined_Review.mp4`
(available in the ChatGPT conversation, **not committed** because of size).

From the repository root with the original recording and V10 review downloaded:

```powershell
uv run --with pillow python videos/zeno_tech_scout/edit_v12.py --source "C:\path\to\original-recording.mp4" --reference "C:\path\to\Zeno_Tech_Scout_V10_Live_Footage_Sync_Review.mp4" --output "C:\path\to\Zeno_Tech_Scout_V12_1080p.mp4"
```

**Publication gate still open:** the V10/V12 audio is temporary, not the
creator-approved voices. Re-render using the approved voices and do an
end-to-end listening/visual review before publishing. The existing technical
decode check is not a substitute for that editorial approval.

## V12 review corrections — December 2, 2026

Four creator-requested changes are tracked in the updated [v12_shot_map.csv](v12_shot_map.csv) and [edit_v11.py](edit_v11.py):

1. Show an unobtrusive **Windows uv installation** card during the early `uv` introduction: `winget install --id=astral-sh.uv -e`, then `uv --version`.
2. During dialogue cues 62–64 (~6:23 to 6:47), hold on **actual source time 1947.0**, when the OpenAI–Apple lawsuit classifier output is already complete and clearly says `Relevant: False`. Do not scroll past this result during the discussion.
3. In cue 71 (~7:40 to 7:48), advance through the transition to the completed **Step 6** code, then **hold the finished code** for approximately 1.7 seconds instead of freezing during the change. Show the code/editor crop, not the terminal-only crop.
4. The reproducible 1080p main editor resolves mascot images exclusively from **`assets/characters/student_chibi.png`** and **`assets/characters/robot_mentor.png`**. Do not substitute crops from footage, AI approximations, or redesigned characters.

The editor now defaults to `v12_shot_map.csv`. The creator-provided reference video and source recording remain private media files and are not checked into Git.

### Export QA / not yet the upload master

A distinct **V12 720p synchronization review** was rendered with the existing narration and the first three timing/visual corrections. Technical checks passed: 1280×720 H.264, 30fps, AAC, ~9:21 duration, complete video decode, and an **identical audio-stream MD5** compared with V10 (`e432feacefe3473fcd870c9bdf46a58d`). A human final playback and visual check are still recommended.

**Important:** The 720p V12 review **does not contain the final corrected persistent mascot overlays**; it is deliberately labeled a review and is not YouTube-approved. For the release candidate, run `edit_v11.py` using canonical repository assets, then validate the full 1080p render, speech-to-action timing, license/credential hygiene, and replacement of temporary synthetic voice tracks with approved voices. Do not claim this draft is a finished upload master.


## V13 full-width branded review — December 2, 2026

V13 addresses the creator's next review of the original V12 cut (calendar/arguments
desynchronization, tight terminal-only zoom, unexplained coffee-grinder joke,
missing outro, and persistent characters/technical notes).

- **Source alignment:** [v13_shot_map.csv](v13_shot_map.csv) locks all 80 spoken
  coding cues to individual source footage ranges. The source-URL and
  `fetch_news(feed_url, source_name)` explanation now targets the actual
  function/signature and TechCrunch/The Verge source list. Timeout and
  `httpx` HTTP-error handling have source-specific sections.
- **Readability:** [edit_v13.py](edit_v13.py) uses a wider 16:9 capture
  window rather than the earlier narrow, enlarged terminal crop; captions and
  panels occupy separate screen regions. Both Obscure and Zeno Sensei remain
  visible in the coding portions. The editor loads character art from
  `assets/characters/` by default rather than inventing replacement characters.
- **Humor clarity:** the espresso-grinder gag is accompanied by a prominent
  *illustrative, not a real RSS headline* label. This prevents viewers from
  mistaking the on-screen example for a sourced news item.
- **Outro continuity:** preserve the original approved intro/outro visuals from
  the V10 reference video and retain their audio from the reference track.
  **The last 38 seconds must contain actual video frames**, fixing the
  V12 review's premature picture ending at 8:43.
- **Full-session V13 review render:** rendered at 1920×1080, 30fps, H.264/AAC;
  the completed file contains **16,839 video frames** and runs **561.300s**
  (9:21.3), with audio lasting 561.281s. Full decode with `ffmpeg -xerror`
  succeeded. The video output is a separate conversation download and is not
  checked into Git because of its size.

A regenerated source-driven render script and review assets also accompany the
download in the conversation. Use the native original mascot PNGs in the
repository for any subsequent production export; the conversation review used
existing introductory character illustrations.

**Publication status:** V13 is an *editorial review*, not an approved YouTube
master. The inherited V10 voice track is temporary, so final approved
Obscure/Zeno voice tracks and a subjective end-to-end playback are required
before posting. An end-to-end decode check establishes technical completeness,
not perfection of every visual cue.

## V14 — narrative-first modern picture review (December 2, 2026)

This is a **review video**, not an approved YouTube release. Files:
- [render_v14.py](render_v14.py) — reproducible 1080p rendering code. Invoke from the repository after downloading the original footage and V10 reference audio. Pass the actual repo assets `assets/characters/student_chibi.png` and `assets/characters/robot_mentor.png` for canonical full-body character artwork.
- [v14_shot_map.csv](v14_shot_map.csv) — 80 source-footage mappings, retimed to match the discussed technical concepts.
- [v14_voiceover_revisions.md](v14_voiceover_revisions.md) — **required replacement spoken lines**. The review still carries V10 audio, not these rewritten recordings.

### Review edit changes

- Replaced classroom-style progress bars/lesson counters and oversized sidebars with a dark, modern lower-third, unobtrusive contextual notes, and unobstructed widescreen code.
- Purple is assigned to Obscure; pink to Zeno Sensei. Both character illustrations remain on screen during coding. For a production render use the exact canonical character PNGs in the repository, not screenshots or AI reinterpretations.
- Framed `remove_duplicates` and `seen_links` during deduplication, keeping the early `calendar.timegm` expression outside the focal crop. Show `calendar.timegm` during publication-date and UTC sorting narration.
- Used full-width capture for `.env` creation so VS Code Explorer isn't accidentally cropped.
- Updated the teaching panels to explain the temporarily **commented-out keyword filter**, the mixed generic tech-headline inputs, why a **headline-only** Gemini classification missed the OpenAI–Apple lawsuit, the missing `summary` key and fallback, and the final **title + summary** rerun.
- Replaced the fabricated grinder visual gag with **real Black Friday shopping headlines** visible in the recorded results. The *spoken* grinder jokes still require the voiceover revisions linked above.
- Preserved a full ~38s outro and 9:21.3 overall picture runtime.

### Rebuild

```powershell
uv run --with pillow python videos/zeno_tech_scout/render_v14.py --source "C:\\path\\to\\original-recording.mp4" --reference "C:\\path\\to\\Zeno_Tech_Scout_V10_Live_Footage_Sync_Review.mp4" --map videos/zeno_tech_scout/v14_shot_map.csv --obscure assets/characters/student_chibi.png --zeno assets/characters/robot_mentor.png --output "C:\\path\\to\\Zeno_Tech_Scout_V14_Modern_Edit_Review.mp4"
```

**Export check:** the local review is 1920×1080, H.264, 30fps, 16,839 frames, 561.300s, with AAC narration lasting 561.281s. Full FFmpeg decode passed.

**Publication gate:** Regenerate approved voices and rebuild subtitles, then human-review the actual scene changes and audio before uploading. The video has **not** yet been verified to be perfectly synchronized with rewritten narration, because those new recordings are not present.


## V15 — restore the established Learn With Obscure template (December 3, 2026)

**Creator direction:** Drop the dark V14 presentation redesign. Reuse the established visual identity from `VIDEO_PRODUCTION_TEMPLATE.md`, `src/learnwithobscure/scenes/ai_universe.py` and the DSA episodes. The approved palette is lavender `#E6D9F2`, dark purple `#352044`, purple `#7B3FA1`, lavender `#A987C5`, pink `#FF75AC`, and white. Character drawings must be the **original** `assets/characters/student_chibi.png` and `assets/characters/robot_mentor.png`, never AI variations or screenshot crops.

[render_v15_channel_template.py](render_v15_channel_template.py) applies this style as a presentation-only wrapper around the existing `render_v14.py` source-footage and narration timeline. It uses the full-width VS Code demonstration, a restrained white header, a familiar white dialogue/caption card, small context panels only during meaningful explanations, and the two original mascots. No dark-mode dashboard, lesson count, progress meter, or bulky classroom sidebars. Its render command is in the module's docstring.

**Verification / release gate:** The template module was reviewed against AI Universe / DSA style code and tested using representative setup, deduplication, UTC-date, and non-AI-news frames. It was committed to GitHub. A complete 9:21 V15 export has **not** yet been verified; do not treat the template screenshots or earlier V14 MP4 as a V15 master. V14 still uses temporary dialogue, so voice revisions and a fresh end-to-end synchronization review remain necessary before publishing.

**Design approval (December 3, 2026):** Creator approved the V15 channel-style preview. Keep the established pastel lavender/white/purple/pink template, original character art, simple dialogue card, and demo-focused framing. Do **not** revert to the V14 dark dashboard, counters, progress bars, or screenshot-derived mascot crops. This is a **visual-style approval only**, not approval of the unfinished full export, temporary narration, or synchronization.

### V15 targeted revision — font size + deduplication source timing (December 3, 2026)

The creator approved the lavender/purple V15 style but flagged two issues:

- On Windows, the prior renderer found no Linux fonts and silently used Pillow's tiny default bitmap font. `render_v15_channel_template.py` now selects actual Windows scalable fonts (Segoe UI/Arial), with explicit error instead of a tiny silent fallback. Headers, intro cards, captions, and context panels should now render at intended sizes.
- The previous dedup sequence mistakenly showed later publication-date code. `v14_shot_map.csv` now uses actual source recording **601–607 seconds**, including the **602-second insertion of `remove_duplicates()`**. The editor holds the complete function for the later explanation. `render_v14.py` also shifts the dedicated dedup crop upward so the function is centered rather than terminal or calendar code.

To prevent reuse of cached old cards/segments, V15 now defaults to a distinct `media/zeno_tech_scout/v15_font_dedup_fix_work` work directory (unless explicitly overridden with `--workdir`). **A full V15 revised export is not yet verified**. Retain the established visual style and do not change unrelated dialogue/scenes.

For a fast partial render of just these four affected clips, append `--only 26 27 28 29` to the usual V15 command. Review the generated `media/zeno_tech_scout/v15_font_dedup_fix_work/parts/027.mp4` (scene filenames are zero-padded) before the full 80-scene export. The V15 intro font change is visible only in a full render, not that dedup-only preview.

## V16 — environment placeholder, Gemini context story, and fuller bookends (December 3, 2026)

The creator's next three requests were: show the literal placeholder `GEMINI_API_KEY=your_api_key` being entered into the `.env` file before continuing to `ai_classifier.py`; explain *why* the OpenAI/Apple lawsuit was misclassified and how the `summary` update fixed it; and add more meaningful content to the approved pastel-template intro/outro cards.

**Committed files:**
- [v14_shot_map.csv](v14_shot_map.csv) (the current source-to-cue map, updated without changing the 80 dialogue-frame budgets): cues 42–45 show actual `.env` editing around recording 1298–1305s; cue 65 holds the actual classifier with `classify_article(title, summary="")`; cue 66 holds the actual `KeyError: 'summary'`; cues 67–69 show adding the missing summary field to the RSS article record.
- [render_v16_story_polish.py](render_v16_story_polish.py): retains the approved V15 lavender/white/purple/pink template, adds context-specific annotations for real screenshots, and enriches the previously empty intro/outro with an illustrated connected three-step explanation. Both mascots still use the supplied canonical repo assets.
- [V16_NARRATION_PATCH.md](V16_NARRATION_PATCH.md): **proposed replacement dialogue only**, targeted at the first Gemini result through lawsuit false-negative, context/summaries, and final fix. This is not yet an audio file.

**Current editorial status:** GitHub contains these changes, but there is **no verified final V16 video master**. Running the renderer with the old V10 reference audio produces a *visual review* only. The content between the first Gemini test and the lawsuit, and the coffee-grinder joke, still plays in the original voiceover until the approved Achird/Leda replacement clips are generated, then re-timed with captions. Do not confuse a corrected timeline map or proposed transcript with a synchronized new voice recording.

Render from PowerShell at the repository root (with FFmpeg installed):

```powershell
git pull origin main
uv run --with pillow python videos/zeno_tech_scout/render_v16_story_polish.py `
  --source "$HOME\Videos\2026-11-29 18-33-47.mp4" `
  --reference "$HOME\Downloads\Zeno_Tech_Scout_V10_Live_Footage_Sync_Review.mp4" `
  --map videos/zeno_tech_scout/v14_shot_map.csv `
  --obscure assets/characters/student_chibi.png `
  --zeno assets/characters/robot_mentor.png `
  --output media/zeno_tech_scout/Zeno_Tech_Scout_V16_Review.mp4 `
  --workers 2
```

The script defaults to a **new** work directory `media/zeno_tech_scout/v16_story_polish_work` to avoid reusing V15's stale cached scene images.

**QA gate:** Inspect source-specific screenshot matching, audio/visual alignment, readable heading text, intro/outro transitions and the resulting 1080p output. Re-record the script changes before declaring anything YouTube-ready. Never expose actual API keys in the finished video.


## V17 — editorial recut: HTTP explanation, irrelevant joke removal, code callouts

The creator requested moving the early HTTP-error explanation to the actual `try/except` code, cutting the coffee-grinder joke and irrelevant source scrolling **with their spoken audio**, and emphasizing readable excerpts of important code/output.

The new [render_v17_recut.py](render_v17_recut.py) is an **FFmpeg/Pillow post-edit** applied to the **complete V16 video**, not a rerender of V14/V15 or a rewrite of the narration. It uses the original high-quality screen recording for actual-data magnification panels. The edit:

- Moves original spoken cues **14–15** (website nap / timeout and HTTP failure) to immediately after cue **24**, near the actual publisher-specific `try/except httpx.HTTPError` code. Cues 13 and 16 become adjacent, keeping the initial RSS description focused on fetching/parsing.
- Removes cues **58–61 and 70**, covering the confusing espresso-grinder exchange and scrolling/retail-joke footage. Both the audio and video are removed, and the video jumps from the preceding relevant explanation directly to the actual OpenAI–Apple false-negative result. No contradictory text-only substitutions.
- Keeps the established lavender/white channel template and original Obscure/Zeno artwork already visible in the V16 MP4.
- Adds transparent magnification callouts from actual captured frames (not invented code): `uv add`, HTTP request and exception handler, `remove_duplicates`, lawsuit false-negative result, `classify_article(title, summary)`, `KeyError: summary`, RSS summary extraction, and final results. Callouts do not use new character illustrations or synthetic code samples.
- Splices the video and source audio using whole 30fps frames and exactly **1600 48-kHz audio samples per frame**, preserving synchronization when scenes are reordered. The result is shorter than V16 by the removed cues; do **not** expect a 9:21.3 runtime.

**Important:** This does not generate or claim new dialogue. V16's inherited temporary narration remains everywhere except where original clips are moved or cut. The separately proposed V16 narration replacements remain unrecorded.

Run from the repository root in Windows PowerShell, after `git pull origin main` and a completed V16 rendering:

```powershell
uv run --with pillow python videos/zeno_tech_scout/render_v17_recut.py \`
  --input media/zeno_tech_scout/Zeno_Tech_Scout_V16_Review.mp4 \`
  --source "$HOME\\Videos\\2026-11-29 18-33-47.mp4" \`
  --map videos/zeno_tech_scout/v14_shot_map.csv \`
  --output media/zeno_tech_scout/Zeno_Tech_Scout_V17_Review.mp4
```

For a fast preview of selected callouts, use the same command with `--only 14 15 27 62` and inspect the generated clips in `media/zeno_tech_scout/v17_recut_work/scenes/`. Omit `--only` for the complete output. The V17 script was Python-compiled and sample scenes **14, 15, 27, 62** were rendered and visually inspected using an available earlier 1080p source as a **proxy**. The completed full V16-to-V17 edit still requires local end-to-end video and audio QA before publication.

## V18 — classifier workflow and narration-driven finishing edit

Creator-reviewed V17 visuals are retained. The new [render_v18_story.py](render_v18_story.py) aligns the classification lesson with the source recording. Specifically, it holds the complete `ai_classifier.py` function during the structured-response explanation, shows `from ai_classifier import classify_article` and the headline-based calls inside `news_fetcher.py`, then shows the OpenAI–Apple headline-only false negative, and moves directly to the **title + summary** correction and rerun. The embarrassing missing-summary `KeyError` detour and the unrelated coffee-grinder sequence are omitted. Model identification and light, context-based jokes are added as **new spoken dialogue**, not silent subtitle edits. The video uses the model identifier present in the recorded code: `gemini-3.8-flash`; the narration-generation model may be a separate Gemini TTS model.

V18 changes the narration duration where lines are replaced. Generate **approved Achird (Obscure)** and **Leda (Zeno Sensei)** audio clips in incremental, resumable requests, and then render the final review. All new audio remains under ignored `media/` rather than source control. The renderer takes the original **V16** video as its starting point, **not the already trimmed V17 MP4**, because it needs source cues that V17 has removed/reordered. It applies the V17-style enlarged code/result callouts and a new picture-and-speech edit.

For Windows PowerShell from the repository root:

```powershell
git pull origin main
uv run --env-file .env --with pillow python videos/zeno_tech_scout/render_v18_story.py `
  --input media/zeno_tech_scout/Zeno_Tech_Scout_V16_Review.mp4 `
  --source "$HOME\Videos\2026-11-29 18-33-47.mp4" `
  --map videos/zeno_tech_scout/v14_shot_map.csv `
  --output media/zeno_tech_scout/Zeno_Tech_Scout_V18_Review.mp4 `
  --prepare-audio --max-new 6
```

Repeat the same preparation command until all replacement clips are generated. Then rerun it **without** `--prepare-audio --max-new 6` to export. A separate clip-only test can be run with `--only 43 46 54 55 56 57 65 69` to inspect visual composition without making TTS calls. This creates *individual scene review clips*, not a finished assembled video.

**Editorial status:** Python syntax was checked and affected scene visuals tested against a prior available 1080p review proxy. The committed renderer has **not** yet been used to generate a full V18 master, as the user's V16 source video and final replacement audio are not available for end-to-end verification here. The review must pass audio playback, character/artwork consistency, video continuity and secret-scanning checks before publication.


## Original Obscure Subscribe Moment end screen

Use [add_subscribe_end_screen.py](add_subscribe_end_screen.py) to append a **creator-requested** branded subscribe page to a finished V18 review. The artwork is the existing repository asset `assets/characters/Chibi Creator’s Subscribe Moment.png` (the original Obscure holding a Subscribe sign) and `assets/characters/robot_mentor.png` (Zeno Sensei). The design maintains our approved lavender/white/purple/pink template, uses a large legible Subscribe CTA, and advertises Part Two: fact-checking and ranking headlines.

The card begins around **9:01.279 in the original outro time base**, when the existing Zeno Sensei dialogue says to subscribe, rather than interrupting the technical conclusion. The post-processor retains the MP4's existing audio unchanged. It places a static full-resolution illustration over the original video for the final 601 frames (~20s). This is a review feature, not a published YouTube clickable element.

Preview the art without rendering a video:

```powershell
uv run --with pillow python videos/zeno_tech_scout/add_subscribe_end_screen.py --preview-only
```

After rendering V18 with its own separate narration/audio workflow, apply the end card:

```powershell
uv run --with pillow python videos/zeno_tech_scout/add_subscribe_end_screen.py \`
  --input media/zeno_tech_scout/Zeno_Tech_Scout_V18_Review.mp4 \`
  --output media/zeno_tech_scout/Zeno_Tech_Scout_V18_Subscribe_Review.mp4
```

**QA requirement:** Visually confirm the original transparent PNG, title/sign readability, timing relative to spoken request, correct full-duration audio, and final subscribe page before publishing. This card is source code committed to GitHub; the complete revised render has not been verified in this session.

## V19 — correct zoom evidence and Part Two subscribe outro (December 3, 2026)

After the creator watched the finished V18, two zoom panels were still missing critical code/result rows, and the original outro retained a rejected coffee-grinder joke and generic "what next?" comment request. The prior subscribe-page post-edit did not produce the desired synchronized finale in the creator's reviewed file.

Use [render_v19_polish.py](render_v19_polish.py) as the **single final V18-to-V19** finishing pass. It takes the user's *completed V18 MP4 with its revised spoken dialogue* (V18_Review or V18_Subscribe_Review) and the actual original recording. The following fixes are integrated rather than stacking another separate subscribe postprocessor:

- Correct the scene-69 live RSS close-up from original recording 2197.0s so the `"summary": entry.get("summary", "No Summary")` field is truly legible in the magnified clip.
- Correct the scene-77 result close-up from original recording 2379.5s so the OpenAI–Apple headline and its actual `Relevant: True` classification are visible together. This is real recorded evidence, not synthetic Python/output. These source crops were inspected separately.
- Preserve all video and audio through the original Part Two setup, then cut **before** the obsolete coffee-grinder joke (the original V10 outro at 08:57.621). The following lines are *new* Achird/Leda narration prepared through cached Gemini TTS and fitted to natural speech duration:
  - Obscure: "So we're only halfway there? Subscribe and join us for Part Two, where we finish building our AI news scout!"
  - Zeno: "Exactly. Next time we'll verify sources, rank the strongest stories, and choose a headline for Zeno's Brief."
  - Obscure: "I'll bring the code. You bring a like and a subscribe. Deal?"
  - Zeno: "Deal! See you in Part Two. Keep learning with Obscure!"
- Show a **full-screen branded subscribe card for all newly spoken ending lines**. It uses the repository's canonical `assets/characters/Chibi Creator’s Subscribe Moment.png` illustration and original `assets/characters/robot_mentor.png`, preserving their actual designs, a vivid large SUBSCRIBE graphic, and a Part Two teaser.
- V19's new output defaults to separate `media/zeno_tech_scout/v19_polish_work`, avoiding reuse of stale scene/popup renders. The old subscribe-page standalone postprocessor is **not required** after V19.

Run from the repo root (PowerShell):

```powershell
git pull origin main

# Prepare only the four new voice lines, cached and resumable.
uv run --env-file .env --with pillow python videos/zeno_tech_scout/render_v19_polish.py `
  --prepare-audio --max-new 4

# After "missing: 0", render V19 directly from the completed V18:
uv run --with pillow python videos/zeno_tech_scout/render_v19_polish.py `
  --input media/zeno_tech_scout/Zeno_Tech_Scout_V18_Subscribe_Review.mp4 `
  --source "$HOME\Videos\2026-11-29 18-33-47.mp4" `
  --output media/zeno_tech_scout/Zeno_Tech_Scout_V19_Review.mp4

Start-Process ".\media\zeno_tech_scout\Zeno_Tech_Scout_V19_Review.mp4"
```

For a **no-TTS preview** of both corrected panels plus the subscribe image, pass `--source ... --preview-only`. The prepared PNG previews are saved under `media/zeno_tech_scout/v19_polish_work`.

**Verification:** Renderer code passed Python syntax compilation, and both source crops were extracted from the original recording and visually inspected; the exact missing `summary` field and `Relevant: True` are now visible in enlarged panels. A full V19 video master has **not** been rendered or end-to-end playback verified here because the user's completed V18 MP4 and cached revised voice files are only present on their computer. Ask for their output log/error and do not claim V19 is publication-ready before the final audio/video QA.

## V20 — mascot-only opening until Zeno's Tech Scout reveal

Use [render_v20_intro.py](render_v20_intro.py) as a post-edit after a completed V19 video. This **only** replaces the first 632 frames of video; it copies the existing audio track unchanged and keeps the entire rest of V19 (including the new Subscribe outro). Original approved assets `assets/characters/student_chibi.png` (Obscure) and `assets/characters/robot_mentor.png` (Zeno) are used, not freshly generated character art.

- 00:00–00:06.067: Obscure asks about building an AI agent; show **only both mascots and his question**.
- 00:06.067–00:12.767: when Zeno introduces Tech Scout, reveal the project's fetch → Gemini classify → Zeno's Brief flow.
- 00:12.767–00:16.100: show how this helps choose stories for Zeno's Brief.
- 00:16.100–00:21.067: highlight building the agent's Python brain, then return to existing coding walkthrough.

Windows PowerShell:
```powershell
git pull origin main
uv run --with pillow python videos/zeno_tech_scout/render_v20_intro.py `
  --input media/zeno_tech_scout/Zeno_Tech_Scout_V19_Review.mp4 `
  --output media/zeno_tech_scout/Zeno_Tech_Scout_V20_Review.mp4
Start-Process ".\media\zeno_tech_scout\Zeno_Tech_Scout_V20_Review.mp4"
```
For static preview use `--preview-only` and inspect `media/zeno_tech_scout/v20_intro_work/intro_stage_0.png` and `intro_stage_1.png`. Renderer was syntax checked, original character visuals inspected, and FFmpeg tested against a 22-second 1080p/30fps sample with audio. Full creator V19 video is not available here; final rendering/playback must be done locally.

**Voiceover status:** This V20 edit preserves the existing sound from V19; it **does not regenerate official voiceovers**. The recognized character voice choices are Obscure = Achird and Zeno Sensei = Leda. Some V18/V19 revised lines already use those Gemini TTS voice names; replacing remaining provisional original reference speech throughout the finished film is a separate complete narration replacement/re-timing and audio QC task. Avoid claiming the full V20 audio is already final.

## V21 — reusable feed arguments close-up + final Zeno voice correction

**Creator-requested changes only:** The V20 opening and all approved classroom visuals are retained. During the multi-source refactor (shot-map cues 22–24), [render_v21_final_polish.py](render_v21_final_polish.py) shows one large lavender-framed close-up from the original **575s** screen recording: `fetch_news(feed_url, source_name)`, publisher URLs for TechCrunch/The Verge, and the actual `fetch_news(feed_url, source_name)` invocation. The callout keeps the actual VS Code source pixels and does not invent code.

The final V19 Zeno line incorrectly replied **"Deal!"** to a proposal made to the viewer. V21 uses the established Leda voice to replace **only** that closing audio and matching original-art subscribe card caption with **"See you in Part Two. Keep learning with Obscure!"**. Obscure's preceding like/subscribe joke stays. No other voiceovers are modified.

Windows PowerShell from the repo root:

```powershell
git pull origin main

# Make the one new Zeno Sensei (Leda) voice clip, cached automatically.
uv run --env-file .env --with pillow python videos/zeno_tech_scout/render_v21_final_polish.py `
  --prepare-audio

# Optional: verify the code closeup and final subscribe caption as images.
uv run --with pillow python videos/zeno_tech_scout/render_v21_final_polish.py `
  --source "$HOME\Videos\2026-11-29 18-33-47.mp4" `
  --preview-only

# Apply both changes to the already approved V20 movie.
uv run --with pillow python videos/zeno_tech_scout/render_v21_final_polish.py `
  --input media/zeno_tech_scout/Zeno_Tech_Scout_V20_Review.mp4 `
  --source "$HOME\Videos\2026-11-29 18-33-47.mp4" `
  --output media/zeno_tech_scout/Zeno_Tech_Scout_V21_Review.mp4

Start-Process ".\media\zeno_tech_scout\Zeno_Tech_Scout_V21_Review.mp4"
```

**Dependencies:** Original V20 MP4, original source recording, retained `media/zeno_tech_scout/v19_polish_work/narration` old final Zeno WAV to locate the final audio boundary, original approved channel character artwork in `assets/characters`, and a local private Gemini API key for TTS. The output is not uploaded to GitHub. The code was syntax checked and the exact callout was visually inspected using the original recording, but the complete final V21 video still requires local render/playback verification. V21 changes only one closing voice line and does not by itself regenerate all remaining provisional V10 audio.

## Final official voiceover assembly — 82 Gemini Achird/Leda clips

The full creator-approved V21 movie is assembled with [render_official_final.py](render_official_final.py). This is a **new** script; previous V18/V19/V21 renderers only generated selected voice changes, while `prepare_all_official_voices.py` prepares the full script without muxing it into the video.

First ensure all 82 individual WAV clips exist (Obscure=Achird, Zeno Sensei=Leda):

```powershell
git pull origin main
uv run --with pillow python videos/zeno_tech_scout/prepare_all_official_voices.py --check
# Only if anything remains missing; repeat until Missing: 0:
uv run --env-file .env --with pillow python videos/zeno_tech_scout/prepare_all_official_voices.py --max-new 8
```

Verify the source V21 edit and cached boundaries without making API calls or rendering:

```powershell
uv run --with pillow python videos/zeno_tech_scout/render_official_final.py --check
```

Render from the **approved, complete V21_Clean.mp4** with the actual official voice recordings and matching newly drawn subtitle cards:

```powershell
uv run --with pillow python videos/zeno_tech_scout/render_official_final.py `
  --input media/zeno_tech_scout/Zeno_Tech_Scout_V21_Clean.mp4 `
  --output media/zeno_tech_scout/Zeno_Tech_Scout_Official_Final_Review.mp4
Start-Process ".\media\zeno_tech_scout\Zeno_Tech_Scout_Official_Final_Review.mp4"
```

The assembly rebuilds all cue boundaries using actual recorded voice durations and retains the already-approved multi-source argument popup, source-grounded Gemini code/outputs, mascot-only opening followed by project reveal, and the original Obscure Subscribe-art finale. It writes new subtitles so V10 captions cannot disagree with the official words. It keeps V21 intact. Rendering requires the original V18 revised-voice cache (or corresponding V18 scene clips), plus enough V19/V21 cached audio/scene segments to reconstruct exact approved cue boundaries. It fails safely if this source evidence is unavailable; it never guesses.

**Status:** Code committed; full video output is **not yet locally verified** because the creator's source V21 movie and official WAV clips are on their computer. Review pronunciation, clipping, subtitles, screenshot transitions, music/silence, frame count, runtime, and overall watch-through before considering publication. The rendering command does not call Gemini or generate voices.


## Final HQ correction — HTTP function signature (December 3, 2026)

The upper HTTP handling close-up previously retained the early `def fetch_news()`
screenshot although the lower panel already called the parameterized function.
The official renderer now overlays the matching `fetch_news(feed_url, source_name)`
source crop from the original recording at 575 seconds **only for the HTTP
handling dialogue cues 14–15**. The lower callout, timing, official voiceover,
subtitles, intro, and outro are left as approved. Only the two affected scenes
use a new cache filename, avoiding stale already-rendered video; other HQ
segments can be reused.

Run from the repository root (PowerShell), with the original private screen
recording and approved V21 clean MP4 already present:

```powershell
git pull origin main
uv run --with pillow python videos/zeno_tech_scout/render_official_final.py --check
uv run --with pillow python videos/zeno_tech_scout/render_official_final.py `
  --input media/zeno_tech_scout/Zeno_Tech_Scout_V21_Clean.mp4 `
  --source "$HOME\Videos\2026-11-29 18-33-47.mp4" `
  --output media/zeno_tech_scout/Zeno_Tech_Scout_Official_Final_HQ.mp4 `
  --high-quality
Start-Process ".\media\zeno_tech_scout\Zeno_Tech_Scout_Official_Final_HQ.mp4"
```

The HQ option uses the original 1920×1080/30fps approved project and H.264
libx264 `-preset slow -crf 17`, YUV420p, with 48kHz narration exported to
AAC 192kbps. Native UHD detail is not available from this 1080p source;
upscaling would not recover it. No new Gemini calls are made in this render.
The source frame is an actual recorded state, not artificially fabricated
code. Verify the signature visually in the exported film and watch the whole
output before publishing; the private capture and audio cache are not in Git.
