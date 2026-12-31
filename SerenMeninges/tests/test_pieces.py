"""
The pieces: what every viewer drew for itself, drawn once in the shell (30 Dec 2026).

Fourteen viewers sit on this shell, and thirteen of them already have a .badge, a
.hint, a .field or a .banner of their own. So the promise the pieces are added
under is that NOTHING a viewer has changes the day they land, and that is what
is pinned here:

- every selector in pieces.css begins with .ui- (a piece) or .m- (a meaning)
- every name the shell's script gains begins with ui, and none is a const, let or
  class, which a leaf's own script could not declare again without dying
- the pieces come after the tokens they are built on, and before the leaf's CSS
- the behaviour, run for real under node: a typed number moves its slider and is
  held to the ends and the step; a log shows its last lines and counts the rest
- the specimen renders, and uses every piece
"""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from seren_meninges.viewer import render_shell

VIEWER = Path(__file__).parent.parent / "seren_meninges" / "viewer"
REPO = Path(__file__).parent.parent
PIECES = ["ui-pill", "ui-lamp", "ui-badge", "ui-hint", "ui-banner", "ui-flash", "ui-steps", "ui-bar", "ui-skel", "ui-spin",
          "ui-empty", "ui-log", "ui-modal", "ui-modal-back", "ui-split", "ui-scroll", "ui-well", "ui-row", "ui-row-body",
          "ui-table", "ui-field", "ui-frame", "ui-picks", "ui-pick"]
MEANINGS = ["m-ok", "m-warn", "m-bad", "m-info", "m-hot", "m-idle"]


def _rules(css: str) -> list[str]:
    """Every style rule's selector list, the ones inside @media included; @keyframes left out."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out: list[str] = []

    def walk(lo: int, hi: int) -> None:
        i = lo
        while i < hi:
            brace = css.find("{", i, hi)
            if brace < 0:
                return
            depth, j = 1, brace + 1
            while j < hi and depth:
                depth += css[j] == "{"
                depth -= css[j] == "}"
                j += 1
            prelude = css[i:brace].strip()
            if prelude.startswith("@media"):
                walk(brace + 1, j - 1)
            elif not prelude.startswith("@"):
                out.append(prelude)
            i = j

    walk(0, len(css))
    return out


def test_every_selector_is_a_piece_or_a_meaning():
    css = (VIEWER / "pieces.css").read_text(encoding="utf-8")
    stray = []
    for prelude in _rules(css):
        for sel in (s.strip() for s in prelude.split(",")):
            if sel != ":root" and not sel.startswith((".ui-", ".m-")):
                stray.append(sel)
    assert not stray, f"these would reach into a viewer's own markup: {stray}"
    frames = re.findall(r"@keyframes\s+([\w-]+)", css)
    assert frames and all(f.startswith("ui-") for f in frames), frames


def test_every_piece_and_meaning_is_there():
    css = (VIEWER / "pieces.css").read_text(encoding="utf-8")
    for name in PIECES + MEANINGS:
        assert re.search(r"\.%s(?![\w-])" % re.escape(name), css), f"{name} has no rule"


def test_the_pieces_sit_between_the_tokens_and_the_leaf():
    html = render_shell(brand="X", styles=".leaf-marker { color: red; }")
    tokens, pieces, leaf = html.index("--tint: 5%"), html.index(".ui-pill {"), html.index(".leaf-marker")
    assert tokens < pieces < leaf, "a leaf's own rule must be able to have the last word"
    assert "{{" not in html


def _pieces_js() -> str:
    shell = (VIEWER / "shell.html").read_text(encoding="utf-8")
    start, end = shell.index("// ── the pieces"), shell.index("// ── leaf-supplied tab logic")
    return shell[start:end]


def test_every_name_the_script_gains_begins_with_ui_and_can_be_declared_again():
    js = _pieces_js()
    names = re.findall(r"^(?:async\s+)?function\s+(\w+)", js, flags=re.M)
    assert len(names) >= 9 and all(n.startswith("ui") for n in names), names
    # a leaf's script is one script with the shell's: `const uiModal` there, or here, would stop the page
    assert not re.findall(r"^(?:const|let|class|var)\s+\w+", js, flags=re.M)


_HARNESS = r"""
const listeners = {};
globalThis.document = {
  hidden: false, getElementById: () => ({ addEventListener(){}, classList: { add(){}, remove(){}, toggle(){} } }),
  addEventListener(ev, fn){ (listeners[ev] ||= []).push(fn); }, removeEventListener(){},
  querySelectorAll: () => [], querySelector: () => null,
};
globalThis.localStorage = { getItem: () => "", setItem(){}, removeItem(){} };
globalThis.window = { scrollX: 0, scrollY: 0, scrollTo(){} };
globalThis.Event = class { constructor(type){ this.type = type; } };
//SHELL//
const out = {};
out.hold = [uiHold(317, 100, 1000, 50), uiHold(5000, 100, 1000, 50), uiHold(-3, 0, 100, 1), uiHold(0.26, 0, 1, 0.1), uiHold(7, 0, 100, 0)];

// a slider and its box, as the shell finds them from an event's target
const heard = [];
// a control's value is always text, whatever is put in it
const control = (first, more) => { let v = String(first); return Object.assign({ get value(){ return v; }, set value(x){ v = String(x); } }, more); };
const range = control("300", { min: "100", max: "1000", step: "50", dispatchEvent(e){ heard.push(e.type); } });
const box = control("300", {});
const field = { querySelector: s => s.includes("range") ? range : box };
range.closest = box.closest = () => field;
const fire = (ev, target) => listeners[ev].forEach(fn => fn({ target }));
box.value = "317"; fire("input", box);
out.typed = [range.value, box.value, heard.length];          // the slider follows at once; the box is left as typed
fire("change", box);
out.settled = [range.value, box.value, heard.slice()];        // held to the step, and the slider's listeners are told
box.value = "5000"; fire("change", box); out.past_the_end = [range.value, box.value];
box.value = ""; fire("input", box); out.emptied = range.value;   // nothing typed yet: the slider stays
fire("change", box); out.emptied_settled = box.value;
range.value = "450"; fire("input", range); out.dragged = box.value;
fire("input", { closest: () => null }); fire("click", { closest: () => null });   // somewhere else on the page: not ours

const lines = Array.from({ length: 100 }, (_, i) => "line " + (i + 1));
const a = uiLogSlice(lines, 40, 40), b = uiLogSlice(lines, 80, 40), c = uiLogSlice(lines, 120, 40), d = uiLogSlice([], 40, 40);
out.log = [[a.shown, a.left, a.more, a.text.split("\n")[0], a.text.split("\n").pop()], [b.shown, b.left, b.more], [c.shown, c.left, c.more], [d.shown, d.total, d.text]];
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def js():
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    html = render_shell(brand="X")
    script = re.search(r"<script>(.*)</script>", html, re.S).group(1)
    done = subprocess.run([node, "-e", _HARNESS.replace("//SHELL//", script)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_a_number_is_held_to_the_ends_and_the_step(js):
    assert js["hold"] == [300, 1000, 0, 0.3, 7]              # snapped, capped, floored, a fraction, and no step means 1


def test_a_typed_number_moves_its_slider(js):
    """Chad, 30 Dec 2026: "any slider should have a number enter area cause OF MEEEEEE"."""
    assert js["typed"] == ["300", "317", 0], "the slider follows while typing; what was typed is not fought over"
    assert js["settled"] == ["300", "300", ["input", "change"]], "leaving the box holds it, and the slider's own listeners hear"
    assert js["past_the_end"] == ["1000", "1000"]
    assert js["emptied"] == "1000" and js["emptied_settled"] == "1000", "an empty box changes nothing and is filled back"
    assert js["dragged"] == "450", "and the slider moves the box"


def test_a_log_shows_its_last_lines_and_counts_the_rest(js):
    first, second, third, empty = js["log"]
    assert first == [40, 60, "Show 40 earlier", "line 61", "line 100"]
    assert second == [80, 20, "Show 20 earlier"]
    assert third == [100, 0, "That is all of it"]
    assert empty == [0, 0, ""]


def test_the_specimen_renders_and_uses_every_piece():
    spec = importlib.util.spec_from_file_location("specimen_render", REPO / "specimen" / "render.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    html = mod.render()
    assert "{{" not in html
    body = html[html.index('<main id="views">'):]
    missing = [p for p in PIECES + MEANINGS if p not in ("ui-modal-back",) and not re.search(r'class="[^"]*\b%s\b' % re.escape(p), body)
               and p not in ("ui-log",)]                     # the log's class is put on by uiLog()
    assert not missing, f"the specimen shows no {missing}"
    for call in ("uiLog(", "uiModal(", "uiConfirm(", "uiLogModal(", "uiImageModal("):
        assert call in html
    # and its script is one script with the shell's: a name declared twice anywhere in it stops the page
    node = shutil.which("node")
    if node:
        script = re.search(r"<script>(.*)</script>", html, re.S).group(1)
        done = subprocess.run([node, "-e", "new Function(require('fs').readFileSync(0, 'utf8'))"], input=script,
                              capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert done.returncode == 0, done.stderr[-400:]


def test_the_stylesheet_ships():
    assert (VIEWER / "pieces.css").is_file()
    assert '"*.css"' in (REPO / "pyproject.toml").read_text(encoding="utf-8"), "pieces.css rides the *.css pattern into the wheel"
