@echo off
REM Builds a single-file Windows app: dist\CellularAutomataSimulator.exe
REM Needs Python installed on THIS computer (only for building, not for users).
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name CellularAutomataSimulator --add-data "assets;assets" --add-data "docs;docs" main.py
echo.
echo Done. Your app is in the "dist" folder: CellularAutomataSimulator.exe
pause
