#!/usr/bin/env python3
"""Set up the optional Relay Desk and Grayjay companions for FGF on CachyOS."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile
from threading import Thread

SYSTEM_PYTHON = "/usr/bin/python3"
QT_PACKAGE = "python-pyqt6-webengine"
GRAYJAY_ID = "app.grayjay.Grayjay"
FLATHUB_REPO = "https://flathub.org/repo/flathub.flatpakrepo"
GRAYJAY_DOWNLOAD = "https://grayjay.app/desktop/"


def xdg_path(variable, fallback):
    value = Path(os.environ.get(variable, ""))
    return value if value.is_absolute() else Path.home() / fallback


def write_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as output:
        temp = Path(output.name)
        try:
            output.write(content)
            output.close()
            temp.chmod(0o644)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def desktop_arg(value):
    if any(char in value for char in "\n\r\t\0"):
        raise ValueError("Choose an installation directory without control characters.")
    value = value.replace("%", "%%")
    for char in ('\\', '"', "`", '$'):
        value = value.replace(char, "\\" + char)
    return '"' + value.replace("\\", "\\\\") + '"'


def menu_entry(script, index_html):
    desktop = xdg_path("XDG_DATA_HOME", ".local/share") / "applications" / "fgf-companion-setup.desktop"
    command = " ".join((SYSTEM_PYTHON, desktop_arg(str(script)), desktop_arg(str(index_html))))
    content = ("[Desktop Entry]\nType=Application\nName=FGF Companion Setup\n"
               "Comment=Set up Relay Desk and Grayjay for Field Guide Forge\n"
               f"Exec={command}\nIcon=applications-multimedia\n"
               "Terminal=false\nCategories=Utility;\n")
    return desktop, content


def quiet_run(command):
    return subprocess.run(command, capture_output=True, text=True, check=False)


def pacman_install(package):
    pacman = shutil.which("pacman")
    sudo = shutil.which("sudo")
    if not pacman or not sudo:
        raise RuntimeError(f"Install {package} with your Linux package manager, then open setup again.")
    print(f"Installing {package} through pacman. Answer the prompts in this window.", flush=True)
    subprocess.run([sudo, pacman, "-S", "--needed", package], check=True)


def qt_test():
    return quiet_run([SYSTEM_PYTHON, "-I", "-c", "from PyQt6.QtWebEngineWidgets import QWebEngineView"])


def run_relay(script, html):
    python = SYSTEM_PYTHON
    if qt_test().returncode:
        runtime = xdg_path("XDG_DATA_HOME", ".local/share") / "fgf-companions/relay-qt"
        python = str(runtime / "bin/python")
        probe = [python, "-I", "-c", "from PyQt6.QtWebEngineWidgets import QWebEngineView"]
        if not Path(python).is_file() or quiet_run(probe).returncode:
            print("Installing Qt for Relay Desk in your user account. This may take a few minutes.", flush=True)
            subprocess.run([SYSTEM_PYTHON, "-m", "venv", str(runtime)], check=True)
            subprocess.run([python, "-m", "pip", "--isolated", "install", "--only-binary=:all:",
                            "--timeout", "20", "--retries", "1", "PyQt6-WebEngine"], check=True)
        subprocess.run(probe, check=True)
    subprocess.run([python, "-I", str(script.with_name("relay_desk.py")),
                    "--open-browser", str(html)], check=True)


def grayjay_preference():
    return xdg_path("XDG_CONFIG_HOME", ".config") / "fgf-companions" / "grayjay-executable"


def executable(path):
    return path.is_file() and os.access(path, os.X_OK)


def native_grayjay():
    preference = grayjay_preference()
    if preference.is_file():
        value = Path(preference.read_text(encoding="utf-8").strip()).expanduser()
        if not value.is_absolute() or not executable(value):
            raise RuntimeError("The selected Grayjay executable is unavailable. Choose Grayjay folder again in setup.")
        return value
    for name in ("grayjay", "Grayjay", "Grayjay.Desktop"):
        value = shutil.which(name)
        if value:
            return Path(value)
    return None


def run_grayjay():
    native = native_grayjay()
    if native:
        print("Opening your existing Grayjay installation.", flush=True)
        subprocess.run([str(native)], cwd=native.parent, check=True)
        return
    flatpak = shutil.which("flatpak")
    if not flatpak:
        pacman_install("flatpak")
        flatpak = shutil.which("flatpak")
        if not flatpak:
            raise RuntimeError("Flatpak is unavailable after setup. Reopen FGF Companion Setup and try again.")

    scopes = ("--user", "--system")
    scope = next((scope for scope in scopes if quiet_run([flatpak, "info", scope, GRAYJAY_ID]).returncode == 0), None)
    if not scope:
        scope = "--user"
        print("Installing Grayjay from Flathub for your account. Confirm the Flatpak prompt.", flush=True)
        subprocess.run([flatpak, "remote-add", scope, "--if-not-exists", "flathub", FLATHUB_REPO], check=True)
        subprocess.run([flatpak, "install", scope, "flathub", GRAYJAY_ID], check=True)
    print("Opening Grayjay Desktop.", flush=True)
    subprocess.run([flatpak, "run", scope, GRAYJAY_ID], check=True)


def open_terminal(script, job, html):
    command = [SYSTEM_PYTHON, str(script), "--job", job, str(html)]
    terminal_args = (
        ("konsole", "--separate", "-e"),
        ("x-terminal-emulator", "-e"),
        ("xterm", "-hold", "-e"),
    )
    for terminal, *options in terminal_args:
        binary = shutil.which(terminal)
        if binary:
            return subprocess.Popen([binary, *options, *command])
    raise RuntimeError("Open Konsole and run the setup command shown in the README.")


def gui(script, html):
    import tkinter as tk
    from tkinter import filedialog, ttk

    root = tk.Tk()
    root.title("FGF Companion Setup")
    root.minsize(570, 365)
    root.columnconfigure(0, weight=1)
    panel = ttk.Frame(root, padding=22)
    panel.grid(sticky="nsew")
    panel.columnconfigure(0, weight=1)
    ttk.Label(panel, text="FGF Companion Setup", font=("TkDefaultFont", 17, "bold")).grid(sticky="w")
    status = tk.StringVar(value="Choose a companion. Setup opens Konsole when it needs your approval.")
    running = {}
    document = tk.StringVar(value=str(html))

    def choose_document():
        path = filedialog.askopenfilename(
            parent=root, title="Choose FGF Show or Broadcast HTML",
            initialdir=Path(document.get()).parent,
            filetypes=[("HTML", "*.html *.htm")])
        if path:
            document.set(path)

    def start(job):
        selected = Path(document.get())
        if job == "relay" and not selected.is_file():
            status.set("Choose the installed FGF editor or a Show or Broadcast HTML file.")
            return
        prior = running.get(job)
        if prior and prior.returncode is None:
            status.set("That companion is already starting or running. Check its Konsole window. Close it before retrying.")
            return
        try:
            proc = open_terminal(script, job, selected)
        except (OSError, RuntimeError) as error:
            status.set(str(error))
            return
        running[job] = proc
        Thread(target=proc.wait, daemon=True).start()
        status.set("Answer any prompts in Konsole. FGF opens already paired with Relay Desk." if job == "relay"
                   else "Answer any prompts in Konsole. Grayjay opens when setup finishes.")

    relay = ttk.LabelFrame(panel, text="Relay Desk", padding=12)
    relay.grid(sticky="ew", pady=(14, 9))
    relay.columnconfigure(0, weight=1)
    ttk.Label(relay, textvariable=document, wraplength=485).grid(columnspan=2, sticky="w")
    ttk.Button(relay, text="Set up & open Relay Desk", command=lambda: start("relay")).grid(row=1, column=0, sticky="w", pady=(8, 0))
    ttk.Button(relay, text="Choose Show / Broadcast HTML…", command=choose_document).grid(row=1, column=1, sticky="e", pady=(8, 0))

    def choose_grayjay():
        path = filedialog.askdirectory(parent=root, title="Choose the extracted Grayjay folder", initialdir=Path.home())
        if not path:
            return
        try:
            folder = Path(path).resolve()
            candidates = {
                item.resolve()
                for pattern in ("*", "*/*", "*/*/*")
                for item in folder.glob(pattern)
                if item.name in ("Grayjay", "Grayjay.Desktop", "grayjay")
                and executable(item) and item.resolve().is_relative_to(folder)
            }
            if len(candidates) != 1:
                status.set("Choose the extracted Grayjay folder containing one runnable Grayjay installation.")
                return
            candidate = candidates.pop()
            write_file(grayjay_preference(), str(candidate) + "\n")
        except OSError as error:
            status.set(str(error))
            return
        status.set("Grayjay executable saved. Click Set up & open Grayjay to use it.")

    def open_download():
        binary = shutil.which("xdg-open")
        if not binary:
            status.set(GRAYJAY_DOWNLOAD)
            return
        try:
            proc = subprocess.Popen([binary, GRAYJAY_DOWNLOAD])
            Thread(target=proc.wait, daemon=True).start()
        except OSError as error:
            status.set(str(error))

    grayjay = ttk.LabelFrame(panel, text="Grayjay Desktop", padding=12)
    grayjay.grid(sticky="ew", pady=(0, 10))
    ttk.Button(grayjay, text="Set up & open Grayjay", command=lambda: start("grayjay")).grid(row=0, column=0, padx=(0, 6))
    ttk.Button(grayjay, text="Choose Grayjay folder…", command=choose_grayjay).grid(row=0, column=1, padx=(0, 6))
    ttk.Button(grayjay, text="FUTO download", command=open_download).grid(row=0, column=2)
    ttk.Label(panel, textvariable=status, wraplength=520, justify="left").grid(sticky="ew")
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", nargs="?", type=Path, default=Path.home() / "SBC_Streamer_Apps" / "FGF" / "index.html")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--job", choices=("relay", "grayjay"))
    mode.add_argument("--register-menu", action="store_true")
    mode.add_argument("--unregister-menu", action="store_true")
    options = parser.parse_args()
    script = Path(__file__).resolve()
    html = options.html.expanduser().resolve()
    try:
        if options.register_menu or options.unregister_menu:
            desktop, content = menu_entry(script, html)
            if options.register_menu:
                write_file(desktop, content)
                print("Open FGF Companion Setup from the KDE application menu.")
            elif desktop.is_file() and desktop.read_text(encoding="utf-8") == content:
                desktop.unlink()
        elif options.job == "relay":
            if not html.is_file():
                raise RuntimeError(f"Could not find FGF HTML at {html}")
            run_relay(script, html)
        elif options.job == "grayjay":
            run_grayjay()
        else:
            gui(script, html)
    except KeyboardInterrupt:
        return 130
    except (OSError, RuntimeError, subprocess.CalledProcessError, ImportError, ValueError) as error:
        print(f"FGF Companion Setup stopped. {error}", file=sys.stderr, flush=True)
        if options.job and sys.stdin.isatty():
            try:
                input("Press Enter to close this setup window.")
            except (EOFError, KeyboardInterrupt):
                pass
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
