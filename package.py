"""
AETHER Packaging Script
Creates portable ZIP with embedded Python.

Run: python package.py
Output: AETHER_Portable.zip
"""

import os
import shutil
import subprocess
import sys
import zipfile
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
BUILD_DIR = PROJECT_ROOT / "portable_build"
OUTPUT_ZIP = PROJECT_ROOT / "AETHER_Portable.zip"

PYTHON_VERSION = "3.12.1"
PYTHON_EMBED_URL = f"https://www.python.org/ftp/python/{PYTHON_VERSION}/python-{PYTHON_VERSION}-embed-amd64.zip"
GET_PIP_URL = "https://bootstrap.pypa.io/get-pip.py"

REQUIREMENTS = [
    "PyQt6",
    "ollama",
    "SpeechRecognition",
    "pyttsx3",
    "pyaudio",
    "psutil",
    "GPUtil",
    "requests",
    "schedule",
    "pyautogui",
    "mss",
    "Pillow",
    "comtypes",
    "pywin32",
    "keyboard",
    "pynput",
]


def log(msg):
    print(f"[PACKAGE] {msg}")


def clean():
    log("Cleaning old build...")
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    if OUTPUT_ZIP.exists():
        OUTPUT_ZIP.unlink()
    BUILD_DIR.mkdir()


def download_python():
    log(f"Downloading Python {PYTHON_VERSION} embeddable (~25 MB)...")
    zip_path = BUILD_DIR / "python_embed.zip"
    urllib.request.urlretrieve(PYTHON_EMBED_URL, zip_path)

    log("Extracting Python...")
    python_dir = BUILD_DIR / "python"
    python_dir.mkdir()
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(python_dir)
    zip_path.unlink()

    pth_files = list(python_dir.glob("python*._pth"))
    if pth_files:
        pth_file = pth_files[0]
        content = pth_file.read_text()
        content = content.replace("#import site", "import site")
        if "Lib\\site-packages" not in content:
            content = "Lib\\site-packages\n" + content
        pth_file.write_text(content)
        log(f"Patched {pth_file.name}")

    return python_dir


def install_pip(python_dir):
    log("Installing pip in embedded Python...")
    get_pip = BUILD_DIR / "get-pip.py"
    urllib.request.urlretrieve(GET_PIP_URL, get_pip)

    python_exe = python_dir / "python.exe"
    subprocess.run([str(python_exe), str(get_pip), "--no-warn-script-location"], check=True)
    get_pip.unlink()


def install_packages(python_dir):
    log("Installing packages (3-5 min)...")
    python_exe = python_dir / "python.exe"
    pip_cmd = [str(python_exe), "-m", "pip", "install", "--no-warn-script-location"]

    for pkg in REQUIREMENTS:
        log(f"  Installing {pkg}...")
        try:
            subprocess.run(pip_cmd + [pkg], check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as e:
            log(f"  WARNING: {pkg} failed: {e.stderr[:200]}")


def copy_app():
    log("Copying app files...")
    app_dir = BUILD_DIR / "app"
    app_dir.mkdir()

    shutil.copy(PROJECT_ROOT / "main.py", app_dir / "main.py")

    for folder in ["ui", "core", "data"]:
        src = PROJECT_ROOT / folder
        if src.exists():
            shutil.copytree(src, app_dir / folder)
            log(f"  Copied {folder}/")

    icon = PROJECT_ROOT / "icon.ico"
    if icon.exists():
        shutil.copy(icon, app_dir / "icon.ico")
        shutil.copy(icon, BUILD_DIR / "icon.ico")


def patch_main():
    log("Patching main.py for portable mode...")
    app_main = BUILD_DIR / "app" / "main.py"
    content = app_main.read_text(encoding='utf-8')

    patch = '''import sys
import os

# Portable mode setup
_app_dir = os.path.dirname(os.path.abspath(__file__))
if _app_dir not in sys.path:
    sys.path.insert(0, _app_dir)
os.chdir(_app_dir)

'''
    if "Portable mode setup" not in content:
        content = patch + content
        app_main.write_text(content, encoding='utf-8')


def create_launcher():
    log("Creating launchers...")

    # BAT files (fallback)
    bat_content = '@echo off\ntitle AETHER\ncd /d "%~dp0"\nstart "" "%~dp0python\\pythonw.exe" "%~dp0app\\main.py"\nexit\n'
    (BUILD_DIR / "AETHER.bat").write_text(bat_content)

    debug_bat = '@echo off\ntitle AETHER Debug\ncd /d "%~dp0"\n"%~dp0python\\python.exe" "%~dp0app\\main.py"\npause\n'
    (BUILD_DIR / "AETHER_debug.bat").write_text(debug_bat)

    # === Build AETHER.exe launcher ===
    log("Building AETHER.exe launcher...")
    try:
        # Tiny launcher script
        launcher_py = BUILD_DIR / "_launcher.py"
        launcher_py.write_text(
            'import os\n'
            'import sys\n'
            'import subprocess\n'
            '\n'
            'if __name__ == "__main__":\n'
            '    if getattr(sys, "frozen", False):\n'
            '        base = os.path.dirname(sys.executable)\n'
            '    else:\n'
            '        base = os.path.dirname(os.path.abspath(__file__))\n'
            '    pythonw = os.path.join(base, "python", "pythonw.exe")\n'
            '    main_py = os.path.join(base, "app", "main.py")\n'
            '    os.chdir(base)\n'
            '    subprocess.Popen([pythonw, main_py], cwd=base)\n'
        )

        # Use main Python (not embedded) to build the launcher exe
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", "pyinstaller"],
            capture_output=True, text=True
        )
        if "Name: pyinstaller" not in result.stdout:
            log("  Installing PyInstaller for launcher build...")
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "pyinstaller"],
                check=True, capture_output=True
            )

        log("  Compiling AETHER.exe (this takes 1-2 min)...")
        icon_path = BUILD_DIR / "icon.ico"
        build_args = [
            sys.executable, "-m", "PyInstaller",
            "--onefile",
            "--windowed",
            "--noconfirm",
            "--name", "AETHER",
            "--distpath", str(BUILD_DIR),
            "--workpath", str(BUILD_DIR / "_pybuild"),
            "--specpath", str(BUILD_DIR / "_pyspec"),
        ]
        if icon_path.exists():
            build_args.extend(["--icon", str(icon_path)])
        build_args.append(str(launcher_py))

        result = subprocess.run(build_args, capture_output=True, text=True, timeout=300)

        # Cleanup build artifacts
        import shutil
        for cleanup_dir in ["_pybuild", "_pyspec"]:
            p = BUILD_DIR / cleanup_dir
            if p.exists():
                shutil.rmtree(p)
        if launcher_py.exists():
            launcher_py.unlink()

        exe_path = BUILD_DIR / "AETHER.exe"
        if exe_path.exists():
            log(f"  ✅ AETHER.exe created ({exe_path.stat().st_size / 1024:.0f} KB)")
        else:
            log(f"  ⚠ AETHER.exe build failed. Output:\n{result.stdout[-500:]}\n{result.stderr[-500:]}")
            log("  Falling back to AETHER.bat")
    except subprocess.TimeoutExpired:
        log("  ⚠ Launcher build timed out, using .bat instead")
    except Exception as e:
        log(f"  ⚠ Could not create .exe: {e}")
        log("  Using AETHER.bat as fallback")

    readme = '''=========================================
       A.E.T.H.E.R - Local AI Assistant
=========================================

QUICK START:
  Double-click AETHER.exe

REQUIREMENTS (for AI features):
  Install Ollama from: https://ollama.com
  Then in Command Prompt:
      ollama pull qwen2.5:3b

TROUBLESHOOTING:
  If app doesn't open, run AETHER_debug.bat
  This shows a console with error messages.

FEATURES:
  - Voice control (mic button)
  - Custom protocols (open apps/websites)
  - Smart AI replies
  - Screenshots
  - Multiple themes
  - Type /help for commands

=========================================
Made by Aarit
=========================================
'''
    (BUILD_DIR / "README.txt").write_text(readme)


def create_zip():
    log("Creating ZIP archive...")
    with zipfile.ZipFile(OUTPUT_ZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for root, dirs, files in os.walk(BUILD_DIR):
            for file in files:
                filepath = Path(root) / file
                arcname = filepath.relative_to(BUILD_DIR)
                zf.write(filepath, arcname=Path("AETHER") / arcname)

    size_mb = OUTPUT_ZIP.stat().st_size / (1024 * 1024)
    log(f"ZIP created: {OUTPUT_ZIP.name} ({size_mb:.1f} MB)")


def main():
    print("=" * 60)
    print("  AETHER Portable Packager")
    print("=" * 60)
    print()

    try:
        clean()
        python_dir = download_python()
        install_pip(python_dir)
        install_packages(python_dir)
        copy_app()
        patch_main()
        create_launcher()
        create_zip()

        print()
        print("=" * 60)
        print(f"  SUCCESS! Output: {OUTPUT_ZIP}")
        print(f"  Size: {OUTPUT_ZIP.stat().st_size / (1024*1024):.1f} MB")
        print("=" * 60)
        print()
        print("To share: send AETHER_Portable.zip to anyone.")
        print("They extract + double-click AETHER.bat")

    except Exception as e:
        log(f"FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()