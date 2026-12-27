"""
Demo script for new balance tools
Quick showcase of all new features
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

import sys
from monte_carlo_balancer import MonteCarloBalancer
from batch_optimizer import BatchOptimizer


def demo_monte_carlo():
    """Demonstrate Monte Carlo optimization on a single boss"""
    print("\n" + "=" * 80)
    print("DEMO 1: MONTE CARLO OPTIMIZATION (Single Boss)")
    print("=" * 80)
    print()
    print("This will optimize 'Cursed Knight' to achieve 60% win rate")
    print("Using QUICK settings for demo (takes ~1-2 minutes)")
    print()

    choice = input("Continue? (y/n, default: y): ").strip().lower()
    if choice == 'n':
        return

    # Create balancer
    balancer = MonteCarloBalancer(target_win_rate=0.60, verbose=True)

    # Get base stats
    base_stats = balancer.stat_db.get_monster("cursed_knight")

    # Run optimization (quick settings)
    print("\nRunning Random Search optimization...")
    best_result, all_results = balancer.random_search(
        monster_id="cursed_knight",
        num_iterations=15,  # Quick demo
        num_battles_per_matchup=10,  # Quick demo
        ai_skill=0.85
    )

    # Print results
    balancer.print_result(best_result, base_stats)

    # Save results
    balancer.save_results_to_csv(all_results, "demo_monte_carlo.csv")

    print("\nDEMO COMPLETE!")
    print(f"\nAchieved win rate: {best_result.avg_win_rate:.1f}%")
    print(f"Target win rate: 60.0%")
    print(f"Difference: {abs(best_result.avg_win_rate - 60):.1f}%")
    print("\nFor better results in production:")
    print("  - Increase num_iterations to 50-100")
    print("  - Increase num_battles_per_matchup to 20-30")
    print("  - Use simulated_annealing() instead of random_search()")


def demo_batch_optimization():
    """Demonstrate batch optimization of all bosses"""
    print("\n" + "=" * 80)
    print("DEMO 2: BATCH OPTIMIZATION (All Bosses)")
    print("=" * 80)
    print()
    print("This will optimize ALL 5 main bosses to achieve 60% win rate")
    print("Using QUICK settings for demo (takes ~5-10 minutes)")
    print()

    choice = input("Continue? (y/n, default: n): ").strip().lower()
    if choice != 'y':
        print("Skipped (this takes longer)")
        return

    # Create optimizer
    optimizer = BatchOptimizer(target_win_rate=0.60, verbose=True)

    # Run batch optimization (quick settings)
    results = optimizer.optimize_all_bosses(
        method="random",
        num_iterations=10,  # Very quick demo
        num_battles_per_matchup=8,  # Very quick demo
        ai_skill=0.85
    )

    # Print summary
    optimizer.print_optimization_summary(results)

    # Export to CSV
    optimizer.export_recommendations_to_csv(results, "demo_batch_recommendations.csv")

    # Create visualization
    print("\nGenerating visualization...")
    optimizer.visualize_results(results, save_path="logs/demo_batch_optimization.png")

    print("\nDEMO COMPLETE!")
    print("\nFiles created:")
    print("  - logs/demo_batch_recommendations.csv")
    print("  - logs/demo_batch_optimization.png")
    print("\nFor production use:")
    print("  - Increase num_iterations to 50-100")
    print("  - Increase num_battles_per_matchup to 20-30")
    print("  - Use method='annealing' for better results")


def demo_dashboard_info():
    """Show info about interactive dashboard"""
    print("\n" + "=" * 80)
    print("DEMO 3: INTERACTIVE WEB DASHBOARD")
    print("=" * 80)
    print()
    print("The interactive dashboard provides:")
    print("  - Real-time win rate heatmap")
    print("  - Character rankings")
    print("  - Boss difficulty analysis")
    print("  - Win rate distribution")
    print("  - Detailed statistics table")
    print()
    print("To launch the dashboard, run:")
    print("  python interactive_dashboard.py")
    print()
    print("Then open your browser to: http://127.0.0.1:8050")
    print()
    print("Requirements:")
    print("  pip install dash plotly pandas numpy")
    print()

    choice = input("Launch dashboard now? (y/n, default: n): ").strip().lower()
    if choice == 'y':
        print("\nLaunching dashboard...")
        print("Press Ctrl+C to stop the server")
        print()
        try:
            from interactive_dashboard import BalanceDashboard
            dashboard = BalanceDashboard()
            dashboard.run(debug=False)
        except ImportError:
            print("\nError: Missing required libraries")
            print("Please run: pip install dash plotly pandas numpy")
        except KeyboardInterrupt:
            print("\n\nDashboard stopped")


def show_comparison_table():
    """Show comparison of different tools"""
    print("\n" + "=" * 80)
    print("TOOL COMPARISON")
    print("=" * 80)
    print()
    print(f"{'Tool':<30} {'Best For':<40} {'Speed':<15}")
    print("-" * 80)
    print(f"{'Interactive Dashboard':<30} {'Quick analysis & visualization':<40} {'Real-time':<15}")
    print(f"{'Monte Carlo (Random)':<30} {'Single boss optimization (fast)':<40} {'1-2 min/boss':<15}")
    print(f"{'Monte Carlo (Annealing)':<30} {'Single boss optimization (accurate)':<40} {'3-5 min/boss':<15}")
    print(f"{'Batch Optimizer':<30} {'Optimize all bosses at once':<40} {'10-30 min total':<15}")
    print("=" * 80)


def main():
    """Main demo menu"""
    print("\n")
    print("=" * 80)
    print(" " * 20 + "BALANCE TOOLS DEMO")
    print("=" * 80)
    print()
    print("This demo showcases the new balance optimization tools:")
    print()
    print("1. Monte Carlo Optimization - Find optimal stats for a single boss")
    print("2. Batch Optimization - Optimize all bosses at once")
    print("3. Interactive Dashboard - Web-based visualization tool")
    print("4. Show Tool Comparison")
    print("5. Run All Demos (1+2+3)")
    print("6. Exit")
    print()

    while True:
        choice = input("Select option (1-6, default: 4): ").strip()

        if not choice:
            choice = "4"

        if choice == "1":
            demo_monte_carlo()
        elif choice == "2":
            demo_batch_optimization()
        elif choice == "3":
            demo_dashboard_info()
        elif choice == "4":
            show_comparison_table()
        elif choice == "5":
            show_comparison_table()
            demo_dashboard_info()
            demo_monte_carlo()
            demo_batch_optimization()
        elif choice == "6":
            print("\nExiting demo. Thank you!")
            break
        else:
            print("Invalid choice. Please select 1-6")
            continue

        print("\n" + "-" * 80)
        cont = input("\nReturn to menu? (y/n, default: y): ").strip().lower()
        if cont == 'n':
            print("\nExiting demo. Thank you!")
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted. Goodbye!")
    except Exception as e:
        print(f"\n\nError occurred: {e}")
        import traceback
        traceback.print_exc()
