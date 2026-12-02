# Zeno Tech Scout V14: voiceover revision and editorial sync

**Status: edited dialogue specification; the review MP4 still contains V10's temporary audio.** Do not publish the V14 review as the final YouTube master.

The new video editor is **picture-first**: use the screen recording and the actual action on screen to determine where each line starts, instead of forcing a finished take to fit mismatched footage. Regenerate the original voices: youthful masculine Obscure and youthful feminine Zeno Sensei. Keep the established dialogue personalities.

## Correct the concept sequence

1. Introduce `fetch_news(feed_url, source_name)` while the signature, TechCrunch and The Verge are visible. Show the `try/except httpx.HTTPError` around each publisher call when discussing request failure.
2. **Deduplication** belongs to the `remove_duplicates` implementation and its `seen_links = set()` logic. Avoid any visible `calendar.timegm` entry until the publication-date/sort section.
3. Present `calendar.timegm(entry.published_parsed)` with its missing-value fallback during UTC timestamp narration. Next, show the `published_timestamp` descending sort.
4. For the API key, keep the **Explorer visible** when the `.env` file and Python module are created. Show that credentials stay outside Git.
5. The first Gemini test deliberately has the keyword shortlist **commented out** so the model sees general technology stories, including unrelated shopping deals. Explain that the model assesses **AI-news relevance of the headline**, not merely whether an AI company is named.
6. The actual unrelated feed examples include **Black Friday/Cyber Monday shopping headlines**. Use those instead of the invented espresso-grinder item.
7. Show that **headline-only** classification marked the OpenAI–Apple lawsuit `Relevant: False`. Then show adding `summary` to both article capture and Gemini input; the initial `KeyError` occurs because summary was missing from the dictionary, fixed by storing it and using `article.get("summary", "")`.
8. Re-run with **title + summary** and show the lawsuit returning to the shortlist with Claude and Sakana AI. Explain that improved topical classification does not replace source verification.

## Replacement dialogue (timing targets, not strict limits)

| V10 approximate cue | Speaker | Proposed new line |
| --- | --- | --- |
| 05:30–05:39 | Zeno Sensei | “For this test, we've temporarily commented out our keyword filter. Gemini now judges a range of technology headlines, including stories that aren't about AI.” |
| 05:39–05:44 | Obscure | “So it's seeing all the shopping stories too?” |
| 05:44–05:54 | Zeno Sensei | “Yes. A retail deal should be easy to reject, but a legal dispute involving OpenAI can still matter to the AI industry, even if the headline sounds like business news.” |
| 05:59–06:07 | Obscure | “Claude, AI models… and Black Friday deals? Zeno Sensei, did our scout become a bargain hunter?” |
| 06:07–06:14 | Zeno Sensei | “These are real results from general tech feeds. We want Gemini to explain why each candidate is or isn't useful for our AI news audience.” |
| 06:14–06:19 | Obscure | “If a Black Friday deal starts writing Java, call me immediately.” |
| 07:34–07:40 | Obscure | “An AI news scout recommending shopping bargains. Very sophisticated.” |
| 08:57–09:01 | Obscure | “So no autonomous Black Friday shopping advisor? Tragic.” |

Preserve or refine the **6:23–8:24** dialogue that actually explains the title-only false negative, the summary update, missing-summary bug, safe fallback, and successful contextual rerun. Do not skip these steps.

## Finishing instructions

Re-record/re-synthesize the approved character voices; do not simply re-label subtitles while the old audio says something else. Time-stretch the footage or hold the completed code frame as needed, not the speech. Rebuild cue timings and captions from the new voice tracks. Read the entire exported sequence with the recording to identify premature code reveals, large or cropped UI panels, and weak jokes.

Keep the original character PNGs from `assets/characters/student_chibi.png` and `assets/characters/robot_mentor.png`; do not create new stand-ins, modify the mascot designs, or crop their faces from video screenshots.

The current V14 video is **a visual editorial review**, not an approved narration master.
