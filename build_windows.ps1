$ErrorActionPreference = "Stop"

python -m pip install -r requirements-build.txt
python -m PyInstaller --clean --noconfirm --onefile --windowed --name ProjectileMotionSimulator gui.py

Write-Host "Executable created at dist/ProjectileMotionSimulator.exe"
