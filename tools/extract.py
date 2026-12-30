"""Split upstream YES-NO.html without rewriting its renderer or asset numbers."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "pages" / "yesno"
LOADER = """
<link id="yes-data" rel="alternate" type="application/json" href="./yes.json">
<link id="no-data" rel="alternate" type="application/json" href="./no.json">
<script src="./engine.js"></script>
<script>
async function loadAsset(id) {
  const response = await fetch(document.getElementById(id).href)
  if (!response.ok) throw Error('无法加载表情素材，请刷新页面')
  return response.json()
}
Promise.all([loadAsset('yes-data'), loadAsset('no-data')])
  .then(assets => startYesNo(assets, true))
  .catch(error => { document.getElementById('msg').textContent = error.message })
</script>
</html>
"""


def write(path, text):
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def extract(path):
    source = path.read_text(encoding="utf-8")
    html, script = source.split("<script>", 1)
    script = script.split("</script>", 1)[0]
    line = next(
        line for line in script.splitlines() if line.startswith("const original=")
    )
    payload = line.removeprefix("const original=")
    # Preserve numeric literals, including signed zeros, byte for byte.
    decoder = json.JSONDecoder()
    yes, end = decoder.raw_decode(payload, 1)
    no, stop = decoder.raw_decode(payload, end + 1)
    if [yes["nm"], no["nm"]] != ["04_correct", "05_wrong"] or payload[stop:] != "]":
        raise ValueError("Unexpected asset layout")
    DEST.mkdir(parents=True, exist_ok=True)
    write(DEST / "yes.json", payload[1:end])
    write(DEST / "no.json", payload[end + 1 : stop])
    script = script.replace(line + "\n", "")
    entry = "update();requestAnimationFrame(frame)"
    if script.count(entry) != 1:
        raise ValueError("Upstream entry point changed")
    engine = script.replace(
        entry,
        "if (interactive) { "
        + entry
        + " }\nelse return { setCode, apngButton, get ready() { return ok }, setSave(fn) { save = fn } }",
    )
    write(
        DEST / "engine.js",
        "// YES/NO by 0x03A6 · MIT · see LICENSE\nfunction startYesNo(original, interactive) {\n"
        + engine.rstrip()
        + "\n}",
    )
    write(DEST / "index.html", html + LOADER)
    titles = next(
        line for line in script.splitlines() if line.startswith("const cnTitles=")
    )
    names = re.findall(r"'([^']+)'", titles)
    samples = next(
        line for line in script.splitlines() if line.startswith("const samples=")
    )
    values = re.findall(
        r"""(?:'[^']+'|"[^"]+")\s*:\s*("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')""", samples
    )
    scripts = [json.loads('"' + v[1:-1] + '"') for v in values]
    templates = dict(zip(names, scripts, strict=True))
    if len(templates) != 16:
        raise ValueError("Unexpected template count")
    write(
        ROOT / "yesno" / "templates.json",
        json.dumps(templates, ensure_ascii=False, indent=2),
    )


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
