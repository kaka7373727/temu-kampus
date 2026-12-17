@echo off
REM Builds TemuKampus.exe (no black console window). Output: dist\TemuKampus.exe
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name TemuKampus main.py
echo.
echo Done. Open the "dist" folder and run TemuKampus.exe
echo The database (temukampus_en.db) will be created next to TemuKampus.exe
pause
