"""One-command launcher: install missing packages, then start Streamlit."""
from pathlib import Path
import subprocess, sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts.bootstrap_dependencies import ensure_python_dependencies
ensure_python_dependencies()
raise SystemExit(subprocess.call([sys.executable, "-m", "streamlit", "run", str(ROOT/"app"/"app.py")], cwd=ROOT))
