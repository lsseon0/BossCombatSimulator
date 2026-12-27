# Soulslike Boss Fight Simulator

소울라이크(Dark Souls, Elden Ring 스타일) 전투 AI 시스템 - **Behavior Tree + FSM 하이브리드 아키텍처**

## 프로젝트 개요

이 프로젝트는 **게임 AI 프로그래밍**의 핵심 패턴인 **Behavior Tree(행동 트리)**와 **Finite State Machine(FSM)**을 결합한 하이브리드 아키텍처로 구현된 보스 전투 시뮬레이터입니다.

### 핵심 특징

- **하이브리드 AI 아키텍처**: Behavior Tree로 전략적 의사결정, FSM으로 복잡한 액션 실행
- **소울라이크 메커니즘**: Telegraph → Execute → Recovery 공격 패턴
- **플레이어 메커니즘**: Dodge (i-frames), Parry (타이밍), Stamina 관리
- **Phase 시스템**: 보스 체력에 따른 3단계 난이도 증가
- **실시간 시각화**: 4-Panel 인터페이스로 전투 상태 표시
- **부드러운 카메라**: Lerp 기반 스무스 카메라가 액션을 자동 추적
- **속성 시스템**: 5가지 속성(물리/화염/얼음/번개/암흑) 피해 계산
- **데이터 드리븐**: CSV 기반 캐릭터/보스/스킬 관리 (10종 캐릭터, 15종 보스, 31종 스킬)

---

## 실행 방법

### 빠른 시작

```bash
# 빠른 데모 (입력 불필요)
python test_soulslike.py

# 풀 버전 (난이도 선택 가능)
python main_soulslike.py
```

### 필요 라이브러리

```bash
pip install matplotlib numpy
```

---

## 아키텍처

### 3계층 하이브리드 구조

```
┌─────────────────────────────────────────┐
│  Behavior Tree (전략 레이어)             │
│  - Phase별 패턴 선택                     │
│  - 거리 기반 행동 결정                   │
│  - 쿨다운 관리                           │
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│  FSM Actions (실행 레이어)               │
│  - Telegraph → Execute → Recovery       │
│  - 복잡한 콤보 체인                      │
│  - 타이밍 제어                           │
└──────────────┬──────────────────────────┘
               ▼
┌─────────────────────────────────────────┐
│  Entity System (물리 레이어)            │
│  - 위치, 속도, 체력                      │
│  - 기본 물리 시스템                      │
└─────────────────────────────────────────┘
```

---

## 파일 구조 (17개 파일)

### 핵심 파일

```
main_soulslike.py          - 메인 실행 파일 (선택형)
test_soulslike.py          - 빠른 테스트 파일
README_SOULSLIKE.md        - 상세 매뉴얼
```

### Soulslike 시스템

```
soulslike_boss.py          - 보스 엔티티 (Phase, Telegraph, Vulnerable)
soulslike_fsm.py           - 보스 공격 패턴 FSM (7종 공격)
soulslike_builders.py      - Behavior Tree 빌더
soulslike_visualizer.py    - 4-Panel 시각화
player_controller.py       - 플레이어 (Dodge/Parry/Attack)
player_ai.py               - AI 플레이어 컨트롤러
```

### 하이브리드 시스템

```
hybrid_monster.py          - 하이브리드 몬스터 베이스
hybrid_fsm.py              - FSM 액션 시스템
hybrid_bt_nodes.py         - FSM 실행용 BT 노드
```

### Behavior Tree 시스템

```
bt_node.py                 - BT 노드 베이스 클래스
bt_composite.py            - Selector, Sequence 등
bt_decorator.py            - Cooldown, AlwaysRunning 등
bt_leafs.py                - 조건/액션 리프 노드들
blackboard.py              - BT 데이터 저장소
```

### 기본 시스템

```
monster.py                 - Entity 베이스 클래스
```

---

## 게임 메커니즘

### 플레이어 메커니즘

#### Dodge (회피)
- **I-Frames**: 0.3초 무적
- **Cost**: 25 Stamina
- **Cooldown**: 0.8초
- 사용처: 위험한 공격 회피

#### Parry (패링)
- **Window**: 0.2초 타이밍
- **Cost**: 15 Stamina (저렴!)
- **Cooldown**: 1.5초
- **실패 시**: 1.5배 데미지 + 스턴
- 사용처: 예측 가능한 공격 대응

#### Attack (공격)
- **Damage**: 50
- **Cost**: 20 Stamina
- **Bonus**: 보스 취약 시 1.5배
- 사용처: Recovery 윈도우 공격

#### Stamina System
- Max: 100
- Regen: 20/sec (Idle 시에만!)
- 관리 필수: 모든 행동이 스태미나 소모

---

### 보스 공격 패턴

#### 1. Heavy Slam
- Telegraph: 1.2s (HIGH)
- Damage: 80
- Recovery: 2.0s (큰 오프닝!)

#### 2. Quick Swipe
- Telegraph: 0.4s (MEDIUM)
- Damage: 40
- Recovery: 1.2s

#### 3. Lethal Thrust
- Telegraph: 0.8s (LETHAL)
- Damage: 120
- **패링 불가!**
- Recovery: 1.8s

#### 4. 3-Hit Combo Chain
```
Hit 1 (30) → Gap (0.6s) → Hit 2 (35) → Gap (0.5s) → Hit 3 (50)
→ Big Recovery (2.5s)
```
- 갭 동안 미니 오프닝!

#### 5. Grab Attack
- Telegraph: 1.0s (LETHAL)
- Damage: 100
- **패링 불가!**
- Recovery: 2.5s

#### 6. AOE Explosion
- Telegraph: 1.5s (HIGH)
- Damage: 90
- Recovery: 3.0s (최대 오프닝!)

#### 7. Feint Attack
- Telegraph: 0.6s (MEDIUM)
- Gap: 0.3s (속임수!)
- Real Attack: 0.2s
- Damage: 60

---

### Phase 시스템

**Phase 1 (100-50% HP)** - 학습 단계
- 기본 공격들
- 명확한 텔레그래프
- 넉넉한 회복 시간

**Phase 2 (50-25% HP)** - 강화
- Speed: 1.2x
- 추가 패턴 (Grab, AOE)

**Phase 3 (25-0% HP)** - 광폭화
- Speed: 1.56x (누적)
- Damage: 1.5x
- 짧은 텔레그래프

---

## 디자인 패턴

- **Strategy Pattern**: Behavior Tree로 전략 선택
- **State Pattern**: FSM으로 상태 전환
- **Composite Pattern**: BT 노드 구조
- **Builder Pattern**: BT 구조 생성
- **Hybrid Architecture**: BT (전략) + FSM (실행)

---

## 클래스 계층 구조

```
Entity (기본)
├── HybridMonster (BT + FSM)
│   └── SoulslikeBoss (소울라이크 메커니즘)
└── Player (플레이어 컨트롤)
```

---

## 핵심 컨셉

### 1. Read & React
- 텔레그래프를 보고 대응 결정
- 위험도에 따라 회피/패링 선택

### 2. Risk vs Reward
- 패링: 높은 위험, 낮은 스태미나
- 회피: 낮은 위험, 높은 스태미나

### 3. Punish Windows
- 모든 보스 공격 후 오프닝
- 큰 공격 = 큰 오프닝

### 4. Stamina Management
- 회피 남발 = 스태미나 고갈 = 위험
- 균형이 핵심

---

## 시각화

### 4-Panel Display

1. **Arena (좌상)** - 메인 전투 화면
   - 플레이어/보스 위치
   - 텔레그래프 시각화 (색상)
   - 취약 상태 표시
   - **부드러운 카메라 추적** ⭐ NEW!

2. **Combat Status (우상)** - 상태 정보
   - HP, Stamina, Phase
   - 쿨다운 타이머
   - I-Frame 표시

3. **Action Timeline (좌하)** - 행동 히스토리
   - 보스 행동 타임라인
   - 플레이어 액션 타임라인

4. **Combat Stats (우하)** - 전투 통계
   - 성공한 회피/패링/공격 횟수
   - 받은 데미지

### 카메라 시스템 ⭐ NEW!

**Lerp 기반 부드러운 카메라 추적**:
- 플레이어와 보스의 중점을 자동으로 따라감
- 고정 뷰포트 대신 액션을 항상 화면 중앙에 배치
- 조정 가능한 smoothness (0.05-0.5)
  - **0.05-0.1**: 매우 부드러운 시네마틱 카메라
  - **0.15-0.2**: 균형잡힌 추적 (기본값: 0.15)
  - **0.3-0.5**: 빠르고 반응적인 카메라

```python
# 커스텀 카메라 설정
visualizer = SoulslikeVisualizer(boss, player, camera_smoothness=0.15)
```

자세한 내용은 [CAMERA_SYSTEM.md](CAMERA_SYSTEM.md) 참조

---

## 기술 스택

- **Language**: Python 3.x
- **Visualization**: Matplotlib
- **Math**: NumPy
- **Architecture**: OOP, Design Patterns

---

## 고급 밸런스 도구 ⭐ NEW!

### 가장 쉬운 방법: 올인원 메뉴 🎯

```bash
python balance_menu.py
```

메뉴에서 숫자만 선택하면 모든 기능 사용 가능!

### 빠른 밸런스 체크 (30초)

```bash
python quick_balance_check.py 5
# 결과:
# Cursed Knight... 58.2% [OK]
# Fire Dragon... 82.1% [TOO EASY] ← 문제 발견!
```

### 주요 도구들

#### 1. Interactive Web Dashboard
실시간 밸런스 분석 웹 대시보드

```bash
python interactive_dashboard.py
# 브라우저에서 http://127.0.0.1:8050 접속
```

**특징:**
- 승률 히트맵 (캐릭터 x 보스 매트릭스)
- 캐릭터 순위 차트
- 보스 난이도 분석
- 승률 분포 히스토그램
- 실시간 시뮬레이션 진행률

#### 2. Monte Carlo Balance Optimizer
자동 밸런스 최적화 도구 - 목표 승률 자동 달성

```bash
python balance_menu.py
# → 3번 (Optimize Single Boss)
```

**기능:**
- 목표 승률 60%에 맞는 스탯 자동 추천
- Random Search & Simulated Annealing 알고리즘
- 캐릭터별 승률 분석

#### 3. Batch Optimizer + Auto Apply
모든 보스 최적화 & CSV 자동 업데이트

```bash
python balance_menu.py
# → 4번 (Optimize All Bosses)
# → 5번 (Apply Recommendations)
```

**기능:**
- 5개 메인 보스 동시 최적화
- CSV 파일 자동 백업 & 업데이트
- 시각화 차트 자동 생성

### 실전 활용 예시

**점심시간에 빠르게 체크 (5분):**
```bash
python quick_balance_check.py 5
```

**문제 발견! 하나만 고치기 (10분):**
```bash
python balance_menu.py  # → 3번 선택
```

**전체 게임 밸런스 맞추기 (30분):**
```bash
python balance_menu.py  # → 4번 → 5번
```

### 문서

- **빠른 시작**: [실전_활용_가이드.md](실전_활용_가이드.md)
- **상세 매뉴얼**: [BALANCE_TOOLS_README.md](BALANCE_TOOLS_README.md)
- **데모**: `python demo_balance_tools.py`

### 필요 라이브러리

```bash
# 기본 도구
pip install matplotlib numpy pandas

# 웹 대시보드 (선택)
pip install dash plotly
```

---

## 확장 가능성

- 다양한 무기 타입
- 추가 보스 패턴
- 플레이어 스킬 트리
- 멀티플레이어 지원
- 강화학습 AI (reinforcement learning)
- 절차적 패턴 생성

---

## 라이선스

MIT License

---

## 작성자

게임 AI 프로그래밍 포트폴리오 프로젝트
