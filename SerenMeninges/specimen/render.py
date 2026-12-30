"""Render the specimen: every shared piece on one page, through the real shell.

    python specimen/render.py out.html

Open the file in a browser. The buttons along the top repaint it in each service's accent.
Add ?selftest=1 to the address and the page presses everything itself and writes what
happened into its title (SELFTEST {...}); that is how the pieces are checked in a browser.
Not shipped in the wheel: it is the workbench the pieces were made on.
"""
import sys
from pathlib import Path

from seren_meninges.viewer import render_from_dir

here = Path(__file__).parent


def render() -> str:
    return render_from_dir(here, title="Seren UI specimen", brand="Seren<b>UI</b> · specimen",
                           subtitle="every shared piece, drawn by the shell", accent="#a17056")


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "specimen.html")
    out.write_text(render(), encoding="utf-8")
    print("written", out, len(render()), "bytes")
