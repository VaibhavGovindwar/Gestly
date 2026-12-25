"""Gestly setup check — stdlib only, safe to run before deps install.

Usage:
    python scripts/doctor.py          # check everything (real app)
    python scripts/doctor.py --demo   # only what the mock demo needs

Exit code 0 = ready for the requested mode, 1 = something is missing.
Nothing here opens the camera, launches PowerPoint, or uses the network.
"""
import argparse
import hashlib
import importlib.util
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OK, WARN, FAIL = "  OK  ", " WARN ", " FAIL "
results = []


def report(status, label, detail=""):
    results.append(status)
    print(f"[{status}] {label}" + (f" — {detail}" if detail else ""))


def check_python():
    v = sys.version_info
    label = f"Python {v.major}.{v.minor}.{v.micro} ({platform.system()} {platform.machine()})"
    if v < (3, 10):
        report(FAIL, label, "Gestly needs Python 3.10+; 3.11 or 3.12 recommended")
    elif v >= (3, 13):
        report(WARN, label, "3.11/3.12 are the safest for MediaPipe wheels; "
                             "if install fails, switch to 3.12")
    else:
        report(OK, label)
    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    if in_venv:
        report(OK, "Running inside a virtual environment", sys.prefix)
    else:
        report(WARN, "Not running inside .venv",
               "run the setup task first, then use the .venv interpreter")


def check_import(module, label, needed_for, fix):
    if importlib.util.find_spec(module) is not None:
        report(OK, f"{label} importable")
        return True
    report(FAIL, f"{label} missing", f"needed for {needed_for}; {fix}")
    return False


def check_model():
    model = ROOT / "models" / "hand_landmarker.task"
    if not model.is_file():
        report(FAIL, "Hand model missing",
               "download hand_landmarker.task from "
               "https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker "
               "and place it at models/hand_landmarker.task "
               "(not needed for --demo)")
        return False
    size_mb = model.stat().st_size / 1_000_000
    if size_mb < 1:
        report(WARN, "Hand model present but suspiciously small",
               f"{size_mb:.2f} MB — check it is not an HTML error page "
               "or a .task.txt file")
        return False
    digest = hashlib.sha256(model.read_bytes()).hexdigest()[:12]
    report(OK, "Hand model present", f"{size_mb:.1f} MB, sha256 starts {digest}")
    return True


def check_config():
    cfg = ROOT / "config" / "settings.json"
    if not cfg.is_file():
        report(WARN, "config/settings.json missing", "defaults will be used")
        return
    try:
        data = json.loads(cfg.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        report(FAIL, "config/settings.json is not valid JSON", str(exc))
        return
    report(OK, "config/settings.json valid",
           f"camera_index={data.get('camera_index', 'default')}")


def check_powerpoint_hint():
    system = platform.system()
    if system == "Darwin":
        app = Path("/Applications/Microsoft PowerPoint.app")
        if app.exists():
            report(OK, "Microsoft PowerPoint found in /Applications")
        else:
            report(WARN, "PowerPoint not found in /Applications",
                   "the real app needs it; the demo does not")
    elif system == "Windows":
        check_import("win32com", "pywin32 (win32com)", "talking to PowerPoint",
                     "re-run setup so requirements.txt installs it")
    else:
        report(WARN, f"{system} is not a target platform",
               "demo/tests only; real app targets Windows and macOS")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="doctor")
    ap.add_argument("--demo", action="store_true",
                    help="only check what the mock demo needs")
    args = ap.parse_args(argv)

    print(f"Gestly doctor — project root: {ROOT}\n")
    if not (ROOT / "requirements.txt").is_file():
        report(FAIL, "requirements.txt not found next to scripts/",
               "open the Gestly project root folder in VS Code")
    check_python()
    fix = "run 'Gestly: 1 Setup' (or pip install -r requirements.txt in .venv)"
    demo_ready = check_import("PySide6", "PySide6", "the UI and demo", fix)
    if args.demo:
        check_config()
        print()
        if demo_ready:
            print("Demo-ready. Run: python -m gestly.app.main --demo")
            return 0
        print("Not demo-ready yet — fix the FAIL lines above.")
        return 1

    real_ready = demo_ready
    real_ready &= check_import("cv2", "OpenCV (cv2)", "the webcam", fix)
    real_ready &= check_import("mediapipe", "MediaPipe", "hand tracking", fix)
    if importlib.util.find_spec("pynput") is None:
        report(WARN, "pynput missing",
               "global hotkey will be unavailable; everything else still works")
    else:
        report(OK, "pynput importable (global hotkey)")
    real_ready &= check_model()
    check_config()
    check_powerpoint_hint()
    print()
    if real_ready:
        print("Real-app ready. Start a PowerPoint slideshow, then run: "
              "python -m gestly.app.main")
        return 0
    print("Not real-app ready yet — fix the FAIL lines above. "
          "The demo needs only PySide6: python scripts/doctor.py --demo")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
