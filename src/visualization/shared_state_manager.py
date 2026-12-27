"""
Shared State Manager - Centralized calculation with result distribution
계산을 한 곳에서 하고 결과를 여러 곳에 공유하여 성능 향상
"""

import threading
import time
from collections import deque


class SharedStateManager:
    """
    중앙 집중식 상태 관리자
    - 게임 로직은 한 번만 실행
    - 결과를 여러 visualizer에 공유
    - Lock-free read를 통한 성능 최적화
    """

    def __init__(self):
        # Shared state (읽기 전용, lock 불필요)
        self.game_state = {
            'time': 0.0,
            'entities': {},
            'ai_states': {},
            'combat_events': deque(maxlen=100),
        }

        # Update control
        self._lock = threading.Lock()
        self._update_count = 0
        self._last_update_time = time.time()

        # Performance tracking
        self.fps_actual = 0.0
        self.update_times = deque(maxlen=30)

    def update_game_state(self, entities, ais, current_time, delta_time):
        """
        중앙에서 게임 상태 업데이트 (한 번만!)

        Args:
            entities: dict of entities {name: entity}
            ais: dict of AI controllers {name: ai}
            current_time: 현재 시간
            delta_time: 델타 타임
        """
        start = time.time()

        with self._lock:
            # Update time
            self.game_state['time'] = current_time

            # Update entities (shallow copy for thread safety)
            self.game_state['entities'] = {}
            for name, entity in entities.items():
                self.game_state['entities'][name] = {
                    'position': list(entity.position),
                    'health': entity.health,
                    'max_health': entity.max_health,
                    'stamina': getattr(entity, 'stamina', 0),
                    'max_stamina': getattr(entity, 'max_stamina', 100),
                    'state': entity.state.value if hasattr(entity, 'state') else 'Unknown',
                    'attacks_landed': getattr(entity, 'attacks_landed', 0),
                    'successful_dodges': getattr(entity, 'successful_dodges', 0),
                }

            # Update AI states (shallow copy)
            self.game_state['ai_states'] = {}
            for name, ai in ais.items():
                if ai:
                    self.game_state['ai_states'][name] = {
                        'decision_nodes': dict(ai.decision_nodes) if hasattr(ai, 'decision_nodes') else {},
                        'active_decision_path': list(ai.active_decision_path) if hasattr(ai, 'active_decision_path') else [],
                        'last_decision': ai.last_decision if hasattr(ai, 'last_decision') else None,
                        'decision_details': dict(ai.decision_details) if hasattr(ai, 'decision_details') else {},
                    }

            # Track update count
            self._update_count += 1

        # Performance tracking
        elapsed = time.time() - start
        self.update_times.append(elapsed)

        # Calculate FPS
        now = time.time()
        if now - self._last_update_time > 1.0:
            self.fps_actual = self._update_count / (now - self._last_update_time)
            self._update_count = 0
            self._last_update_time = now

    def get_entity_state(self, entity_name):
        """
        엔티티 상태 가져오기 (Lock-free read)

        Returns:
            dict: 엔티티 상태
        """
        return self.game_state['entities'].get(entity_name, {})

    def get_ai_state(self, ai_name):
        """
        AI 상태 가져오기 (Lock-free read)

        Returns:
            dict: AI 상태
        """
        return self.game_state['ai_states'].get(ai_name, {})

    def get_all_entities(self):
        """모든 엔티티 상태 가져오기"""
        return self.game_state['entities']

    def get_all_ai_states(self):
        """모든 AI 상태 가져오기"""
        return self.game_state['ai_states']

    def get_current_time(self):
        """현재 게임 시간 가져오기"""
        return self.game_state['time']

    def get_performance_stats(self):
        """성능 통계 가져오기"""
        avg_update_time = sum(self.update_times) / len(self.update_times) if self.update_times else 0
        return {
            'fps': self.fps_actual,
            'avg_update_time_ms': avg_update_time * 1000,
            'max_update_time_ms': max(self.update_times) * 1000 if self.update_times else 0,
        }


class OptimizedVisualizer:
    """
    최적화된 Visualizer 베이스 클래스
    SharedStateManager에서 상태를 읽어서 표시만 함
    """

    def __init__(self, state_manager):
        """
        Args:
            state_manager: SharedStateManager 인스턴스
        """
        self.state_manager = state_manager
        self.last_update_time = 0.0
        self.update_interval = 0.1  # 기본 10 FPS

    def should_update(self, current_time):
        """
        업데이트 필요한지 체크

        Args:
            current_time: 현재 시간

        Returns:
            bool: 업데이트 필요 여부
        """
        if current_time - self.last_update_time >= self.update_interval:
            self.last_update_time = current_time
            return True
        return False

    def get_entity(self, name):
        """엔티티 상태 가져오기"""
        return self.state_manager.get_entity_state(name)

    def get_ai(self, name):
        """AI 상태 가져오기"""
        return self.state_manager.get_ai_state(name)


class DummyAIProxy:
    """
    AI Proxy - AI visualizer에서 사용할 더미 객체
    실제 AI 대신 SharedStateManager에서 데이터를 가져옴
    """

    def __init__(self, state_manager, ai_name, fights_boss):
        """
        Args:
            state_manager: SharedStateManager
            ai_name: AI 이름
            fights_boss: True면 PlayerAI(보스전), False면 PvPAI
        """
        self.state_manager = state_manager
        self.ai_name = ai_name

        # AI visualizer가 필요로 하는 속성들
        self.decision_nodes = {}
        self.active_decision_path = []
        self.last_decision = None
        self.decision_details = {}

        # PlayerAI인지 PvPAI인지 구분용
        if fights_boss:
            self.boss = True  # PlayerAI 감지용
        else:
            self.opponent = True  # PvPAI 감지용

    def update_from_shared_state(self):
        """SharedStateManager에서 최신 상태 가져오기"""
        ai_state = self.state_manager.get_ai_state(self.ai_name)
        if ai_state:
            self.decision_nodes = ai_state.get('decision_nodes', {})
            self.active_decision_path = ai_state.get('active_decision_path', [])
            self.last_decision = ai_state.get('last_decision')
            self.decision_details = ai_state.get('decision_details', {})


def create_shared_visualization_system(entities, ais):
    """
    공유 시각화 시스템 생성

    Args:
        entities: dict {name: entity}
        ais: dict {name: ai_controller}

    Returns:
        tuple: (state_manager, ai_proxies)
    """
    # 중앙 상태 관리자 생성
    state_manager = SharedStateManager()

    # AI Proxy 생성 (visualizer용)
    ai_proxies = {}
    for name, ai in ais.items():
        ai_proxies[name] = DummyAIProxy(state_manager, name, fights_boss=hasattr(ai, 'boss'))

    return state_manager, ai_proxies
