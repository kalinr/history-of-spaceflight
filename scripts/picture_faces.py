#!/usr/bin/env python3
"""
Where the faces are in the site's pictures, so an event page's opening doesn't crop through one or
set words over it (scripts/openings.py). Kept in data/picture-faces.json; each face is a box,
[left, top, width, height] as parts of the picture. A picture with an empty list was looked at and
has none (or none that were found: the finder is an old, simple one).

    pip install opencv-python-headless==4.10.0.84      # OpenCV 5 no longer ships the face finder
    python3 scripts/picture_faces.py                   # looks only at pictures not in the file yet

Run it after adding pictures, once their web copies are in outputs/web/img/, and commit the file
with them. Skipping it breaks nothing: a picture that isn't in the file is cropped a little above
its middle if it's marked as people, at its busiest part if not. GitHub's build doesn't run this.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "outputs" / "web" / "img"
FILE = ROOT / "data" / "picture-faces.json"


def main():
    try:
        import cv2
        finders = [(cv2.CascadeClassifier(cv2.data.haarcascades + name), sure) for name, sure in
                   (("haarcascade_frontalface_alt2.xml", 6), ("haarcascade_profileface.xml", 8))]
        assert not finders[0][0].empty()
    except (ImportError, AssertionError, AttributeError):
        return "Needs OpenCV 4: pip install opencv-python-headless==4.10.0.84"
    known = json.loads(FILE.read_text(encoding="utf-8"))
    small = {f"{f.parent.name}/{f.name}": f for f in sorted(IMG.glob("*/*-800.jpg"))}
    now = {k: known[k] for k in small if k in known}          # pictures that are gone drop out
    new = [k for k in small if k not in known]
    for k in new:
        gray = cv2.imread(str(small[k]), 0)
        h, w = gray.shape
        found = [b for f, sure in finders for b in f.detectMultiScale(gray, 1.1, sure, minSize=(max(24, w // 28),) * 2)]
        kept = []
        for x, y, a, b in sorted(found, key=lambda r: -r[2] * r[3]):      # one box per face
            if not any(p <= x + a / 2 <= p + r and q <= y + b / 2 <= q + s for p, q, r, s in kept):
                kept.append((x, y, a, b))
        now[k] = [[round(float(v), 2) for v in (x / w, y / h, a / w, b / h)] for x, y, a, b in kept[:12]]
    lines = ",\n".join(f"{json.dumps(k, ensure_ascii=False)}:{json.dumps(v, separators=(',', ':'))}" for k, v in sorted(now.items()))
    FILE.write_text("{\n" + lines + "\n}\n", encoding="utf-8")
    print(f"{len(new)} new pictures looked at, {sum(bool(now[k]) for k in new)} with faces; {len(now)} in the file")


if __name__ == "__main__":
    sys.exit(main())
