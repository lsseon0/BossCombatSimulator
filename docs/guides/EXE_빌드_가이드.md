# 독립 실행 파일(.exe) 빌드 가이드

이 가이드는 `main_menu.py`를 파이썬 설치 없이 다른 PC에서 실행할 수 있는 `.exe` 파일로 만드는 방법을 설명합니다.

---

## ✅ 최신 업데이트 (2025-11-04)

**문제 해결 완료:**
- ✅ CSV 파일 경로 문제 수정 (exe가 정상 작동)
- ✅ 용량 최적화 완료 (65MB → 36MB, 45% 감소!)

**추가 파일:**
- `resource_path.py` - PyInstaller 환경 지원
- `main_menu_lite.spec` - 경량 버전 빌드 설정
- `build_exe_lite.bat` - 경량 버전 자동 빌드

**자세한 내용**: `용량최적화_가이드.md` 참고

---

## 빌드 방법

### 🌟 방법 1: 경량 버전 (추천! 36MB)

1. **`build_exe_lite.bat` 파일을 더블클릭**
2. 자동으로 빌드 진행 (1-3분 소요)
3. `dist/SoulslikeCombatSimulator_Lite.exe` 생성 (36MB)

**장점:** 45% 작은 크기, 빠른 다운로드/공유

### 방법 2: 일반 버전 (65MB)

1. **`build_exe.bat` 파일을 더블클릭**
2. 자동으로 빌드 진행 (2-5분 소요)
3. `dist/SoulslikeCombatSimulator.exe` 생성 (65MB)

**장점:** 모든 라이브러리 포함

### 방법 2: 수동 실행

터미널/명령 프롬프트에서:

```bash
# 1. PyInstaller 설치
pip install pyinstaller

# 2. EXE 빌드
pyinstaller main_menu.spec

# 3. 완료! dist 폴더 확인
```

---

## 빌드 결과물

빌드 완료 후:

```
FSMTest/
├── dist/
│   └── SoulslikeCombatSimulator.exe  ← 이 파일!
├── build/  (임시 파일, 삭제 가능)
└── ...
```

---

## 배포 방법

### 다른 PC에서 실행하기

1. **`SoulslikeCombatSimulator.exe` 파일을 복사**
2. 다른 PC로 전달 (USB, 이메일, 클라우드 등)
3. **더블클릭하여 실행** - 끝!

**중요**:
- ✅ 파이썬 설치 **불필요**
- ✅ CSV 데이터 파일은 exe에 자동 포함됨
- ✅ 모든 의존성이 포함되어 있음

---

## 파일 크기

- **단일 exe 파일**: 약 65MB
  - matplotlib, numpy, pandas 등 모든 라이브러리 포함
  - data 폴더의 5개 CSV 파일 포함
  - 모든 프로젝트 모듈 (63개 파일) 포함

---

## 문제 해결

### 빌드 실패 시

1. **필수 라이브러리 설치 확인**
   ```bash
   pip install matplotlib numpy pandas
   ```

2. **이전 빌드 삭제**
   ```bash
   rmdir /s /q dist build
   ```

3. **다시 빌드**
   ```bash
   pyinstaller main_menu.spec
   ```

### 실행 시 오류

- **"data 폴더를 찾을 수 없음"** 오류:
  - ✅ **해결됨!** resource_path.py 모듈이 자동으로 경로를 찾습니다
  - CSV 파일은 exe 내부에 포함되어 있습니다

- **matplotlib 오류**:
  - ✅ **해결됨!** spec 파일에 필요한 백엔드가 모두 포함되어 있습니다

- **프로그램이 시작되지 않음**:
  - Windows Defender나 백신 프로그램이 차단할 수 있습니다
  - 예외 추가 또는 임시로 비활성화 후 실행

---

## 고급 설정

### main_menu.spec 파일 수정

#### 1. 아이콘 추가
```python
exe = EXE(
    ...
    icon='icon.ico',  # 아이콘 파일 경로
)
```

#### 2. 콘솔 창 숨기기 (GUI 전용 모드)
```python
exe = EXE(
    ...
    console=False,  # 콘솔 창 숨김
)
```
**주의**: 현재 프로그램은 메뉴 입력을 위해 콘솔이 필요하므로 `True` 유지 권장

#### 3. 폴더 형태로 배포 (디버그용)
spec 파일의 `EXE()` 부분을 다음으로 변경:
```python
exe = EXE(
    pyz,
    a.scripts,
    [],  # 여기를 빈 리스트로
    exclude_binaries=True,  # 추가
    ...
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='SoulslikeCombatSimulator'
)
```

---

## 추가 팁

### 용량 줄이기
1. UPX 압축 활성화 (이미 적용됨)
2. 불필요한 모듈 제외:
   ```python
   excludes=['tkinter.test', 'unittest', 'test']
   ```

### 빌드 속도 향상
- 처음 빌드: 2-5분
- 두 번째 빌드: 30초-1분 (캐시 활용)

---

## 라이선스 및 배포

이 프로젝트를 배포할 때:
1. 포트폴리오 용도로 사용 가능
2. 오픈소스 라이브러리(matplotlib, numpy 등) 라이선스 준수 필요
3. 상업적 배포 시 라이선스 확인 필수

---

## 요약

1. `build_exe.bat` 실행
2. `dist/SoulslikeCombatSimulator.exe` 생성 확인
3. exe 파일을 다른 PC로 복사하여 실행

**끝!** 🎮
