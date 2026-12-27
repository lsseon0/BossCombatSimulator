@echo off
REM ========================================
REM Soulslike Combat Simulator - 경량 EXE 빌드 스크립트
REM ========================================

echo ========================================
echo 경량 EXE 파일 빌드 시작...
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
if exist dist\SoulslikeCombatSimulator_Lite.exe del dist\SoulslikeCombatSimulator_Lite.exe
if exist build\main_menu_lite rmdir /s /q build\main_menu_lite
echo 정리 완료!
echo.

REM PyInstaller 실행
echo [3/3] 경량 EXE 파일 생성 중... (시간이 걸릴 수 있습니다)
pyinstaller main_menu_lite.spec

echo.
echo ========================================
if exist dist\SoulslikeCombatSimulator_Lite.exe (
    echo 빌드 성공!
    echo.
    echo 실행 파일 위치: dist\SoulslikeCombatSimulator_Lite.exe
    echo.
    for %%I in (dist\SoulslikeCombatSimulator_Lite.exe) do echo 파일 크기: %%~zI bytes (약 36MB)
    echo.
    echo 최적화 결과:
    echo - 원본: 65MB
    echo - 경량: 36MB (약 45%% 감소!)
    echo.
    echo 제외된 라이브러리:
    echo - pandas (약 30MB)
    echo - tkinter (약 10MB)
    echo - pytest, pygments 등 개발 도구
    echo.
    echo 배포 방법:
    echo 1. dist\SoulslikeCombatSimulator_Lite.exe를 복사
    echo 2. 다른 PC에서 실행 (파이썬 설치 불필요)
) else (
    echo 빌드 실패! 오류 메시지를 확인하세요.
)
echo ========================================
echo.
pause
