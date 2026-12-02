# Zeno Tech Scout V16 — narration corrections grounded in recorded footage

**Status:** Proposed revised dialogue; **not yet recorded**. V16's picture editor still uses the V10 reference audio. Never claim the new dialogue is audible in the video until the actual Achird/Leda voice clips have been regenerated, timed, and remuxed.

Use the creator-approved Learn With Obscure voices:
- Obscure: youthful masculine (configured as `Achird`).
- Zeno Sensei: youthful feminine (configured as `Leda`).

## Timeline: what the original recorded demo actually shows

| V15 cue | Video time | Actual original recording | Narration intention |
| --- | --- | --- | --- |
| 42–43 | 04:12–04:29 | 1280–1305s | Create `.env`, type `GEMINI_API_KEY=your_api_key` placeholder. Never expose a real secret. |
| 44–46 | 04:29–04:49 | 1304s / 1344–1407s | Explain ignored credentials, then move into `ai_classifier.py` and `is_relevant/reason` schema. |
| 50–53 | 05:08–05:30 | 1507–1560s | First structured Gemini classification demonstration; does not prove editorial usefulness. |
| 54–57 | 05:30–05:59 | 1659–1727s | Expand from a single positive test into messy general tech feeds. Explain temporarily disabled keyword pre-filter. Do *not* imply summary was already wired into the model. |
| 58–61 | 05:59–06:23 | 1877–1922s | Actual Black Friday/Cyber Monday shopping headlines, model rejects irrelevant ones. **No coffee-grinder headline actually appears.** |
| 62–64 | 06:23–06:47 | 1947s | The OpenAI–Apple lawsuit is marked `Relevant: False` using the headline alone. |
| 65 | 06:47–06:58 | 2010s | Actual function `classify_article(title, summary="")` and prompt with Title **and** Summary. |
| 66 | 06:58–07:07 | 2170s | `KeyError: 'summary'` appears after caller tries `article["summary"]`. |
| 67–68 | 07:07–07:24 | 2194–2200s | Add `summary` to the `fetch_news()` article dictionary using `entry.get("summary", "No Summary")`. |
| 69–76 | 07:24–08:20 | 2210–2379s | Retrieve a larger sample, keyword-shortlist, call Gemini with title + summary, and review results. |
| 77–79 | 08:20–08:43 | ~2379s | The OpenAI–Apple lawsuit returns alongside Claude/Sakana AI results; human editorial verification is still needed. |

## Suggested replacement lines

These lines **replace**, rather than run on top of, the old narration. The final voiceover must be aligned to the correct source frames; the cue times above are targets, not immutable requirements.

**Cue 54, Zeno (~9s):** “One positive test isn't enough. Let's try real tech headlines. For this test, I've commented out our simple AI-keyword filter so Gemini sees the whole mix.”

**Cue 55, Obscure (~5s):** “Even stories that have nothing to do with AI? This could get interesting.”

**Cue 56, Zeno (~10s):** “Exactly. Our question is whether each story suits an AI-news audience. That's more specific than checking for an AI company name, and we still need to fact-check the results.”

**Cue 57, Obscure (~5s):** “So our scout does the first screening, and we're the editors. I like that job.”

**Cue 58, Obscure (~8s):** “Now we're getting real stories! Claude, AI models... and Black Friday shopping deals? Did our AI scout become a bargain hunter?”

**Cue 59, Zeno (~8s):** “General technology feeds also include ordinary gadget sales and shopping news. That's expected. We ask Gemini which headlines actually fit our AI focus.”

**Cue 60, Obscure (~5s):** “If those Black Friday deals start writing Java, let me know.”

**Cue 61, Zeno (~4s):** “That would certainly be worth investigating.”

**Cue 62, Obscure (~9s):** “Hold on! Gemini rejected the OpenAI and Apple lawsuit. But that story matters to the AI industry. Why is it marked irrelevant?”

**Cue 63, Zeno (~9s):** “The model saw only the headline. A lawsuit may sound like generic business news without context about what happened and how it could affect AI products.”

**Cue 64, Obscure (~6s):** “So a neat true-or-false answer can still be missing the bigger picture?”

**Cue 65, Zeno (~11s):** “Exactly. Watch the classifier: I’m adding a summary argument and sending both the title and summary in Gemini's prompt. That gives the model more context before it decides.”

**Cue 66, Obscure (~9s):** “Title and summary. Got it! Wait—KeyError, summary? We asked for information our article dictionary doesn't have!”

**Cue 67, Zeno (~11s):** “Good catch. Our RSS reader stored the title, link, date and source, but not the summary. We add it to the article record with entry dot get and a safe fallback.”

**Cue 68, Obscure (~6s):** “Like handling a missing field in Java. Now each article can carry its own summary.”

**Cue 69, Zeno (~10s):** “Now we'll fetch a larger sample, remove duplicate links, sort newest first, and use our quick keyword shortlist before calling Gemini with title plus summary.”

**Cue 70, Obscure (~6s):** “Good. Our news scout should report AI stories, not recommend Black Friday bargains.”

**Cue 72, Obscure (~6s):** “Gemini gets both title and summary this time. Will the lawsuit finally make the shortlist?”

**Cue 77, Zeno (~6s):** “It does. The added context helps Gemini recognize the possible AI-industry impact. We still verify the article before publishing.”

## Production/QA requirements

1. Use the true original transparent character assets `assets/characters/student_chibi.png` and `assets/characters/robot_mentor.png`. Do not substitute screenshot crops.
2. Generate dialogue audio using the approved character voices. Keep all original audio clips untouched where no dialogue changed.
3. Recompute subtitle text and clip timing from the *new* spoken audio. Do not show revised subtitles over contradictory old narration.
4. If the new lines change overall duration, explicitly retime/hold the matched recording scenes. Do not silently force everything back to V10's total runtime.
5. Review the transition from a headline-only false negative to the classifier and summary dictionary changes on a complete video playback.
6. For intro and outro, use the V16 filled process-diagram bookends but avoid inventing facts or altering mascot designs.

**Never share real API keys**, including accidentally through captured VS Code screens, uploaded media, source control, or a subtitle overlay. Use only an illustrative placeholder.
