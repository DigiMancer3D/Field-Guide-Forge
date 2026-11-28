<div align="center">

# 📚 Field Guide Forge (FGF)

### Build the guide. Present the evidence. Run the show. Share the experience.

**Local-first visual authoring · Interactive field guides · SWAR scripts · OBS presentations · Studio automation**

![FGF](https://img.shields.io/badge/FGF-alpha.48.1-F59E0B) ![Studio Cues](https://img.shields.io/badge/Studio_Cues-alpha.6-55d995) ![Frontend](https://img.shields.io/badge/Frontend-HTML%20%2F%20CSS%20%2F%20JS-E34F26?logo=html5&logoColor=white) ![Companions](https://img.shields.io/badge/Companions-Python%20%2F%20Qt-3776AB?logo=python&logoColor=white)

[Features](#what-you-can-build) · [Quick start](#quick-start) · [Companions](#fgf-companion-setup) · [Studio Cues](#studio-cues) · [Publishing](#publishing-and-privacy) · [Ecosystem](#ecosystem)

</div>

---

## What is Field Guide Forge?

Field Guide Forge is a visual editor, research organizer and interactive presentation system created for **3D Changes Perspectives** and the **DigiMancer Streamer Tools** ecosystem. It is also useful independently for tutorials, lectures, research guides, interviews, demonstrations and other source-driven presentations.

Instead of maintaining separate documents for research, presentation and audience follow-up, build an editable `.fgf` project and produce a private **Show HTML** for the presenter or a **Public HTML** guide for viewers. The core application is a single HTML/CSS/JavaScript file; the optional Python tools extend it without making them mandatory for basic editing.

## What you can build

| Workspace | Capabilities |
| --- | --- |
| Visual Composer | Editable pages, rich text, Markdown, FAQs, tables, comparisons, cards, galleries and complex blocks |
| Layout and sizing | Nested and detached sections, grid layouts, horizontal and vertical splits, independently sized regions and text |
| SWAR and documents | Import compatible `.script` files, render structured text, review and edit supported documents in the Reader/Editor |
| Evidence & Media | Source bundles, citations, annotations, images, video, PDFs and web-source presentation options |
| Evidence Locker & Chapter Flow | Organize references and connect the narrative across pages |
| Broadcast Studio | OBS-View, Full-Proof, fullscreen, safe-area sizing, countdown and roll-in/roll-out pages |
| Studio Cues | Page-, source- and block-associated studio actions through paired DMS |
| Relay Controller | Operate a dedicated source window and optionally mirror it inside FGF |
| Publish Studio | Editable project, private presentation and audience-facing HTML exports |

### Advanced FAB controls

Open the floating action button (FAB), choose **Layout → Preview sizing**, and click a visible canvas area or select it from the area menu. Adjust row/column proportions, width, height, text scale (60–240%), alignment and overflow. Supported feature layouts can arrange two, three or four panels side by side; nested regions have their own controls. Explicitly sized nested areas can use an independent text scale. Reset a track group or selected area without resetting the entire page.

Adjust text scaling for manually placed content, including styled paragraphs and headings, while retaining the existing layout controls. The sizing changes carry into newly generated HTML exports. External websites and embedded PDF viewers retain their own typography.

## Quick start

### Requirements

- A modern browser such as LibreWolf, Firefox or Chromium.
- Python 3 and Bash for the recommended Linux launcher.
- Git (if cloning rather than downloading the repository ZIP).
- Optional: OBS Studio, DMS, Deck Card Widget, SB&C, or the companion dependencies described below.

```bash
git clone https://github.com/DigiMancer3D/Field-Guide-Forge.git
cd Field-Guide-Forge
bash ./launch.sh
```

`launch.sh` is the standard **Streamer Board & Console (SB&C)** entry point. It launches the local editor/catalog helper without requiring a terminal to remain open. For standalone basic editing, open `index.html` directly in a browser; automatic `.buttstore` discovery requires the local catalog helper.

### Update an existing installation

Save your work and close FGF. If installed from Git, review local changes and pull the new source in the existing checkout. If installed manually, replace the root `index.html` and add the `companions/alpha47_7/` files, keeping the original `launch.sh`, `browser.sh`, and `studio_cues_alpha4/` helper directory. Back up locally modified files before replacing them. Keep the existing SB&C launch path and regenerate older Show/Public HTML exports to use the latest renderer.

### Source layout

```text
Field-Guide-Forge/
├── index.html
├── launch.sh
├── browser.sh
├── README.md
├── studio_cues_alpha4/
│   ├── fgf_app_launcher.py
│   ├── launch_fgf.py
│   └── stop_fgf.sh
└── companions/
    └── alpha47_7/
        ├── companion_setup.py
        └── relay_desk.py
```

Editor alpha.48.1, Studio Cues alpha.6, the alpha.4 catalog helper and alpha47_7 companion directory use independent version labels. Do not rename the helper directories to match the editor version.

## FGF Companion Setup

The optional desktop setup utility manages **Relay Desk** and **Grayjay Desktop**. Its current setup workflow targets Linux, particularly CachyOS/Arch-based systems with KDE. The main browser editor does not require either companion.

From the repository root, register the desktop menu entry:

```bash
python3 companions/alpha47_7/companion_setup.py --register-menu "$PWD/index.html"
```

Open **FGF Companion Setup** in your application menu, or run it directly:

```bash
python3 companions/alpha47_7/companion_setup.py "$PWD/index.html"
```

The GUI needs Python Tkinter and a supported terminal (Konsole, x-terminal-emulator or xterm). Relay Desk needs PyQt6 WebEngine: setup reuses a working system installation or attempts to create an isolated user-level Python environment and install the required wheels. Network access may be needed for dependency installation. On CachyOS/Arch, a system alternative is `sudo pacman -S --needed python-pyqt6-webengine`. Other distributions may need manual dependency setup.

### Relay Desk & Relay Controller

Relay Desk is a dedicated browser-like window for presenting web sources. **The controls are in FGF**, not in the Relay Desk window itself.

1. Open Companion Setup. Select the editor or use **Choose Show / Broadcast HTML…** to select an exported private presentation.
2. Choose **Set up & open Relay Desk** and respond to any terminal prompts. FGF opens using a local connection link; if it does not open automatically, use the printed link in your browser.
3. Select a page or content block with a web source, open **Relay Controller** and choose **Open source window** or **Go to selected source**.
4. Enable **Follow page and section sources** to navigate the same dedicated window as the presentation changes. Disable it to hold the current source.
5. Use Back, Forward, Reload, Zoom, Scroll and Focus controls. To see the window inside FGF, select **Share source window…** and explicitly authorize it in the browser picker. Hide or show the preview as needed; OBS can also capture the Relay Desk window directly.

Keep the Relay Desk terminal running during the presentation. Closing the source window is not the same as stopping the local helper; use Ctrl+C in its terminal to shut it down. Keep its temporary connection link private.

**Catalog compatibility:** the Relay-hosted editor and the regular SB&C launcher serve different local endpoints. The Relay-hosted editor does not expose `/__fgf/catalog`; manually import a `.buttstore` when needed. If connecting from a different browser origin fails, use the FGF link printed by Relay Desk rather than assuming any existing editor tab can pair.

### Grayjay Desktop

For supported video sources, use Grayjay as a separate playback window for OBS. In Companion Setup, select **Set up & open Grayjay**. The utility can detect an existing native executable, use a selected extracted Grayjay folder, or offer a Flatpak installation. Review and approve any installation prompts. A native download is available from [Grayjay Desktop](https://grayjay.app/desktop/).

In FGF, use **Studios → Web Display / Grayjay** or the video playback route, choose Grayjay, and copy the source URL. Paste it into Grayjay and capture the playback window in OBS as appropriate. This is a presenter-directed URL handoff, not a direct plugin API or automatic playback integration.

To remove only the Companion Setup menu entry, run the following from the same checkout with the same HTML path used for registration:

```bash
python3 companions/alpha47_7/companion_setup.py --unregister-menu "$PWD/index.html"
```

This does not uninstall Qt, Grayjay or FGF.

## Web sources & evidence

Not every site permits embedded playback. FGF provides several presentation routes rather than attempting to circumvent a site's restrictions:

| Route | Use it for |
| --- | --- |
| Auto | Site-permitted embeds, direct media and original-link fallbacks |
| Presenter still | A locally supplied image of the relevant material |
| External browser | Opening the source separately and capturing its window in OBS |
| Tab Relay | Mirroring a user-authorized browser tab or window |
| Relay Desk | Reusing a dedicated controlled source window across the show |
| Grayjay | External playback of supported video sources |
| Reader Brief | Manually authored public notes or a permitted short excerpt, not a scraped live webpage |

Browser sharing is permission-based and depends on browser, desktop and capture support. The relay is local; the websites it opens may still use the internet. Respect source terms, copyright, authentication and framing restrictions. Presenter stills and local media are excluded from Public HTML under the local-file redaction rules.

## Studio Cues

Studio Cues connects a private FGF presentation to a paired DMS setup. Configure Deck Card selection, pinboard (`.sboard`) selection and QR-Data/Full-Data requests for supported page, source and block events.

1. Start [Deck Card Widget](https://github.com/DigiMancer3D/Deck-Card-Widget), [DMS Live Switcher](https://github.com/DigiMancer3D/DMS-Live-Switcher) and any required SB&C pinboard services.
2. Register the cards and boards in DMS. Import a `.buttstore` in FGF or use the regular launcher's catalog discovery.
3. Configure the cues and save the `.fgf` project.
4. Export and open **Show HTML**, then pair it with DMS using the local pairing code.
5. Enable **Auto Cues** to perform the configured actions while presenting, or disable it to navigate without studio changes.

The regular launcher exposes a limited, read-only catalog of card identifiers, labels and recognized classifications, not arbitrary files or full private card payloads. Its default collection location is `~/SBC_Streamer_Apps/user_data/buttstores/`. Unknown studio assets must be registered rather than silently substituted. Pairing codes are not intended to be embedded in projects or public exports.

## Broadcaster controls

| Control | Action |
| --- | --- |
| `W` / `S` | Next / previous page |
| `A` / `D` | First / last page |
| OBS-View / Full-Proof | Switch presentation layouts |
| Fullscreen / Return Screen | Enter or leave fullscreen |
| FGF Focus | Focus the presenter interface |
| Auto Cues | Enable or suspend studio automation |
| QR toggle | Request QR-Data / Full-Data where applicable |
| Chat Thank You | Include the optional audience thank-you page; starts off |
| `Esc` | Return from countdown/hold scene where supported |

Countdown/Sync and roll-in/roll-out pages support timed presentation workflows. Browser autoplay rules may require manual playback. The fullscreen OBS background and safe-area settings support show-specific stage arrangements.

**FGF-BCL:** The optional native C++20/Qt6 Broadcaster Launcher described in earlier documentation selects the latest matching private episode from configured directories, excluding public naming variants. It is a separate utility; its source is not part of the repository tree.

## Publishing and privacy

| Output | Purpose | Share publicly? |
| --- | --- | --- |
| `.fgf` | Editable project, local assets, production planning and cue configuration | Keep private unless independently sanitized |
| Show HTML | Presenter, OBS and optional paired local studio automation | Keep private |
| Public HTML | Audience companion, web hosting or GitHub Pages | After manual review |
| `.script`, `.fgfmap`, research notes | Authoring inputs and private mappings | Review independently |

Use **Publish Studio** to export the intended file. Privacy checks are advisory for the public publishing workflow; they do not prevent you from saving your editable project or generating Show HTML. Public exports omit private studio cue mappings and redact local-file attachments; explicitly included Reader content and public URLs can still be visible. **Mark Ready** is a workflow status, not a security certification.

> [!WARNING]
> Public HTML is not a guarantee that all sensitive information has been removed. Inspect the exported document, links, text, screenshots, QR destinations and media before publishing. Never upload private Show HTML, stream credentials, relay connection links, production notes or unsanitized project files by mistake.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Local card catalog missing | Use `bash ./launch.sh`; in Relay-hosted FGF, import `.buttstore` manually. |
| Relay Desk unavailable | Keep its terminal open, check Qt WebEngine, and open its printed local FGF link. |
| Preview not visible | Open the source window, authorize sharing, then choose Show preview. |
| Site will not embed or play | Use an original link, permitted external presentation route or Reader Brief. |
| Grayjay is not detected | Select the extracted native application folder or use the optional Flatpak setup. |
| Studio cue does not fire | Verify DMS pairing, Auto Cues, registered assets and private Show HTML. |
| Exported text still has old sizing | Regenerate the HTML from the updated editor and reopen the new export. |

## Development status

**FGF 0.1.0-alpha.48.1 + Studio Cues alpha.6** is an alpha development version. The companion scripts remain under `companions/alpha47_7/`. Browser capabilities, media providers, Linux distributions and desktop capture configurations may differ. No cloud account or companion install is required for the core editor; external sources and optional dependency downloads require connectivity. The local catalog and Relay Desk are separate services.

## Ecosystem

FGF belongs to the DigiMancer Streamer Tools family. Use these tools individually or together:

- [DMST, DigiMancer Streamer Tools](https://github.com/DigiMancer3D/DMST): ecosystem hub.
- [Streamer Board & Console](https://github.com/DigiMancer3D/Streamer-Board-Console): launch and organize studio tools.
- [DMS Live Switcher](https://github.com/DigiMancer3D/DMS-Live-Switcher): live studio switching and cue coordination.
- [Deck Card Widget](https://github.com/DigiMancer3D/Deck-Card-Widget): on-screen cards, QR data and full-data displays.
- [3DChangesPerspectives](https://github.com/DigiMancer3D/3DChangesPerspectives): the production workflow that inspired FGF.
- **[SWAR](https://github.com/DigiMancer3D/3DChangesPerspectives/tree/main/SWAR)**: structured show-script authoring and compatible `.script` input for FGF.

---

Designed by **[DigiMancer3D](https://github.com/DigiMancer3D)** aka **[Z0M8I3D](https://x.com/Z0M8I3D)**.

This README describes the project and its integrations; it does not grant a software license. Third-party applications retain their respective licenses and terms.

---

<br></br>
