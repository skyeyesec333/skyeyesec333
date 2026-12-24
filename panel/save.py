"""Saves freshly drawn panels under a new name and points the README at them. Usage: save.py <folder of drawn panels>

GitHub keeps serving its stored copy of a replaced picture for up to five minutes; a new name shows at once.
The previous set stays for one more scan, for anyone who still has the older page open.
"""
import hashlib, re, sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
new = {p.stem: p.read_text() for p in Path(sys.argv[1]).glob("activity*.svg")}
assert len(new) == 4, "expected four panels"
tag = hashlib.sha256("".join(new[k] for k in sorted(new)).encode()).hexdigest()[:8]

readme = ROOT / "README.md"
text = readme.read_text()
current = set(re.findall(r"images/(activity[\w-]*(?:\.\w+)?\.svg)", text))
assert len(current) == 4, "README should show four panels"
if f"activity.{tag}.svg" in current:
    sys.exit(print("no change"))
for old in (ROOT / "images").glob("activity*.svg"):
    if old.name not in current:
        old.unlink()
for name, svg in new.items():
    (ROOT / "images" / f"{name}.{tag}.svg").write_text(svg)
text = re.sub(r"images/(activity[a-z-]*)(?:\.\w+)?\.svg", rf"images/\1.{tag}.svg", text)
readme.write_text(text)
print("saved", tag)
