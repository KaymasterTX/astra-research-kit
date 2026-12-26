@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
set "PY=python"
if exist "runtime\python.exe" set "PY=runtime\python.exe"
"%PY%" -B -X utf8 ultra_rounds.py --brief example-brief.md --out "preview-%RANDOM%-%RANDOM%" --rounds 1
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo Check README.md and extract the entire ZIP before starting.
popd
if /I not "%~1"=="--no-pause" pause
exit /b %RC%
