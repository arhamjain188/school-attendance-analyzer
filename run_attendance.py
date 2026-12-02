
import os
import sys
import subprocess

folder = os.path.dirname(os.path.abspath(__file__))

app_file = os.path.join(
    folder,
    "attendance_analyzer_v3.py"
)

subprocess.run([
    sys.executable,
    "-m",
    "streamlit",
    "run",
    app_file
])
