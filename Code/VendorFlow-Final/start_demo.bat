@echo off
setlocal
cd /d "%~dp0"
set "VF_PYTHON=.venv\Scripts\python.exe"
if defined VENDORFLOW_PYTHON (
 set "VF_PYTHON=%VENDORFLOW_PYTHON%"
 goto ready
)
if exist "%VF_PYTHON%" goto ready
if exist "..\..\work\venv\Scripts\python.exe" (
 set "VF_PYTHON=..\..\work\venv\Scripts\python.exe"
 if not defined SQLITE_PATH set "SQLITE_PATH=%~dp0..\..\work\vendorflow.sqlite3"
 goto ready
)
python -m venv .venv
if errorlevel 1 goto fail
:ready
"%VF_PYTHON%" scripts\ensure_requirements.py || goto fail
"%VF_PYTHON%" manage.py migrate --noinput || goto fail
"%VF_PYTHON%" manage.py seed_demo || goto fail
"%VF_PYTHON%" manage.py check || goto fail
echo Open http://127.0.0.1:8000/ when Django reports that the server is ready.
"%VF_PYTHON%" manage.py runserver 127.0.0.1:8000 --noreload
if errorlevel 1 goto fail
exit /b 0
:fail
echo Startup failed. Review the command output above.
pause
exit /b 1
