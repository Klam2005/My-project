
@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
title BeautyRec Lab

pushd "%~dp0" || exit /b 1

if not exist "mo_web.py" (
    echo Khong tim thay mo_web.py
    pause
    exit /b 1
)

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" mo_web.py
    if not errorlevel 1 goto success
)

where py >nul 2>nul
if not errorlevel 1 (
    py -3 mo_web.py
    if not errorlevel 1 goto success
)

where python >nul 2>nul
if not errorlevel 1 (
    python mo_web.py
    if not errorlevel 1 goto success
)

echo Khong the chay Python. Hay kiem tra lai Python.
pause
popd
exit /b 1

:success
popd
exit /b 0
