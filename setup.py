"""
GreenBulk Nutrition - Automated Setup Script
Run: python setup.py
This script checks dependencies, sets up the database, and starts the app.
"""

import subprocess
import sys
import os

def run(cmd, check=True):
    print(f"  → {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"  ✗ ERROR: {result.stderr.strip() or result.stdout.strip()}")
        return False
    print(f"  ✓ Done")
    return True

def check_python():
    print("\n[1/5] Checking Python...")
    v = sys.version_info
    if v.major < 3 or v.minor < 9:
        print(f"  ✗ Python 3.9+ required. You have {v.major}.{v.minor}. Download from https://python.org")
        sys.exit(1)
    print(f"  ✓ Python {v.major}.{v.minor}.{v.micro}")

def install_deps():
    print("\n[2/5] Installing Python packages...")
    if not run(f"{sys.executable} -m pip install -r requirements.txt"):
        print("  ! Try running: pip install -r requirements.txt manually")
        sys.exit(1)

def check_env():
    print("\n[3/5] Checking .env configuration...")
    env_path = os.path.join("backend", ".env")
    example_path = ".env.example"
    if not os.path.exists(env_path):
        if os.path.exists(example_path):
            import shutil
            shutil.copy(example_path, env_path)
            print("  ✓ Created backend/.env from .env.example")
            print("  ! IMPORTANT: Edit backend/.env and set your DB_PASSWORD and Razorpay keys")
        else:
            print("  ! No .env file found. Please create backend/.env")
    else:
        print("  ✓ .env file exists")

def start_backend():
    print("\n[4/5] Starting Flask backend...")
    print("  ✓ Backend will start at http://localhost:5000")
    print("  ! Keep this terminal open. Open a new terminal for frontend.")
    os.chdir("backend")
    os.system(f"{sys.executable} app.py")

if __name__ == "__main__":
    print("=" * 50)
    print("  GreenBulk Nutrition — Project Setup")
    print("=" * 50)
    check_python()
    install_deps()
    check_env()
    start_backend()
