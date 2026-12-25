@echo off
rem Double-click to play. With arguments it runs the plain command-line game instead.
cd /d "%~dp0"
rem the usual home of uv, in case this window has not heard of it yet
set "PATH=%PATH%;%USERPROFILE%\.local\bin"
where uv >nul 2>nul
if errorlevel 1 (
  echo uv is not installed. See https://docs.astral.sh/uv/ and then run this again.
  pause
  exit /b 1
)
if not "%~1"=="" (
  uv run play.py %*
  exit /b
)
chcp 65001 >nul
title SELECT * FROM BASEMENT
mode con cols=100 lines=48
color 0A
uv run adventure.py
pause
