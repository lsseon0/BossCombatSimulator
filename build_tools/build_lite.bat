@echo off
REM ========================================
REM 경량 EXE 빌드 (간편 버전)
REM build_tools 폴더 내에서 실행
REM ========================================

cd %~dp0
pyinstaller main_menu_lite.spec

echo.
echo Build complete!
echo Check: ..\dist\SoulslikeCombatSimulator_Lite.exe
pause
