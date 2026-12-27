@echo off
REM ========================================
REM Soulslike Combat Simulator - EXE 빌드 스크립트
REM ========================================

echo ========================================
echo EXE 파일 빌드 시작...
echo ========================================
echo.

REM PyInstaller 설치 확인
echo [1/3] PyInstaller 설치 확인 중...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller가 설치되어 있지 않습니다. 설치 중...
    pip install pyinstaller
) else (
    echo PyInstaller가 이미 설치되어 있습니다.
)
echo.

REM 이전 빌드 정리
echo [2/3] 이전 빌드 파일 정리 중...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
echo 정리 완료!
echo.

REM PyInstaller 실행
echo [3/3] EXE 파일 생성 중... (시간이 걸릴 수 있습니다)
pyinstaller main_menu.spec

echo.
echo ========================================
if exist dist\SoulslikeCombatSimulator.exe (
    echo 빌드 성공!
    echo.
    echo 실행 파일 위치: dist\SoulslikeCombatSimulator.exe
    echo.
    echo 배포 방법:
    echo 1. dist 폴더의 SoulslikeCombatSimulator.exe를 복사
    echo 2. 다른 PC에서 실행 (파이썬 설치 불필요)
    echo.
    echo 주의: data 폴더는 자동으로 exe에 포함됩니다.
) else (
    echo 빌드 실패! 오류 메시지를 확인하세요.
)
echo ========================================
echo.
pause
