@echo off
setlocal
cd /d "%~dp0"
set "VF_PYTHON=.venv\Scripts\python.exe"
if not exist "%VF_PYTHON%" python -m venv .venv
if errorlevel 1 goto fail
"%VF_PYTHON%" -m pip install -r requirements-test.txt || goto fail
"%VF_PYTHON%" -m pip check || goto fail
"%VF_PYTHON%" manage.py check || goto fail
"%VF_PYTHON%" manage.py makemigrations --check --dry-run || goto fail
"%VF_PYTHON%" -m unittest discover -s tests -v || goto fail
"%VF_PYTHON%" manage.py test market -v 2 || goto fail
if defined CHROMIUM_PATH goto browser
"%VF_PYTHON%" -m playwright install chromium || goto fail
:browser
"%VF_PYTHON%" manage.py test market.browser_checks -v 2 || goto fail
echo Routing, application and browser checks passed.
pause
exit /b 0
:fail
echo Verification failed. Review the command output above.
pause
exit /b 1
