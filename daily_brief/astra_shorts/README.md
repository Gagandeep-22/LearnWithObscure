# GPT-6.3 Astra Shorts | Learn With Obscure

The five vertical edits reuse the illustrations, host animations, narration and sound from Astra Showcase v7. The output is 1080 x 1920 H.264/AAC at 24 fps. The original animation changes at 12 fps. Long spoken lines are broken into phrases using approximate timing based on their word counts. Each video ends with Zeno Sensei saying "Want to see what else people have created with GPT-6.3 Astra? Check out the full video on our YouTube channel!" Her mouth animates with the measured speech energy.

## Render using your existing Gemini final video

Open PowerShell in the LearnWithObscure repository root after pulling main. Ensure uv, FFmpeg and FFprobe are on PATH. If using the standalone ZIP, change into the extracted Astra_Shorts_V3 folder and use .\shorts.py in the commands below.

```powershell
uv run --env-file "C:\Users\gagan\Downloads\Astra_Opening_Source\environment\.env" daily_brief/astra_shorts/shorts.py --source "C:\Users\gagan\Downloads\Astra_Opening_Source\Astra_Showcase_Final.mp4"
```

Adjust the source path if your repository lives elsewhere. The script finds `dialogue.txt`, `narration.py` and the existing `voices` folder beside the final MP4. If the video is stored in another folder, provide `--project "C:\path\to\Astra_Opening_Source"`. The script reads the cached WAVs to reconstruct the timing of the exact final episode. The editor reuses all existing episode dialogue and records only the shared outro with the original Gemini Leda voice. It uses the existing GEMINI_API_KEY in your ignored environment/.env. The single new take is cached in the Astra project voices folder and reused for every Short and rerender. The final MP4 and voice cache must match the dialogue and the original v7 build recipe. If your source timing is different, provide a matching `--timings` JSON file. Use --cta-wav with a prerecorded WAV to bypass speech generation, or --offline-cta for a free-voice test.

The output appears in daily_brief/astra_shorts/exports (or exports inside the extracted standalone folder). Render one file by adding `--only 1`, `--only 2`, ... or `--only 5`.

## Render from the saved preview

```powershell
uv run daily_brief/astra_shorts/shorts.py --source "C:\path\to\Astra_Showcase_v7.mp4"
```

The preview uses its original free offline voices and a matching SLT (or installed Windows female) outro. The included preview_timing.json is specific to the saved 515.25-second v7 file. The finished export using Gemini may have different durations.

## Publishing

Suggested Shorts titles:

1. How AI Helped Recreate a Building Lost in 1966
2. Can GPT-6.3 Astra Tell If a Tennis Ball Is In or Out?
3. Can AI Catch a Detail You Missed?
4. This AI Made a Video Without Being Asked?
5. Does Giving GPT-6.3 Astra More Time Improve Its Results?

Use the published full episode as the related video for each Short, so viewers can navigate directly to it. The CTA is a spoken and on-screen invitation. The button is visual only. Review the spoken audio and caption timing before posting.

Fonts: Space Grotesk and Manrope, SIL Open Font License files included in fonts/.
