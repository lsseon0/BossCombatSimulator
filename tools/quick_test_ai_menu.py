"""
Quick visual test - just check if imports work
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

print("Testing AI Visualization Integration...")
print("=" * 60)

try:
    print("\n[1/5] Importing main menu...")
    import main_menu
    print("  [OK] main_menu imported")

    print("\n[2/5] Importing enhanced PvP visualizer...")
    from src.visualization.pvp_visualizer_with_ai import EnhancedPvPVisualizer
    print("  [OK] EnhancedPvPVisualizer imported")

    print("\n[3/5] Importing enhanced boss visualizer...")
    from src.visualization.boss_visualizer_with_ai import EnhancedBossVisualizer
    print("  [OK] EnhancedBossVisualizer imported")

    print("\n[4/5] Importing AI decision visualizer...")
    from src.utils.ai_decision_visualizer import AIDecisionVisualizer, BehaviorTreeVisualizer
    print("  [OK] AIDecisionVisualizer imported")
    print("  [OK] BehaviorTreeVisualizer imported")

    print("\n[5/5] Checking dependencies...")
    import networkx as nx
    print("  [OK] networkx available")
    import matplotlib.pyplot as plt
    print("  [OK] matplotlib available")

    print("\n" + "=" * 60)
    print("[SUCCESS] ALL IMPORTS SUCCESSFUL!")
    print("=" * 60)
    print("\nYou can now run:")
    print("  python main_menu.py")
    print("\nThen select:")
    print("  - Mode 1 (PvE) or Mode 3 (PvP)")
    print("  - When asked 'Show AI Decision Tree?', type 'y'")
    print("\nYou will see AI decision nodes in real-time!")
    print("=" * 60)

except Exception as e:
    print(f"\n[ERROR] {e}")
    import traceback
    traceback.print_exc()
    print("\nTroubleshooting:")
    print("  1. Run: pip install networkx")
    print("  2. Check all files are present")
    print("  3. Try restarting Python")
