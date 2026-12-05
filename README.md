<div align="center">

# 📚 Field Guide Forge (FGF)
### Build the guide. Present the evidence. Run the show. Share the experience.

**Local-first authoring · Interactive field guides · SWAR · OBS presentations · Live Deck Card automation**

![FGF](https://img.shields.io/badge/FGF-alpha.49.5-F59E0B) ![Frontend](https://img.shields.io/badge/Frontend-HTML%20%2F%20CSS%20%2F%20JS-E34F26?logo=html5&logoColor=white) ![Companions](https://img.shields.io/badge/Companions-Python%20%2F%20Qt-3776AB)

[Features](#what-you-can-build) · [Quick start](#quick-start) · [Studio Cues](#studio-cues) · [Companions](#fgf-companion-setup) · [Publishing](#publishing-and-privacy) · [Ecosystem](#ecosystem)

</div>

---

## What is Field Guide Forge?

FGF combines visual page creation, evidence organization and live presentation in a browser-based application. Originally developed for **3D Changes Perspectives**, it can also support tutorials, lectures, interviews, demonstrations and research-driven shows.

Author a local `.fgf` project once, present it through private **Show HTML**, and prepare a separate **Public HTML** guide for your audience. With the optional DMS and Deck Card Widget integration, the presenter can turn current research into live on-screen text and QR codes without preparing a separate card for every source. Personalized cards and pinboards remain available for intentional studio transitions.

The main editor is a single HTML/CSS/JavaScript file; native companions are optional.

## What you can build

| Workspace | Capabilities |
| --- | --- |
| Visual Composer | Rich text, Markdown, tables, FAQs, comparisons, galleries, cards and nested complex blocks |
| Layout and sizing | Multi-column and stacked layouts, detached regions, independent text and image sizing |
| SWAR and documents | Compatible `.script` import, structured Reader/Editor views and document sources |
| Evidence & Media | Source bundles, citations, annotations, PDF, images, video and external web routes |
| Evidence Locker & Chapter Flow | Research inventories, journey maps and chapter navigation |
| Broadcast Studio | OBS-View, Full-Proof, fullscreen, safe areas, Countdown/Sync and roll-in/roll-out |
| Studio Cues | Manual card and pinboard actions, automated page/section/source data and QR injection |
| Relay Controller | Navigate a reusable external source window, with optional shared preview |
| Publish Studio | Editable `.fgf`, private Show HTML and audience-facing Public HTML |

### Advanced FAB controls

Open **FAB → Layout → Preview sizing**, then select an area or image on the canvas. Controls include independent row and column ratios, two-, three- and four-panel arrangements, nested region sizing, alignment, overflow and text scale (60–240%). Manually placed text and headings can be scaled as well as generated content.

Image sizing supports width (5–100%), natural proportions, custom height, filling the available internal card height, and Contain / Cover / Stretch modes. Contain preserves the whole image; Cover can crop it; Stretch may alter its proportions. Reset restores the template's original behavior. Settings carry into freshly exported HTML. Embedded external documents and websites control their own internal typography and layout.

### Large research collections

Pages can contain more than the former 16-source limit, and Deck Card imports no longer impose the former fixed card-count cap. Use the Evidence Locker and source viewers to organize large research desks. Device memory, browser storage, media size and the local catalog helper's 128 MiB per-file safety limit still applies. For a collection too large for automatic discovery, use direct `.buttstore` import. Data discarded by older versions cannot be recovered automatically.

## Quick start

### Requirements

- A modern browser (LibreWolf, Firefox or Chromium).
- Python 3 and Bash for the Linux launcher and local catalog.
- Git if cloning; otherwise download the repository archive.
- Optional: OBS, DMS, Deck Card Widget, SB&C, Qt WebEngine and Grayjay.

```bash
git clone https://github.com/DigiMancer3D/Field-Guide-Forge.git
cd Field-Guide-Forge
bash ./launch.sh
```

The normal `launch.sh` opens the editor with its local helper. It is also the recommended SB&C editor entry point. For basic standalone editing, open `index.html` directly; automatic local collection discovery requires the helper.

### Update an existing installation

Save the project and close FGF. Back up the application sources, `.fgf` files and real studio collections. Review local changes before pulling from Git or replacing source files. Retain your existing launcher and helper directory names. The alpha.49.0 hybrid bridge requires matching DMS and DCW modules; alpha.49.5 adds the companion and episode launchers. Use the corresponding incremental update packages when migrating an older installation, following their compatibility checks in order. A source checkout alone does not register desktop URI handlers or install optional dependencies.

Reopen your project, review migrated cue settings, and regenerate Show/Public HTML: each export contains its own renderer. An already exported document does not automatically adopt new editor features.

### Source layout

Expected layout for the complete alpha.49.5 source update:

```text
Field-Guide-Forge/
├── index.html
├── launch.sh
├── browser.sh
├── episode_launcher.py
├── studio_cues_alpha4/
│   ├── fgf_app_launcher.py
│   ├── launch_fgf.py
│   └── stop_fgf.sh
├── companions/alpha47_7/
│   ├── companion_setup.py
│   ├── relay_desk.py
│   └── relay_launcher.py
└── launchers/
    ├── 3DCP_BCLaunch.sh
    └── FGF_Relay_Desk.sh
```

Helper directory names are independent of the editor alpha number. The `launchers/` distribution directory is not the runtime location of those two shell scripts. See [FGP broadcaster launcher](#fgp-broadcaster-launcher).

## Studio Cues

Studio Cues is an opt-in system for a private Show HTML presentation. It uses a paired local DMS connection, not a cloud service. **Manual Cues** choose saved studio assets; **Automated Cues** project the current presentation data into a compatible Deck Card design. Both can be used on the same page.

```mermaid
flowchart LR
    F[FGF Show HTML] -->|Manual selection or live data| D[DMS Live Switcher]
    D -->|Registered card and live payload| C[Deck Card Widget]
    D -->|Pinboard action| S[SB&C]
    C --> O[OBS]
    S --> O
    F --> O
```

### Connect the studio

1. Start [Deck Card Widget](https://github.com/DigiMancer3D/Deck-Card-Widget), [DMS Live Switcher](https://github.com/DigiMancer3D/DMS-Live-Switcher) and SB&C if using pinboards. Install the matching automated-injection bridge modules in DMS and DCW.
2. Save the episode's `.buttstore`, including an eligible **Base Card (0)** and any special cards. Register the relevant collection/cards and boards in DMS.
3. Import the collection into FGF Studio Cues. The regular local launcher can discover collections in its configured folder (default `~/SBC_Streamer_Apps/user_data/buttstores/`); direct import also works. Re-import older catalogs to pick up card types and classifications.
4. Set the desired cues, save `.fgf`, then export and open private Show HTML.
5. Copy the FGF pairing code from DMS (right-click **Change Display**) and enter it at the Show's UNPAIRED prompt. Enable **Auto Cues**. Turn it off to navigate without sending studio actions; it does not clear the current output.

### Four automation toggles

| Toggle | Result |
| --- | --- |
| Entire Page | Turns On Load, On Highlight and On Change on or off together |
| On Load | Sends page information when entering a page |
| On Highlight | Sends the highlighted page, section or source |
| On Change | Sends information for the destination page, section or source when the selection changes; also applies to supported source-open events |

Individual toggles are independent; clearing one clears the Entire Page indicator but leaves the other enabled events intact. Automated defaults use QR-DATA. There is no separate template selection.

### Individual assignments and manual overrides

Choose a Page, Section or Source target and its trigger. In **Deck Card action**, choose a saved card, no manual card action, or **Automated Cue · inject data**. The Section / Source selector's **On Click** wildcard supports automated Highlight/Change for clicked objects in that scope. Individual assignments work even with page-wide automation disabled. Existing pinboard and display options are available for individual cues.

A manual card action overrides an automated card action that clashes with it in the same interaction, not all later events. For example, set a manual Blank / Hide on page load and enable automated highlights: entering the page hides the card, highlighting a research source injects its data, and a specific manually assigned sponsor card can override one later interaction. Automation resumes on the next eligible event. Pinboard-only actions can accompany injection.

### Automatic card selection and data mapping

FGF uses the exact imported collection filename and card ID. It first looks for a suitable recognized special card; otherwise it prefers `Base Card (0)`, then the first eligible named Base Card. Ordinary research uses the base design. Recognized names include Partners, Sponsors, Catch Up Deets (1io), Normal, Ending, After and Credits. Saved DCW `deck_border_type` classifications can also help identify special cards. Ambiguous special matches fall back to the base rather than guessing. With multiple collections, a suitable collection associated with a manual page card is preferred; otherwise the resolver uses the first suitable base collection.

| FGF target | Info slot 1 | Info slot 2 | Info slot 3 | QR link |
| --- | --- | --- | --- | --- |
| Page | Title | Main text | Detailed text | Primary source URL |
| Section | Heading (page title fallback) | Section text | Details | Own or explicitly cited source URL |
| Source | Source title | Claim | Notes and limitations | Exact source URL |

DCW renders a temporary copy of the chosen card, keeping its saved PNG, emoji and text layers, layout and side metadata. No new saved cards are appended. A missing link clears the preceding QR and uses the title fallback in QR-DATA. Long content is subject to DCW's existing text-box dimensions and payload limits. Only eligible source-analyzer cards (or legacy catalog entries lacking type metadata) are used for injection. Arbitrary color-marked cards still require explicit assignments if no matching category exists.

### Cue diagnostics

Use **Cue Diagnostics** in private Show HTML to test a known manual card and the automated current-page action directly. `AUTO CARD` reports the resolved card. Acknowledged delivery, accepted requests, blocked actions, no matching cue, superseded requests and errors have distinct meanings; inspect the actual DCW output before going live.

Normal navigation, journey map chapter jumps, nested blocks, source tabs and supported viewers participate in cue handling. Third-party iframe clicks and keys may not reach FGF; use its external **Highlight for cue** control or return focus to FGF. Native SB&C global hotkey registration is separate and not guaranteed under Wayland.

## FGF Companion Setup

Optional native companion tools target Linux, particularly KDE on Arch/CachyOS. Basic FGF use requires neither Relay Desk nor Grayjay. The setup UI needs Tkinter and a supported terminal. Relay Desk needs PyQt6 WebEngine; setup can reuse system Qt or an existing virtual environment, and install missing dependencies with user approval. On Arch-based systems, a system package option is `sudo pacman -S --needed python-pyqt6-webengine`.

From the FGF directory:

```bash
python3 companions/alpha47_7/companion_setup.py --register-menu "$PWD/index.html"
python3 companions/alpha47_7/companion_setup.py "$PWD/index.html"
```

### Relay Desk & Relay Controller

Relay Desk provides a dedicated native source window; the navigation controls live in FGF.

- **Set up & open Relay Desk**: first-time setup or repair of missing dependencies.
- **Open Relay Desk (reuse installed)**: everyday launch; never initiates installation. Reuses a healthy managed process, or starts one using a working installed runtime.
- **Choose Show / Broadcast HTML…**: select a private presentation instead of the editor when launching from setup.

You can launch the installed companion directly from the FGF directory:

```bash
python3 companions/alpha47_7/relay_launcher.py
python3 companions/alpha47_7/relay_launcher.py --status
python3 companions/alpha47_7/relay_launcher.py --stop
```

For in-editor or private Show HTML launching, open **Relay Controller → Launch / reuse Relay Desk**, approve the browser's native-application prompt, copy the private connection link, and use **Connect copied link** or paste it into the connection field. The current FGF tab stays open. Native launch controls are intentionally unavailable in Public HTML and nonlocal origins.

Once connected, choose **Open source window** or **Go to selected source**. Enable **Follow page and section sources** to navigate across the presentation; follow does not require screen sharing. Back, Forward, Reload, Zoom, Scroll and Focus are available. Use **Share source window…** and explicitly approve browser capture only if you need a mirrored preview; OBS may capture the native window directly instead. Closing the connection dialog does not terminate the managed service. Use `--stop` to shut it down.

#### Register the native launch handler

The alpha.49.5 incremental installer registers `fgf-relay://` on supported Linux desktops. For a fresh checkout without that installer, create the desktop association once. Run the following in Bash from the FGF repository (requires `xdg-mime`; the checkout path must not contain newlines or control characters):

```bash
python3 - <<'PY'
import os
from pathlib import Path
p = Path.cwd().resolve() / 'companions/alpha47_7/relay_launcher.py'
assert p.is_file(), 'Run from the FGF directory'
def quote(s):
    if any(ord(c) < 32 for c in s):
        raise ValueError('Unsupported desktop path')
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('`', '\\`').replace('$', '\\$').replace('%', '%%') + '"'
base = Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')
f = base/'applications/fgf-relay-managed.desktop'
f.parent.mkdir(parents=True, exist_ok=True)
f.write_text('[Desktop Entry]\nType=Application\nName=FGF Relay Desk\nExec=/usr/bin/python3 '+quote(str(p))+' --uri %u\nTerminal=false\nNoDisplay=true\nMimeType=x-scheme-handler/fgf-relay;\n', encoding='utf-8')
PY
xdg-mime default fgf-relay-managed.desktop x-scheme-handler/fgf-relay
xdg-mime query default x-scheme-handler/fgf-relay
```

Review the desktop association if another handler already exists. This manual registration mirrors the incremental installer; desktop/browser differences may require manual permission or selection of the installed launcher. If native URI handling fails, launch the companion directly and paste its connection link. The link is private and still required for authorization.

The regular editor helper and Relay-hosted editor provide different endpoints. If `/__fgf/catalog` is unavailable, import `.buttstore` manually. If a browser refuses a local connection, use the Relay-hosted connection route and verify the allowed local origin.

### Grayjay Desktop

Grayjay remains an optional separate video player. In Companion Setup choose **Set up & open Grayjay**, select an existing native folder or approve an offered installation. See [Grayjay Desktop](https://grayjay.app/desktop/). In FGF choose Grayjay in the web display/video route, copy the source URL, and paste it into Grayjay. This is a manual URL handoff, not a direct playback API. OBS can capture its playback window.

To remove the Companion Setup menu entry only:

```bash
python3 companions/alpha47_7/companion_setup.py --unregister-menu "$PWD/index.html"
```

This does not uninstall dependencies or remove the separate native relay URI association.

## FGP broadcaster launcher

The updated launcher uses `episode_launcher.py` rather than relying on the optional legacy native FGF-BCL binary. It searches configured directories recursively, compares the number immediately after `3DCP_EP` (two or more digits), and selects the largest eligible **Show HTML** episode. Mini-series numbers such as LAP201 are not episode priorities. Modification time breaks ties between exports of the same episode. Public HTML, scripts, Markdown and recognized backups are excluded.

Example filenames: `3DCP_EP99_LAP102_Show.html` and `3DCP_EP100_LAP201_Show.html` select EP100; `3DCP_EP101_Public.html` is excluded.

The supplied shell scripts expect a sibling `FGF/` directory. For the conventional installation, place the checkout at `~/SBC_Streamer_Apps/FGF` and copy the distributed scripts alongside it (do not overwrite an existing launcher without a backup):

```bash
# From the installed FGF repository with the complete launcher files
install -m 755 launchers/3DCP_BCLaunch.sh ../3DCP_BCLaunch.sh
install -m 755 launchers/FGF_Relay_Desk.sh ../FGF_Relay_Desk.sh
bash ../3DCP_BCLaunch.sh --dry-run
```

Use `--choose-root` once if the previous JSON configuration is absent or its directory keys are not recognized. This remembers a search folder separately and opens the chosen Show. Use `--root '/path/to/episodes' --dry-run` for a temporary non-launching test. The existing JSON is not rewritten. Always review the dry-run selection before a show.

For SB&C registration, see the [Streamer Board & Console launcher instructions](https://github.com/DigiMancer3D/Streamer-Board-Console#field-guide-forge-launchers). A separate launcher directory avoids an existing adapter-ID collision when multiple scripts share a parent folder.

## Web sources & evidence

| Route | Purpose |
| --- | --- |
| Auto | Supported embeds, direct media and original-link fallback |
| Presenter still | Local image of relevant evidence |
| External browser | Open separately for presentation/capture |
| Tab Relay | Mirror an explicitly authorized browser tab/window |
| Relay Desk | Reuse and control the native source window |
| Grayjay | External supported video playback |
| Reader Brief | Presenter-written notes or permitted excerpts |

FGF does not bypass a site's embedding or access restrictions. Local relay and capture still depend on browser/desktop permissions; external websites require their own connectivity and authorization.

## Broadcaster controls

| Control | Action |
| --- | --- |
| W / S | Next / previous page |
| A / D | First / last page |
| OBS-View / Full-Proof | Switch stage layout |
| Fullscreen / Return Screen | Enter/leave fullscreen |
| FGF Focus | Restore presenter focus |
| Auto Cues | Enable/suspend studio actions |
| QR toggle | Request QR-DATA / FULL-DATA |
| Chat Thank You | Include optional audience thank-you page (initially off) |
| Esc | Return from supported timed/hold scenes |

Browser autoplay may require a manual start for timed media. FGF's keyboard navigation works when the presenter interface has focus; embedded pages or other applications may consume keys.

## Publishing and privacy

| Output | Use | Sharing |
| --- | --- | --- |
| `.fgf` | Editable project and production settings | Private unless separately sanitized |
| Show HTML | Presenter, OBS and paired studio controls | Private |
| Public HTML | Audience guide or website | Review before publication |
| `.script`, `.fgfmap`, research notes | Inputs and mapping data | Review separately |

Privacy checks do not block saving or Show export. Public exports exclude Studio Cues configuration and redact local-file attachments; included text and URLs may still be visible. Mark Ready is a workflow indicator, not a privacy guarantee. Never publish pairing codes, relay connection links, private Show files, actual collections, local configuration JSON, backups, IPC commands or personal paths. Automated data is sent locally to DCW, but its latest payload can remain in the runtime command mailbox; it is not a saved card. Review every public export manually.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Manual cue works, automated one does not | Updated DMS/DCW bridge, complete catalog import, registered Base Card (0), Auto Cues and Cue Diagnostics |
| Wrong special card | Saved card classification/name and collection; add an explicit manual cue for ambiguous cases |
| Cue fails in an old Show file | Regenerate Show HTML and pair it again |
| Missing catalog | Launch via local helper or import directly |
| Relay won't open | Working Qt runtime, native URI association or direct launcher; paste private link |
| No relay preview | Share the native window and approve capture; following works without preview |
| Wrong episode | Run launcher `--dry-run`; confirm search roots and Show filename |
| Hotkeys fail | Restore FGF focus; iframe/global SBC shortcuts are separate |
| Sizing appears unchanged | Regenerate exports and select the actual image/text area |

## Development status

**FGF alpha.49.5** is a development release. The alpha.49.0 bridge introduced live injection; alpha.49.3 simplified the cue controls; alpha.49.4 stabilizes editor drafts; alpha.49.5 updates companion launchers. Older On Change cues that intentionally acted on departure should be reviewed because Change now refers to the destination. Earlier separate highlight settings are consolidated. Large-collection, navigation, editor and launcher regressions were tested with fixtures and simulated bridge responses; the maintainer also confirmed working live automation, Relay Desk editing, episode selection and SB&C launcher registration in their own studio. This is not a compatibility guarantee for every platform or browser. Native SB&C global shortcuts remain unresolved. See [CHANGELOG.md](CHANGELOG.md) for the recent release history.

## Ecosystem

[DMST](https://github.com/DigiMancer3D/DMST) · [Streamer Board & Console](https://github.com/DigiMancer3D/Streamer-Board-Console) · [DMS Live Switcher](https://github.com/DigiMancer3D/DMS-Live-Switcher) · [Deck Card Widget](https://github.com/DigiMancer3D/Deck-Card-Widget) · [3DChangesPerspectives](https://github.com/DigiMancer3D/3DChangesPerspectives) · [SWAR](https://github.com/DigiMancer3D/3DChangesPerspectives/tree/main/SWAR)

---

Designed by **[DigiMancer3D](https://github.com/DigiMancer3D)** aka **[Z0M8I3D](https://x.com/Z0M8I3D)**.

See the applicable repository license, if provided. This README does not itself grant a license; third-party applications retain their own terms.
