import subprocess
import sys

SCRIPTS = {
    "jarvis": "jarvis.py",
    "3d": "3d.py",
    "api": "api.py",
    "grokapi": "grokapi.py",
    "pythontest": "pythontest.py",
    "python": "python.py",
}


def run_script(script_name: str) -> None:
    script = SCRIPTS.get(script_name)
    if not script:
        print(f"Unknown script: {script_name}\n")
        show_help()
        return

    subprocess.run([sys.executable, script])


def show_help() -> None:
    print("Available scripts:")
    for key, value in SCRIPTS.items():
        print(f"  {key}: {value}")
    print("\nUsage: python run.py <script-name>")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        show_help()
    else:
        run_script(sys.argv[1])
