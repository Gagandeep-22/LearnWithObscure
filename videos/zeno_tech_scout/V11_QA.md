# Zeno Tech Scout V11 — render review and publication checklist

A full V11 **review cut** was rendered in the conversation workspace from the original November 29, 2026 source recording with V10's unchanged temporary narration. It is not a released master and the finished MP4 is intentionally not committed to Git.

- Video: 1920 × 1080 at nominal 30 fps, H.264 video + AAC audio.
- Duration: 561.281 seconds (9:21.281).
- 80 timeline-mapped instructional segments, plus opening and closing.
- Both original characters are represented in the dialog panel throughout the main tutorial.
- Visual spot checks at 70 and 490 seconds confirmed code/terminal and dialogue captions appeared together.
- FFmpeg full decode returned zero, **but** DTS non-monotonic warnings appeared at segment joins. A re-encode with continuous timestamps remains required.
- This local export used original mascot imagery cropped from the older V10 opening, because canonical PNGs were not available as local binary files. For a final render, use the unmodified canonical character PNGs present in the repo.
- Narration is temporary; no approved final voice recording was available.
- Some source time compression is pronounced; a full editorial watch and cue-by-cue check remains necessary.

**NOT YOUTUBE-READY YET:** Replace the temporary voices, inspect all 80 cues against actual on-screen commands, review the entire cut and audio, confirm public source/secret hygiene, and produce a clean constant-frame-rate master without timestamp warnings. Do not claim this passed a final human review.

Repo inputs: `edit_v11.py`, `v11_shot_map.csv`. Video output is available in the conversation as `Zeno_Tech_Scout_V11_1080p_Review.mp4`.