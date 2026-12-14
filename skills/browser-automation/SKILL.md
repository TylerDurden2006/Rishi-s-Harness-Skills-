---
name: browser-automation
description: Drive a real browser (clicks, typing, DOM reads, screenshots, logged-in sessions) via the browser-use / browser-harness CDP CLI on this Windows machine. Use for any web interaction — automation, scraping, testing, form filling, site or app work. Contains the verified install inventory, the PowerShell-safe invocation pattern, the full helper API with source refs, health checks, and a verified smoke test. Use when asked to browse, click, scrape, screenshot, or "do browser work".
---

# Browser Automation (browser-use / browser-harness)

Verified on this machine **2026-09-19**. In this mode **no API key is required** — the calling agent is the brain, the CLI is the hands.

## Install inventory — already installed, do NOT reinstall

| Component | Version | Notes |
|---|---|---|
| `browser-use` (library + CLI) | **0.13.10** | uv tool with its own env on **Python 3.12.13** at `%APPDATA%\uv\tools\browser-use\` |
| `browser-harness` (CDP CLI) | **0.1.13** (same version bundled in the browser-use tool) | uv tool; also ships `browser-harness-mcp` |
| Playwright + Chromium | 1.63.0; chromium-1208 / 1223 / 1234 / **1243** + headless shells | `%LOCALAPPDATA%\ms-playwright` |
| Command shims | `browser-use`, `bu`, `browser`, `browseruse`, `browser-use-tui` | `%USERPROFILE%\.local\bin` |

Upgraded to these versions on **2026-09-19** (from browser-use 0.13.8 / browser-harness 0.1.9–0.1.10 / playwright 1.62.0) and re-verified working afterwards.

`browser-use`'s CLI **delegates to browser-harness** (`browser_use/cli.py:186` → `from browser_harness import run`), so those command names are equivalent. `browser-use --version` prints the *bundled harness* version (`0.1.13`), not the library version — that is expected, not a bug.

`browser-use` hard-pins its browser stack: `browser-harness==0.1.13`, `browser-use-sdk==3.4.2`, `cdp-use==1.4.5`. A newer `browser-use-sdk` (3.11.x) exists upstream but is a separate product line — **do not force-upgrade it**, it breaks the pin.

## Invocation — use cmd, not PowerShell

Three failures that actually happened (all in one session, on PowerShell 5.1):

1. The CLI writes progress notices to **stderr** (`update available`, `Chrome isn't running — launching it`, `Chrome is asking "Allow remote debugging?"`). PowerShell promotes these to *terminating* `NativeCommandError`s and **silently swallows stdout** — a successful run looks like a crash.
2. In `cmd`, `set BU_NAME=x && …` captures the trailing space, so the harness dies with `ValueError: invalid BU_NAME 'x ': must match [A-Za-z0-9_-]{1,64}`. Always quote: `set "BU_NAME=x"`.
3. PowerShell has no heredocs, so multi-line scripts must be piped from a file.

Reliable pattern — write the body to a file, run through cmd, then read both streams back:

```powershell
$dir = "$env:TEMP\bu"; New-Item -ItemType Directory -Force -Path $dir | Out-Null
Set-Content -LiteralPath "$dir\script.py" -Value $body -Encoding utf8
cmd /c 'cd /d "%TEMP%\bu" && set "BU_NAME=mytask" && type script.py | browser-use > out.txt 2> err.txt'
Get-Content "$dir\out.txt" -Raw; Get-Content "$dir\err.txt" -Raw
```

- `BU_NAME` isolates daemons. Reuse one name for the whole task; the daemon keeps the attached tab between calls.
- Other connection options: `BU_CDP_URL` (HTTP DevTools endpoint), `BU_CDP_WS`, or `start_remote_daemon(name)` for a cloud browser.

## Helper API — all verified present, with source refs

Files live in `%APPDATA%\uv\tools\browser-use\Lib\site-packages\browser_harness\`.

| Group | Helpers (file:line) |
|---|---|
| Session / pages | `page_info` helpers.py:137 · `goto_url` 130 · `wait_for_load` 387 · `wait` 384 · `js` 460 · `cdp` 53 · `drain_events` 58 · `http_get` 498 |
| Tabs | `list_tabs` 265 · `current_tab` · `switch_tab` 308 · `new_tab` 328 · `ensure_real_tab` 361 · `activate_tab` 298 · `close_tab` 352 · `iframe_target` 375 |
| Input | `click_at_xy` 152 · `type_text` 174 · `press_key` 224 · `scroll` 237 · `dispatch_key` 480 · `upload_file` 491 |
| Capture | `capture_screenshot` 242 |
| Recording | `start_recording` recorder.py:97 · `stop_recording` recorder.py:115 |
| Remote / cloud | `start_remote_daemon` admin.py:626 · `stop_remote_daemon` admin.py:444 |

**Page workflow**
- Find elements via the accessibility tree, not screenshots: `cdp("Accessibility.getFullAXTree")["nodes"]` → filter in Python by role/name → box center → `click_at_xy(x, y)` → verify with `js(...)` / `page_info()`. The tree is thousands of nodes, so filter before printing.
- Coordinates from an AX node: `q = cdp("DOM.getBoxModel", backendNodeId=n)["model"]["content"]; x, y = sum(q[0::2])/4, sum(q[1::2])/4` (viewport px). Negative or oversized means scroll first.
- First navigation for a task is `new_tab(url)`; afterwards reuse the attached tab. Don't spam `new_tab()` — check `current_tab()` / `list_tabs()` first.
- Fall back to `js(...)` DOM queries when the AX tree lacks the element (canvas, exotic widgets, Instagram). Screenshot only when layout or imagery matters.
- A timed-out `scroll(...)` on a background tab means the page needs to be visible: `activate_tab(current_tab())`, retry once. This visibly switches tabs — warn the user, or don't do it if focus must not move.
- Login walls: stop and ask. Exception: use available SSO if the browser is already signed in; still stop for passwords, MFA, or consent.

## Health checks

```powershell
browser-use --version            # 0.1.13 (bundled harness version)
browser-harness --version        # 0.1.13
browser-harness doctor --json    # supported as of 0.1.13
```

- `{"chrome_running": false, "daemon": {"alive": false}}` means no browser is reachable yet.
- `doctor --json` reports the daemon as *not alive* even when browser work succeeds via `BU_CDP_URL` — do not treat that alone as a failure. Trust the actual script output.
- Preferred escape hatch when stuck: `cmd /c 'set "BU_NAME=<name>" && browser-harness --reload'` stops the daemon so the next call starts fresh.

## Chrome must be reachable — this is the #1 failure mode

A plain `browser-use` call with no `BU_CDP_URL` needs an already-reachable Chrome. If none is running, 0.1.13 tries to launch one **with your real Chrome profile**, Chrome then shows a one-time **"Allow remote debugging?"** consent prompt, and if nobody clicks Allow:

```text
browser-harness: Chrome is asking "Allow remote debugging?" — click Allow to continue.
fatal: chrome-not-running: no supported Chromium-family browser is running -- start Chrome, then retry
```

Worse, the harness then **kills the browser it launched** (`admin.py` → `_cleanup_unattached_browser_launch`), so Chrome ends up closed again and `Get-Process chrome` shows 0. This is not a bug in the install — the consent click is an intentionally manual, per-instance Chrome step.

**Two ways to get a reachable browser:**

**A. Deterministic, no consent needed (verified working — use this by default).** Launch a dedicated Chrome with an explicit debugging port and a non-default profile, then attach:

```powershell
Start-Process -FilePath "C:\Program Files\Google\Chrome\Application\chrome.exe" -ArgumentList `
  '--remote-debugging-port=9333','--user-data-dir=C:\Users\3WIN\AppData\Local\Temp\bu\chromeprofile','--no-first-run','--no-default-browser-check'
# wait until 127.0.0.1:9333 is listening
$env:BU_CDP_URL = "http://127.0.0.1:9333"
```

- Chrome 136+ **refuses** remote debugging on the default profile — a separate `--user-data-dir` is mandatory, not optional.
- Use a port other than `9222` if you do not want to collide with the Comet session that `.opencode/skills/instagram-dm-outreach/SKILL.md` uses.

**B. One-time human consent, then attach to your normal Chrome.** Open `chrome://inspect/#remote-debugging`, tick **"Allow remote debugging for this browser instance"**, then call the harness with no `BU_CDP_URL`. For logged-in work this is the path the Instagram skill already uses (Comet on port 9222).

## Verified smoke test (2026-09-19)

`script.py`:

```python
ensure_real_tab()
new_tab("https://example.com")
wait_for_load()
print("PAGE_INFO:", page_info())
print("TITLE:", js("document.title"))
print("H1:", js("document.querySelector('h1') && document.querySelector('h1').innerText"))
print("TAB_COUNT:", len(list_tabs()))
```

`out.txt`:

```text
PAGE_INFO: {'url': 'https://example.com/', 'title': '🐴 Example Domain', 'w': 1426, 'h': 730, 'sx': 0, 'sy': 0, 'pw': 1426, 'ph': 730}
TITLE: 🐴 Example Domain
H1: Example Domain
TAB_COUNT: 2
```

The 🐴 prefix is the harness's tab marker, not a page change.

Two cosmetic notes: Windows consoles render that marker as mojibake (`ðŸ´`) — harmless, the bytes are fine. And `TAB_COUNT` grows across runs because tabs accumulate; reuse `switch_tab` / `close_tab` to keep things tidy.
### Post-upgrade re-verification (2026-09-19, browser-use 0.13.10 / harness 0.1.13)

Same script, run with `BU_CDP_URL=http://127.0.0.1:9333` against a dedicated Chrome. `err.txt` empty, stdout complete:

```text
PAGE_INFO: {'url': 'https://example.com/', 'title': '🐴 Example Domain', 'w': 1036, 'h': 799, 'sx': 0, 'sy': 0, 'pw': 1036, 'ph': 799}
TITLE: 🐴 Example Domain
H1: Example Domain
TAB_COUNT: 3
```

Confirmed the 0.13.10 / 0.1.13 upgrade did **not** break the helper API or the daemon/CDP workflow. The only behavioural change found was the Chrome-reachability requirement documented above.



## Deliberately NOT enabled: autonomous Agent mode

The `browser-use` *library* can run its own think→act loop, but that needs an LLM key and **none is configured on this machine** (no relevant env vars, no `.env` in the vault). Available providers: `ChatBrowserUse`, `ChatGoogle`, `ChatOpenAI`, `ChatAnthropic`, `ChatOpenRouter`, `ChatGroq`, `ChatDeepSeek`, `ChatOllama`, `ChatLiteLLM`, `ChatAzureOpenAI`, `ChatMistral`, `ChatCerebras`, `ChatVercel`. They are lazily loaded via module-level `__getattr__`, so `dir(browser_use)` shows no `Chat*` names — import them directly.

**Decision 2026-09-19 (user):** skipped. Use the CLI and let the calling agent reason — zero cost, full control. To enable later, add a key to a `.env` (`OPENAI_API_KEY=`, `GOOGLE_API_KEY=`, `ANTHROPIC_API_KEY=`, or `BROWSER_USE_API_KEY=`) and:

```python
from browser_use import Agent, ChatOpenRouter

agent = Agent(task="...", llm=ChatOpenRouter(model="<model-id>"))
await agent.run()
```

## Upgrade record — applied 2026-09-19

Upgraded from browser-use 0.13.8 / browser-harness 0.1.9–0.1.10 / playwright 1.62.0 to the versions in the table above, then re-verified (see below).

```powershell
# uv tools (upstream's documented shape — --python 3.12 stops uv picking old releases)
uv tool install --python 3.12 --upgrade --force browser-harness
uv tool install --python 3.12 --upgrade --force browser-use
# pip install into system Python 3.14
python -m pip install --upgrade browser-use browser-harness playwright
# playwright 1.63 wants chromium-1243 (195 MiB) + headless shell
python -m playwright install chromium
```

Pitfalls hit during the upgrade, worth avoiding next time:

- **`uv` writes progress to stderr**, so PowerShell promotes it to a terminating error and kills the pipeline — run upgrades through `cmd` with `> log 2>&1` like the browser commands.
- **`Access is denied` removing `uv\tools\browser-use\Scripts`** means a daemon from that env is running (it runs `Scripts\python.exe -m browser_harness.daemon`) and holds the directory. Find and stop it first:
  ```powershell
  Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -like "*\uv\tools\browser-use\*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
  ```
- **Never let a `pip install` be cut off mid-uninstall.** A killed run left pydantic half-removed plus a junk `~ydantic` distribution folder and `WARNING: Ignoring invalid distribution ~ydantic`. Fix: re-run the install to completion (use `Start-Process` detached, then poll the log for the `EXIT=` line), then delete any `site-packages\~*` leftovers. Verify with `python -c "import pydantic, browser_use"`.
- `browser-use` is the only thing that should drive `browser-use-sdk` — it pins `==3.4.2`. Leave that pinned version alone.

Also refreshed the harness's own skill text after the upgrade, since it changed (9228 → 10482 bytes):

```powershell
browser-harness skill > "$env:USERPROFILE\.agents\skills\browser-harness\SKILL.md"
```

Note: `%USERPROFILE%\.agents\skills\` contains **two** copies of the harness skill — `browser-harness\SKILL.md` and a byte-identical `browser-use\SKILL.md` (whose frontmatter still says `name: browser-harness`). Both were refreshed so neither is stale, but upstream's `install.md` flags this duplicate pattern as a hazard ("If an old user-installed `browser` or `browser-use` skill is being picked instead, remove that stale skill directory manually"). Deleting the `browser-use\` copy is safe if you want to dedupe.
