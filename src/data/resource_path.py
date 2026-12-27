"""
Resource Path Helper for PyInstaller
PyInstaller로 패키징된 exe에서도 data 폴더를 찾을 수 있도록 경로를 제공합니다.
"""

import sys
import os


def get_resource_path(relative_path):
    """
    Get absolute path to resource - works for dev and for PyInstaller

    PyInstaller로 패키징하면 임시 폴더 _MEIPASS에 파일들이 압축 해제됩니다.
    이 함수는 개발 환경과 패키징 환경 모두에서 올바른 경로를 반환합니다.

    Args:
        relative_path: 상대 경로 (예: 'data/character_stats.csv')

    Returns:
        절대 경로
    """
    try:
        # PyInstaller가 생성한 임시 폴더 경로
        base_path = sys._MEIPASS
    except AttributeError:
        # 일반 파이썬 환경 - 스크립트가 있는 디렉토리 사용
        # Project root (…/src/data/resource_path.py -> …), independent of the current directory
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    return os.path.join(base_path, relative_path)


def get_data_dir():
    """
    Get path to data directory

    Returns:
        data 폴더의 절대 경로
    """
    return get_resource_path("data")


if __name__ == "__main__":
    # Test
    print("=" * 70)
    print("Resource Path Helper Test")
    print("=" * 70)
    print(f"\nBase path: {sys._MEIPASS if hasattr(sys, '_MEIPASS') else os.path.abspath('.')}")
    print(f"Data dir: {get_data_dir()}")
    print(f"Character stats: {get_resource_path('data/character_stats.csv')}")
    print(f"Items: {get_resource_path('data/items.csv')}")
    print("\nExists check:")
    print(f"  data/ exists: {os.path.exists(get_data_dir())}")
    print(f"  character_stats.csv exists: {os.path.exists(get_resource_path('data/character_stats.csv'))}")
