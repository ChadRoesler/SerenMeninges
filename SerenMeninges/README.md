# SerenMeninges

The connective tissue of the Seren brain — the shared core every Seren
service wears: Memory, Loci, Corpus Callosum, Lodestar, Observatory,
Workbench, Probe, Margin, Theatre and Symposium. One installable package so
the things that *must* be identical across the family are identical by
construction:

- **`resolve_token()`** — credentials resolution. Config holds a *pointer* to a
  secret (env var name, OS-keychain ref) or, as a deliberate escape hatch, an
  inline literal. Never the secret in plaintext unless you choose it.
- **`ServerConfig` / `TlsConfig`** + a lenient yaml/env loader. The bind
  address defaults to **127.0.0.1** (since 2.3.0); a leaf that belongs on the
  LAN passes `default_host="0.0.0.0"` to `from_dict`, the same way it passes
  its `default_port`. An explicit `host:` in the yaml is honoured either way.
- **`get_version()`** — the one version-getter.
- **`UpdateChecker`** — `get_version()`'s far half: is there a newer release of
  me? Cached, refreshed in the background, never a wait on the request path
  once warm. *(see below)*
- **`bearer_auth_middleware()`** — one constant-time bearer-auth implementation.
  Pure ASGI: it covers HTTP **and WebSocket** scopes, so a leaf that grows a
  socket route does not quietly grow an unauthenticated one. A 401 carries
  `WWW-Authenticate: Bearer`.
- **`enforce_server()`** — the startup check every service runs before it
  listens. A bind beyond loopback with no token **refuses to start** (exit 78,
  `EX_CONFIG`) and prints the situation with all three ways out: stay on
  loopback, put a token on it, or say `allow_open_lan: true` (or
  `SEREN_<X>_ALLOW_OPEN_LAN=1`) and get a banner every boot instead. Widening
  is a thing you did, not a thing that happened.
- **`render_shell()`** — the viewer's shared shell + design tokens (leaves keep
  their own tabs), and **the pieces**: the pill, the badge, the table, the
  dialog and the rest, drawn once for every viewer. See below.

The governing rule: **core holds contracts and mechanisms, never anything
redesign-prone.** Each module's docstring carries the reasoning for the piece
it owns.

## The pieces

Fourteen viewers sit on the shell, and by December 2026 thirteen of them had
drawn their own chips (under six names), nine their own tables, six their own
dialogs. `viewer/pieces.css` and the script in `viewer/shell.html` draw those
things once. A viewer writes the markup and nothing else.

**Every piece is named `ui-…` and every meaning `m-…`, and the shell touches
no other name.** A viewer's own `.badge` or `.hint` goes on meaning what it
meant; a viewer moves to a piece by changing its markup and deleting its own
rule, one family at a time. `tests/test_pieces.py` holds the stylesheet and
the script to that.

| Piece | What it is |
|---|---|
| `ui-pill` (`.head`) | What a thing **is**: a state or a kind. Mono, outlined. |
| `ui-lamp` (`.live`, `.off`) | A dot or an LED. Takes its colour from where it sits. |
| `ui-badge` | What was **decided** about a thing: a verdict. Square, capitals. |
| `ui-hint` | The explanation, written under the thing. There are no hover tips. |
| `ui-banner` / `ui-flash` | Something is so and stays said / something just happened. |
| `ui-steps` + `ui-bar` | Each step of a job by name, and how far along the whole is. |
| `ui-skel`, `ui-spin`, `ui-empty` | Something is always drawn while a thing loads; an empty place says so. |
| `ui-log` | A log: the last lines, the rest a press away, Copy all, Save. `uiLog(el, lines, opts)` |
| `ui-modal` | One dialog, and the uses made from it: `uiModal()`, `uiConfirm()`, `uiLogModal()`, `uiImageModal()` |
| `ui-split`, `ui-scroll` (`.fit`), `ui-well`, `ui-row` (`.folds`) | A list beside its detail; a thing that scrolls by itself; a list in a frame (an empty state in it stands clear of its edges); a row, which may be a `<button>`, with an `.under` line beneath when it has one, and which with `.folds` opens the `ui-row-body` under it. |
| `ui-table` | The table. Coverings on a row: `edge`, `wash`, `sel`, `dim`. A row is one line; what it holds opens under it as `tr.kid` rows. |
| `ui-field` (`.slide`) | A label, its control, its number or unit, the hint under. A slider always has a number that can be typed. |
| `ui-frame`, `ui-pick` | A frame holds a section; a pick is a card you choose, sunk in it. |

Meanings: put `m-ok`, `m-warn`, `m-bad`, `m-info`, `m-hot` or `m-idle` on a
piece, or on anything around it, and the piece takes that colour. A colour
says the same thing wherever it is.

Three rules that are not in the CSS: a frame never sits in a frame, a card
never holds a card, and what opens is a row. A confirm's buttons are named
for what they do ("Keep it" / "Delete it"), never Yes / No.

`python specimen/render.py out.html` draws every piece on one page through
the real shell; add `?selftest=1` to its address and it presses everything
itself and writes what happened into the page title. The Kitchen keeps its
own look and uses none of this.

## Extras

Core is `pyyaml`, `starlette`, `httpx` and `packaging` — the first two already
present in every leaf via FastAPI, the last two because update checking is
core (see below). Two things are opt-in:

```bash
pip install seren-meninges              # the core
pip install 'seren-meninges[keyring]'   # OS-keychain token backend
pip install 'seren-meninges[corp]'      # OS trust store for outbound TLS (truststore)
```

Headless Jetsons skip `[keyring]` and fall through to env-var tokens. `[corp]`
is for the box behind an intercepting proxy; `TlsConfig.trust_system_store`
turns it on and the update check honours it. `[updates]` still installs but
is an empty alias kept so old installer scripts do not warn.

## Update checking

`get_version()` answers *what am I running*. `UpdateChecker` answers *is there
something newer*, by asking the index the package came from.

```python
from seren_meninges.updates import UpdateChecker

checker = UpdateChecker("seren-lodestar")     # build it once, at startup
...
await checker.start()                        # in the lifespan: warm before traffic
...
status = await checker.get()
status.as_dict()
# {'status': 'ok', 'distribution': 'seren-lodestar', 'installed': '1.4.2',
#  'latest': '1.5.0', 'update_available': True, 'detail': None,
#  'checked_at': 1789948800.0}                 # wall-clock epoch seconds
```

**It never raises, and once warm it never waits.** The first answer is fetched
once (bounded by `timeout_seconds`, 3s default) — call `start()` from the
lifespan so that happens before the first request rather than during it.
After that, `get()` returns the cached answer instantly for `ttl_seconds` (6h
default), and past the TTL it *still* returns the cached answer instantly and
refreshes in the background. `get(force=True)` is the operator's "check now"
and does wait. Ten concurrent hits share one index request. This is
deliberately *not* middleware.

**The status is always explicit** — one of four values, never a bare `None`:

| status | meaning |
| --- | --- |
| `ok` | we asked and got an answer; read `latest` and `update_available` |
| `disabled` | the operator switched it off |
| `unavailable` | the checker's deps are missing (a broken install), or the service never built one |
| `error` | we asked and it didn't work; `detail` says why |

That distinction is the whole point. *"I could not check"* and *"you are up to
date"* are different facts, and collapsing them produces the worst failure mode
there is: a green tick on a box that has no idea. Callers should render
`unavailable` and `error` as their own state, not as "fine."

**Prereleases are skipped** unless you pass `allow_prerelease=True`, and a
release whose every file is yanked is never offered. Comparison goes through
`packaging.version.Version`, never string compare — `"1.10.0" < "1.9.0"`
lexically, which would silently hide every tenth minor release.

Point `index_url` at a private index if you publish somewhere else; it's a
format string taking `{distribution}`. Update checking is on by default; every
leaf exposes `updates.enabled: false` in its yaml and `SEREN_<X>_UPDATES_ENABLED`
for a box that must not make outbound calls.

### What it deliberately won't do

It won't upgrade anything. **Self-upgrade is a lie in every language** — a
running process cannot reliably swap its own code out from under itself.
Applying an update is `pip install -U <package>` plus a restart, which belongs
to whatever supervises the service (NSSM, systemd), not to the service. This
reports; something outside applies.

It also won't check on import, won't check on every request, and won't tell you
about a version your own pins can't install — the index's newest is not
necessarily *your* newest.

## License

AGPL-3.0-or-later.
