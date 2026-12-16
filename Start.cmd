@echo off
setlocal
pushd "%~dp0" || exit /b 1
set PYTHONUTF8=1
py -3 -c "import tkinter,sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 (
 py -3 app.py
 goto done
)
python -c "import tkinter,sys;sys.exit(sys.version_info < (3,10))" >nul 2>&1
if not errorlevel 1 (
 python app.py
 goto done
)
echo Python 3.10+ with Tcl/Tk is required.
echo https://www.python.org/downloads/windows/
pause
goto end
:done
if errorlevel 1 pause
:end
popd
