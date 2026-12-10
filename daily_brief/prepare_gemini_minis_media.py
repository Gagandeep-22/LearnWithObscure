"""Opt-in download of official Google launch visuals for the Dec 10 Brief.

Saves to the repository's ignored media/ directory. Screenshots remain genuine
and are credited on screen; no third-party image assets are committed to GitHub.
Check image reuse rights for your intended upload before publishing.
"""
from pathlib import Path
from urllib.request import Request, urlopen

MEDIA = Path(__file__).resolve().parent / "media" / "gemini_minis_2026_12_10"
IMAGES = {
    "workspace_launch.png": "https://storage.googleapis.com/gweb-cloudblog-publish/images/28390_Sobi_Blog-Graphics_2436x1200_2_1.max-2500x2500.png",
    "cloud_launch.png": "https://storage.googleapis.com/gweb-cloudblog-publish/images/12_9_hero_slides_2.max-2500x2500.png",
    "gmail_ai_inbox.png": "https://storage.googleapis.com/gweb-cloudblog-publish/images/01_Start_on_tasks_from_the_inbox_-_poster.max-2200x2200.png",
    "schedule_meeting.png": "https://storage.googleapis.com/gweb-cloudblog-publish/images/02_Schedule_meetings_-_poster.max-2200x2200.png",
    "gemini_admin_console.png": "https://storage.googleapis.com/gweb-cloudblog-publish/images/Admin_console_for_Gemini.max-2200x2200.png",
}


def main():
    MEDIA.mkdir(parents=True, exist_ok=True)
    for name, url in IMAGES.items():
        target = MEDIA / name
        if (target.is_file() and target.stat().st_size > 1000
                and target.open("rb").read(8) == bytes.fromhex("89504e470d0a1a0a")):
            print("Cached:", name)
            continue
        try:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(req, timeout=30) as response:
                data = response.read(18_000_001)
            if len(data) > 18_000_000 or not data.startswith(bytes.fromhex("89504e470d0a1a0a")):
                raise ValueError("Not a valid <=18MB PNG")
            tmp = target.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(target)
            print("Downloaded:", name, f"({len(data)} bytes)")
        except Exception as exc:
            print("Could not download:", name, type(exc).__name__)
            # The video automatically falls back to original drawn graphics.
    print("Done. Images live in ignored local media; review rights before publishing.")


if __name__ == "__main__":
    main()
