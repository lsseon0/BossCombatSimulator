"""
Balance Menu - All-in-one interface for balance tools
Simple menu-driven interface for all balance operations
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

import os
import sys


def clear_screen():
    """Clear console screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """Print menu header"""
    print("\n" + "=" * 80)
    print(" " * 25 + "BALANCE TOOL SUITE")
    print("=" * 80)


def main_menu():
    """Main menu"""
    while True:
        clear_screen()
        print_header()
        print()
        print("Select a tool:")
        print()
        print("  QUICK TOOLS (Fast)")
        print("  1. Quick Balance Check       - Fast sanity check (30 sec)")
        print("  2. Interactive Dashboard     - Web-based visualization")
        print()
        print("  OPTIMIZATION TOOLS (Slow)")
        print("  3. Optimize Single Boss      - Find optimal stats for one boss (2-5 min)")
        print("  4. Optimize All Bosses       - Batch optimization (10-30 min)")
        print()
        print("  APPLY CHANGES")
        print("  5. Apply Recommendations     - Update CSV files")
        print("  6. Dry Run Recommendations   - Preview changes without applying")
        print()
        print("  PVP BALANCE")
        print("  9. PvP Balance Analysis      - Character vs Character analysis")
        print("  A. PvP Balance Tuning        - Get recommendations for PvP balance")
        print()
        print("  OTHER")
        print("  7. Demo & Tutorial           - Interactive demo")
        print("  8. Full Balance Analysis     - Detailed text report (PvE)")
        print()
        print("  0. Exit")
        print()

        choice = input("Enter choice (0-9, A): ").strip().upper()

        if choice == "0":
            print("\nGoodbye!")
            break

        elif choice == "1":
            quick_balance_check()

        elif choice == "2":
            launch_dashboard()

        elif choice == "3":
            optimize_single_boss()

        elif choice == "4":
            optimize_all_bosses()

        elif choice == "5":
            apply_recommendations(dry_run=False)

        elif choice == "6":
            apply_recommendations(dry_run=True)

        elif choice == "7":
            run_demo()

        elif choice == "8":
            full_analysis()

        elif choice == "9":
            pvp_analysis()

        elif choice == "A":
            pvp_tuning()

        else:
            print("\nInvalid choice")
            input("\nPress Enter to continue...")


def quick_balance_check():
    """Run quick balance check"""
    clear_screen()
    print_header()
    print("\nQUICK BALANCE CHECK")
    print("-" * 80)
    print()

    num_battles = input("Battles per matchup (default: 5, recommended: 5-10): ").strip()
    num_battles = int(num_battles) if num_battles else 5

    print("\nRunning quick check...")
    print()

    from quick_balance_check import quick_check
    quick_check(num_battles=num_battles)

    input("\nPress Enter to continue...")


def launch_dashboard():
    """Launch interactive dashboard"""
    clear_screen()
    print_header()
    print("\nINTERACTIVE DASHBOARD")
    print("-" * 80)
    print()
    print("This will launch a web server at http://127.0.0.1:8050")
    print()
    print("Requirements:")
    print("  pip install dash plotly pandas numpy")
    print()
    print("Press Ctrl+C to stop the server when done")
    print()

    response = input("Launch? (y/n): ").strip().lower()
    if response != 'y':
        return

    try:
        from interactive_dashboard import BalanceDashboard
        dashboard = BalanceDashboard()
        dashboard.run(debug=False)
    except ImportError:
        print("\nError: Missing required libraries")
        print("Please run: pip install dash plotly pandas numpy")
        input("\nPress Enter to continue...")
    except KeyboardInterrupt:
        print("\n\nDashboard stopped")
        input("\nPress Enter to continue...")


def optimize_single_boss():
    """Optimize a single boss"""
    clear_screen()
    print_header()
    print("\nOPTIMIZE SINGLE BOSS")
    print("-" * 80)
    print()

    from src.data.stat_loader import get_stat_db
    stat_db = get_stat_db()

    # Show available bosses
    bosses = ['cursed_knight', 'fire_dragon', 'ice_titan', 'shadow_demon', 'ancient_golem']
    print("Available bosses:")
    for i, boss_id in enumerate(bosses, 1):
        boss = stat_db.get_monster(boss_id)
        print(f"  {i}. {boss.monster_name if boss else boss_id}")
    print()

    choice = input("Select boss (1-5): ").strip()
    try:
        boss_idx = int(choice) - 1
        if boss_idx < 0 or boss_idx >= len(bosses):
            raise ValueError()
        boss_id = bosses[boss_idx]
    except:
        print("Invalid choice")
        input("\nPress Enter to continue...")
        return

    print()
    print("Optimization settings:")
    print("  Fast:     10 iterations, 10 battles each (~1 min)")
    print("  Normal:   30 iterations, 15 battles each (~3 min)")
    print("  Thorough: 50 iterations, 20 battles each (~5 min)")
    print()

    setting = input("Select setting (fast/normal/thorough, default: normal): ").strip().lower()

    if setting == "fast":
        num_iter, num_battles = 10, 10
    elif setting == "thorough":
        num_iter, num_battles = 50, 20
    else:
        num_iter, num_battles = 30, 15

    print()
    print("Algorithm:")
    print("  1. Random Search (faster, good enough)")
    print("  2. Simulated Annealing (slower, more accurate)")
    print()

    algo = input("Select algorithm (1/2, default: 1): ").strip()
    use_annealing = (algo == "2")

    print()
    print(f"Optimizing {boss_id} with {num_iter} iterations...")
    print()

    from monte_carlo_balancer import MonteCarloBalancer

    balancer = MonteCarloBalancer(target_win_rate=0.60, verbose=True)
    base_stats = stat_db.get_monster(boss_id)

    if use_annealing:
        best, all_results = balancer.simulated_annealing(
            monster_id=boss_id,
            num_iterations=num_iter,
            num_battles_per_matchup=num_battles
        )
    else:
        best, all_results = balancer.random_search(
            monster_id=boss_id,
            num_iterations=num_iter,
            num_battles_per_matchup=num_battles
        )

    balancer.print_result(best, base_stats)

    # Save
    filename = f"optimization_{boss_id}.csv"
    balancer.save_results_to_csv(all_results, filename)

    input("\nPress Enter to continue...")


def optimize_all_bosses():
    """Batch optimize all bosses"""
    clear_screen()
    print_header()
    print("\nOPTIMIZE ALL BOSSES")
    print("-" * 80)
    print()

    print("This will optimize all 5 main bosses to achieve 60% win rate")
    print()
    print("Optimization settings:")
    print("  Quick:    10 iterations, 8 battles each  (~5 min total)")
    print("  Normal:   30 iterations, 15 battles each (~15 min total)")
    print("  Thorough: 50 iterations, 20 battles each (~25 min total)")
    print()

    setting = input("Select setting (quick/normal/thorough, default: normal): ").strip().lower()

    if setting == "quick":
        num_iter, num_battles = 10, 8
    elif setting == "thorough":
        num_iter, num_battles = 50, 20
    else:
        num_iter, num_battles = 30, 15

    print()
    print(f"Starting batch optimization ({num_iter} iterations per boss)...")
    print()

    from batch_optimizer import BatchOptimizer

    optimizer = BatchOptimizer(target_win_rate=0.60, verbose=True)

    results = optimizer.optimize_all_bosses(
        method="random",
        num_iterations=num_iter,
        num_battles_per_matchup=num_battles
    )

    optimizer.print_optimization_summary(results)
    optimizer.export_recommendations_to_csv(results)

    print()
    viz = input("Generate visualization chart? (y/n): ").strip().lower()
    if viz == 'y':
        optimizer.visualize_results(results, save_path="logs/batch_optimization.png")

    input("\nPress Enter to continue...")


def apply_recommendations(dry_run=False):
    """Apply recommendations to CSV"""
    clear_screen()
    print_header()

    if dry_run:
        print("\nDRY RUN RECOMMENDATIONS (Preview Only)")
    else:
        print("\nAPPLY RECOMMENDATIONS")

    print("-" * 80)
    print()

    rec_file = "logs/balance_recommendations.csv"

    if not os.path.exists(rec_file):
        print(f"Error: No recommendations file found at {rec_file}")
        print()
        print("Run 'Optimize All Bosses' first to generate recommendations")
        input("\nPress Enter to continue...")
        return

    print(f"Found recommendations: {rec_file}")
    print()

    if not dry_run:
        print("WARNING: This will modify data/monster_stats.csv")
        print("(A backup will be created automatically)")
        print()
        confirm = input("Continue? (yes/no): ").strip().lower()
        if confirm != 'yes':
            print("Cancelled")
            input("\nPress Enter to continue...")
            return

    from apply_balance_recommendations import apply_from_batch_optimizer

    apply_from_batch_optimizer(dry_run=dry_run)

    input("\nPress Enter to continue...")


def run_demo():
    """Run demo"""
    clear_screen()
    print_header()
    print("\nDEMO & TUTORIAL")
    print("-" * 80)
    print()

    from demo_balance_tools import main as demo_main
    demo_main()


def full_analysis():
    """Run full balance analysis"""
    clear_screen()
    print_header()
    print("\nFULL BALANCE ANALYSIS (PvE)")
    print("-" * 80)
    print()

    num_battles = input("Battles per matchup (default: 15, recommended: 15-30): ").strip()
    num_battles = int(num_battles) if num_battles else 15

    print()
    print("Running full analysis...")
    print()

    from analyze_balance import analyze_all_matchups, print_balance_report

    results = analyze_all_matchups(num_battles_per_setup=num_battles)
    print_balance_report(results)

    input("\nPress Enter to continue...")


def pvp_analysis():
    """Run PvP balance analysis"""
    clear_screen()
    print_header()
    print("\nPVP BALANCE ANALYSIS")
    print("-" * 80)
    print()

    print("Analyze character vs character balance")
    print()
    print("Analysis settings:")
    print("  Quick:    10 battles per matchup (~2 min)")
    print("  Normal:   20 battles per matchup (~5 min)")
    print("  Thorough: 30 battles per matchup (~10 min)")
    print()

    setting = input("Select setting (quick/normal/thorough, default: normal): ").strip().lower()

    if setting == "quick":
        num_battles = 10
    elif setting == "thorough":
        num_battles = 30
    else:
        num_battles = 20

    print()
    print("Character selection:")
    print("  1. All characters (full analysis)")
    print("  2. Top tier only (Hunter, Warrior, Knight, Rogue, Tank)")
    print()

    char_choice = input("Select option (1/2, default: 1): ").strip()

    if char_choice == "2":
        characters = ["default_hunter", "aggressive_warrior", "defensive_knight",
                     "nimble_rogue", "tank"]
    else:
        characters = None  # All characters

    print()
    print("Running PvP analysis...")
    print()

    from src.combat.pvp_simulator import PvPBalanceAnalyzer

    analyzer = PvPBalanceAnalyzer(verbose=True)
    matchup_stats = analyzer.analyze_all_matchups(
        num_battles_per_matchup=num_battles,
        ai_skill=0.85,
        characters=characters
    )

    analyzer.print_balance_report(matchup_stats)

    input("\nPress Enter to continue...")


def pvp_tuning():
    """Run PvP balance tuning with recommendations"""
    clear_screen()
    print_header()
    print("\nPVP BALANCE TUNING")
    print("-" * 80)
    print()

    print("Analyze PvP balance and get stat adjustment recommendations")
    print()
    print("Analysis settings:")
    print("  Quick:    10 battles per matchup (~2 min)")
    print("  Normal:   20 battles per matchup (~5 min)")
    print("  Thorough: 30 battles per matchup (~10 min)")
    print()

    setting = input("Select setting (quick/normal/thorough, default: normal): ").strip().lower()

    if setting == "quick":
        num_battles = 10
    elif setting == "thorough":
        num_battles = 30
    else:
        num_battles = 20

    print()
    print("Running PvP balance analysis with recommendations...")
    print()

    from pvp_balancer import PvPBalancer

    balancer = PvPBalancer(verbose=True)

    # Run analysis
    balance_data = balancer.analyze_balance(num_battles=num_battles, ai_skill=0.85)

    # Print report
    balancer.print_balance_report(balance_data)

    # Generate and print recommendations
    recommendations = balancer.generate_recommendations(balance_data)
    balancer.print_recommendations(recommendations)

    # Option to save recommendations
    if recommendations:
        print()
        save = input("Save recommendations to file? (y/n): ").strip().lower()
        if save == 'y':
            import json
            import os

            os.makedirs("logs", exist_ok=True)
            filename = "logs/pvp_balance_recommendations.json"

            with open(filename, 'w') as f:
                json.dump({
                    'recommendations': recommendations,
                    'analysis': balance_data['analysis'],
                    'num_battles': num_battles
                }, f, indent=2)

            print(f"\nRecommendations saved to: {filename}")

    input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\nExiting...")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
