import subprocess
import os
import sys

def main():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    dashboard = os.path.join(
        BASE_DIR,
        "main",
        "src",
        "template",
        "views",
        "dashboard.py"
    )

    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        dashboard
    ]

    subprocess.run(cmd)

if __name__ == "__main__":
    main()
