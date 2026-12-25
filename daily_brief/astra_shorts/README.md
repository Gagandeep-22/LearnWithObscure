# GPT-6.3 Astra Shorts | Learn With Obscure

The five vertical edits reuse the illustrations, host animations, narration and sound from Astra Showcase v7. The output is 1080 x 1920 H.264/AAC at 24 fps. The original animation changes at 12 fps. Long spoken lines are broken into phrases using approximate timing based on their word counts. Each video ends with Zeno Sensei saying "Want to see what else people have created with GPT-6.3 Astra? Check out the full video on our YouTube channel!" Her mouth animates with the measured speech energy.

## Render using your existing Gemini final video

Open PowerShell in the LearnWithObscure repository root after pulling main. Ensure uv, FFmpeg and FFprobe are on PATH. The original Astra project and its voice cache are optional. You only need the original, untrimmed full video (with its existing landscape captions), and your local LearnWithObscure .env with GEMINI_API_KEY.

Use the actual file path on your PC:

```powershell
uv run --env-file ".env" daily_brief/astra_shorts/shorts.py --source "C:\path\to\Astra_Showcase_Final.mp4" --gemini-cta
```

Or open a file picker in PowerShell so you do not have to type the path:

```powershell
Add-Type -AssemblyName System.Windows.Forms
$picker = New-Object System.Windows.Forms.OpenFileDialog
$picker.Title = "Choose the full Astra episode"
$picker.Filter = "MP4 video (*.mp4)|*.mp4"
if ($picker.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) {
    uv run --env-file ".env" daily_brief/astra_shorts/shorts.py --source $picker.FileName --gemini-cta
}
```

The editor scans the burned-in title and caption changes to align all 23 chapters and every spoken turn. It verifies that their order and caption counts match the original episode. This works with different speech durations. It saves detected_timing.json in the output directory and stops if the sequence cannot be identified. Use --timings with a matching timing JSON if necessary.

All narration from the original MP4 is reused. Only the shared CTA is synthesized using Gemini Leda. The new take is cached in the ignored .cache/voices directory under astra_shorts. If the original project still exists, use --project to reuse its existing outro cache. No full-episode speech files or new full-episode TTS calls are needed. Use --cta-wav with a prerecorded WAV to bypass speech generation, or --offline-cta for a free-voice test.

The output appears in daily_brief/astra_shorts/exports. Render one file by adding --only 1, --only 2, ... or --only 5. If using the standalone ZIP, change into the extracted Astra_Shorts_V4 folder and use .\shorts.py instead.

## Render from the saved offline preview

```powershell
uv run daily_brief/astra_shorts/shorts.py --source "C:\path\to\Astra_Showcase_v7.mp4" --offline-cta
```

## Publishing

Suggested Shorts titles:

1. How AI Helped Recreate a Building Lost in 1966
2. Can GPT-6.3 Astra Tell If a Tennis Ball Is In or Out?
3. Can AI Catch a Detail You Missed?
4. This AI Made a Video Without Being Asked?
5. Does Giving GPT-6.3 Astra More Time Improve Its Results?

Use the published full episode as the related video for each Short, so viewers can navigate directly to it. The CTA is a spoken and on-screen invitation. The button is visual only. Review the spoken audio and caption timing before posting.

Fonts: Space Grotesk and Manrope, SIL Open Font License files included in fonts/.
