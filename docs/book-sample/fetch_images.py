"""Download the sample spreads' full-size pictures into build/book-sample/img/.

Commons limits downloads (HTTP 429, "retry-after: 600"). If that happens, stop, wait ten
minutes and run it again: files already here are skipped.
"""
import glob, subprocess, time
from pathlib import Path
import yaml
from PIL import Image

REPO = Path(__file__).resolve().parents[2]
IMG = REPO / "build" / "book-sample" / "img"
IMG.mkdir(parents=True, exist_ok=True)
AGENT = "HistoryOfSpaceflight/1.0 (https://kalinflash.com)"

# file prefix -> (event id, positions in its media list on 2026-12-23)
PICTURES = {
    "gagarin61": ("1961-04-12-gagarin-vostok-1", [2, 11]),
    "apollo68": ("1968-12-24-apollo-8-earthrise", [0, 2, 4]),
    "apollo70": ("1970-04-13-apollo-13", [0, 3, 4, 5, 9, 10, 14, 16, 17, 18]),
    "mariner74": ("1974-03-29-mariner-10-mercury", [0, 1]),
    "apollo75": ("1975-07-17-apollo-soyuz-handshake", [0, 3]),
}
# Not from the data: NASA's own scan of the Blue Marble (the data has the Commons copy), and
# an icicle photo that isn't in the data yet.
EXTRA = {
    "blue72-0": "https://images-assets.nasa.gov/image/as17-148-22727/as17-148-22727~orig.jpg",
    "ice86": "https://images-assets.nasa.gov/image/51L-10147/51L-10147~orig.jpg",
}

def fetch(name, url):
    out = IMG / f"{name}.jpg"
    if out.exists():
        return
    done = subprocess.run(["curl", "-sSf", "--max-time", "120", "-A", AGENT, "-o", str(out), url])
    print(name, "ok" if done.returncode == 0 else "FAILED")
    if "wikimedia" in url:
        time.sleep(5)

events = {}
for path in glob.glob(str(REPO / "data/events/*.yaml")):
    data = yaml.safe_load(open(path))
    for event in data if isinstance(data, list) else data.get("events", []):
        events[event["id"]] = event
for prefix, (event_id, positions) in PICTURES.items():
    for i in positions:
        fetch(f"{prefix}-{i}", events[event_id]["media"][i]["url"])
for name, url in EXTRA.items():
    fetch(name, url)

# The film strip's Moon needs black on both sides to fill a wide frame.
moon = Image.open(IMG / "apollo70-9.jpg").convert("RGB")
wide = Image.new("RGB", (int(moon.height * 3.9 / 2.75), moon.height))
wide.paste(moon, ((wide.width - moon.width) // 2, 0))
wide.save(IMG / "moon.jpg", quality=92)
