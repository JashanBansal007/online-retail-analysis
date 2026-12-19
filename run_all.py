"""Fresh-clone entry point: fetch data, build the database, run the analysis."""
import subprocess
import sys

for step in ["src/fetch.py", "src/build_db.py", "src/report.py"]:
    print(f"\n=== {step} ===", flush=True)
    if subprocess.run([sys.executable, step]).returncode != 0:
        sys.exit(f"{step} failed")
