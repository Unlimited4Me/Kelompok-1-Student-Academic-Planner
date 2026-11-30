@echo off
setlocal
pushd "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Create the virtual environment and install requirements first. See README.md.
    popd
    exit /b 1
)
".venv\Scripts\python.exe" -c "import sys; assert sys.platform == 'win32' and sys.version_info[:2] == (3, 13), 'Windows Python 3.13 required'"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install -r requirements-build.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 goto fail
".venv\Scripts\python.exe" test_regression.py
if errorlevel 1 goto fail
if exist "dist\StudentPlanner-Windows.zip" del /q "dist\StudentPlanner-Windows.zip"
if exist "dist\StudentPlanner-Windows.zip" goto fail
".venv\Scripts\python.exe" -m PyInstaller --clean --noconfirm StudentPlanner.spec
if errorlevel 1 goto fail
if not exist "dist\StudentPlanner\StudentPlanner.exe" goto fail
if not exist "dist\StudentPlanner\_internal\" goto fail
".venv\Scripts\python.exe" -m zipfile -c "dist\StudentPlanner-Windows.zip" "dist\StudentPlanner"
if errorlevel 1 goto fail
echo.
echo Build complete. Test dist\StudentPlanner\StudentPlanner.exe before sharing the ZIP.
echo Release ZIP: dist\StudentPlanner-Windows.zip
popd
exit /b 0
:fail
echo Build failed. Review the error above. Do not distribute an old ZIP.
popd
exit /b 1
