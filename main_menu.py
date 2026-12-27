"""
Main Menu - Choose between Visualization Mode and Simulation Mode
"""

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from src.data.stat_factory import create_player, create_boss, list_available_characters, list_available_monsters
from src.visualization.soulslike_visualizer import SoulslikeVisualizer
from src.visualization.pvp_visualizer import SimplePvPVisualizer
from src.visualization.pvp_visualizer_with_ai import EnhancedPvPVisualizer
from src.visualization.boss_visualizer_with_ai import EnhancedBossVisualizer
from src.visualization.ai_window_visualizer import SeparateAIWindow, DualAIWindow
from src.visualization.shared_state_manager import create_shared_visualization_system
from src.ai.player_ai import PlayerAI
from src.ai.pvp_ai import create_pvp_ai
from src.combat.pvp_simulator import PvPSimulator
from src.visualization.pvp_visualizer_stats import PvPStatsVisualizer
from src.combat.combat_simulator import CombatSimulator
from src.visualization.combat_visualizer import CombatVisualizer
from src.data.equipment_loader import get_equipment_db


def get_input_choice(prompt: str, num_options: int, default: int = 1) -> int:
    """
    Generic input handler with validation

    Args:
        prompt: Prompt text to display
        num_options: Number of valid options
        default: Default choice (1-indexed)

    Returns:
        Selected index (0-indexed)
    """
    choice = input(prompt).strip()
    try:
        idx = int(choice) - 1 if choice else default - 1
        return max(0, min(idx, num_options - 1))
    except ValueError:
        return default - 1


def select_weapon_for_class(class_type: str):
    """
    Show weapon selection menu for a specific class

    Args:
        class_type: The class type (e.g., "Hunter", "Warrior")

    Returns:
        weapon_id: The selected weapon ID
    """
    eq_db = get_equipment_db()
    weapons = eq_db.get_weapons_for_class(class_type)

    if not weapons:
        print(f"Warning: No weapons found for class {class_type}")
        return None

    print(f"\n" + "=" * 80)
    print(f"SELECT YOUR WEAPON ({class_type})")
    print("=" * 80)

    for i, weapon in enumerate(weapons, 1):
        print(f"{i}. {weapon.item_name}")
        print(f"   ATK+{weapon.attack_bonus:.0f} | Speed×{weapon.attack_speed_mult} | Stamina×{weapon.stamina_cost_mult}")
        print(f"   Special: {weapon.special_effect}")
        print(f"   {weapon.description}")
        print()

    idx = get_input_choice(f"Enter choice (1-{len(weapons)}, default 1): ", len(weapons))
    selected_weapon = weapons[idx]
    print(f"  -> Selected: {selected_weapon.item_name}")
    return selected_weapon.item_id


def select_armor_group(class_type: str):
    """
    Show armor group selection menu for a class

    Args:
        class_type: The class type

    Returns:
        group_id: The selected armor group ID
    """
    eq_db = get_equipment_db()

    print(f"\n" + "=" * 80)
    print(f"SELECT YOUR ARMOR SET ({class_type})")
    print("=" * 80)

    # Get available armor groups for this class
    groups = eq_db.get_armor_groups_for_class(class_type)

    if not groups:
        print(f"Warning: No armor groups found for {class_type}")
        return None

    # Group by type
    heavy_groups = [g for g in groups if g.armor_type == "Heavy"]
    medium_groups = [g for g in groups if g.armor_type == "Medium"]
    light_groups = [g for g in groups if g.armor_type == "Light"]

    all_groups = []
    idx = 1

    if heavy_groups:
        print("\n[HEAVY ARMOR]")
        for group in heavy_groups:
            all_groups.append(group)
            pieces = eq_db.get_armor_pieces_for_group(group.group_id)
            total_def = sum(p.defense_bonus for p in pieces)
            print(f"{idx}. {group.group_name} (DEF: {total_def:.0f})")
            print(f"   2-Set: {group.set_bonus_2}")
            print(f"   4-Set: {group.set_bonus_4}")
            print(f"   Full: {group.set_bonus_5}")
            print()
            idx += 1

    if medium_groups:
        print("\n[MEDIUM ARMOR]")
        for group in medium_groups:
            all_groups.append(group)
            pieces = eq_db.get_armor_pieces_for_group(group.group_id)
            total_def = sum(p.defense_bonus for p in pieces)
            print(f"{idx}. {group.group_name} (DEF: {total_def:.0f})")
            print(f"   2-Set: {group.set_bonus_2}")
            print(f"   4-Set: {group.set_bonus_4}")
            print(f"   Full: {group.set_bonus_5}")
            print()
            idx += 1

    if light_groups:
        print("\n[LIGHT ARMOR]")
        for group in light_groups:
            all_groups.append(group)
            pieces = eq_db.get_armor_pieces_for_group(group.group_id)
            total_def = sum(p.defense_bonus for p in pieces)
            print(f"{idx}. {group.group_name} (DEF: {total_def:.0f})")
            print(f"   2-Set: {group.set_bonus_2}")
            print(f"   4-Set: {group.set_bonus_4}")
            print(f"   Full: {group.set_bonus_5}")
            print()
            idx += 1

    idx = get_input_choice(f"Enter choice (1-{len(all_groups)}, default 1): ", len(all_groups))
    selected_group = all_groups[idx]
    print(f"  -> Selected: {selected_group.group_name}")
    return selected_group.group_id


CHARACTER_OPTIONS = [
    ("default_hunter", "Hunter", "Balanced - HP: 300, Attack: 50, Defense: 30"),
    ("aggressive_warrior", "Warrior", "Aggressive - HP: 250, Attack: 65, Defense: 20 [Fire Affinity]"),
    ("defensive_knight", "Knight", "Tank - HP: 400, Attack: 40, Defense: 80"),
    ("nimble_rogue", "Rogue", "Agile - HP: 200, Attack: 45, Defense: 15 [Dark Affinity]"),
    ("heavy_berserker", "Berserker", "Damage - HP: 280, Attack: 80, Defense: 25 [Fire Focus]"),
    ("tank", "Tank", "Defensive - HP: 500, Attack: 35, Defense: 100"),
    ("glass_cannon", "Glass Cannon", "High Risk - HP: 180, Attack: 90, Defense: 10"),
    ("speedster", "Speedster", "Fast - HP: 220, Attack: 42, Defense: 18 [Lightning Affinity]")
]

BOSS_OPTIONS = [
    ("tutorial_dummy", "Tutorial Boss (Easy) - HP: 600, Attack: 40"),
    ("cursed_knight", "Cursed Knight (Normal) - HP: 1200, Attack: 50"),
    ("fire_dragon", "Fire Dragon (Hard) - HP: 1500, Attack: 60 [Fire]"),
    ("shadow_demon", "Shadow Demon (Fast) - HP: 1000, Attack: 70 [Dark]"),
    ("ice_titan", "Ice Titan (Tank) - HP: 1800, Attack: 55 [Ice]")
]

AI_SKILL_OPTIONS = [
    (0.60, "Beginner (60% dodge chance)"),
    (0.75, "Normal (75% dodge chance)"),
    (0.85, "Skilled (85% dodge chance)"),
    (0.95, "Expert (95% dodge chance)")
]


def select_character():
    """Select character with class"""
    print("SELECT YOUR CHARACTER")
    print("=" * 80)
    for i, (_, class_name, desc) in enumerate(CHARACTER_OPTIONS, 1):
        print(f"{i}. {class_name} ({desc})")
    print()

    idx = get_input_choice("Enter choice (1-8, default 1): ", len(CHARACTER_OPTIONS))
    character_id, class_name, _ = CHARACTER_OPTIONS[idx]
    return character_id, class_name


def select_boss():
    """Select boss opponent"""
    print("\n" + "=" * 80)
    print("SELECT YOUR OPPONENT")
    print("=" * 80)
    for i, (_, desc) in enumerate(BOSS_OPTIONS, 1):
        print(f"{i}. {desc}")
    print()

    idx = get_input_choice("Enter choice (1-5, default 2): ", len(BOSS_OPTIONS), default=2)
    return BOSS_OPTIONS[idx][0]


def select_ai_skill():
    """Select AI skill level"""
    print("\n" + "=" * 80)
    print("SELECT AI SKILL LEVEL")
    print("=" * 80)
    for i, (_, desc) in enumerate(AI_SKILL_OPTIONS, 1):
        print(f"{i}. {desc}")
    print()

    idx = get_input_choice("Enter choice (1-4, default 3): ", len(AI_SKILL_OPTIONS), default=3)
    return AI_SKILL_OPTIONS[idx][0]


def run_visualization_mode():
    """Run visual combat mode (single battle with animation)"""
    print("\n" + "=" * 80)
    print("VISUALIZATION MODE - Real-time Combat")
    print("=" * 80)
    print()

    # Character selection
    character_id, class_name = select_character()

    # Weapon selection
    weapon_id = select_weapon_for_class(class_name)

    # Armor selection
    armor_group_id = select_armor_group(class_name)

    # Boss selection
    monster_id = select_boss()

    # AI Skill
    ai_skill = select_ai_skill()

    # AI Visualization option
    print("\n" + "=" * 80)
    print("AI VISUALIZATION")
    print("=" * 80)
    show_ai = input("Show AI Decision Tree? (y/n, default: y): ").strip().lower()
    use_ai_viz = show_ai != 'n'

    print("\n" + "=" * 80)
    print("STARTING COMBAT...")
    print("=" * 80)
    print()

    # Create entities with equipment
    player = create_player((0, -100), character_id, weapon_id, armor_group_id)
    boss = create_boss((0, 150), monster_id)
    boss.set_target(player)

    # Create AI
    player_ai = PlayerAI(player, boss, dodge_chance=ai_skill)

    # Create visualizer - always use standard (combat only)
    visualizer = SoulslikeVisualizer(boss, player, world_size=(600, 600))

    # Create shared state system for AI visualization
    state_manager = None
    ai_proxies = None
    ai_window = None

    if use_ai_viz:
        # Create shared state manager and proxies
        entities = {'player': player, 'boss': boss}
        ais = {'player': player_ai}
        state_manager, ai_proxies = create_shared_visualization_system(entities, ais)

        # Create separate AI window with proxy
        boss_bt_root = boss.behavior_tree if hasattr(boss, 'behavior_tree') else None
        ai_window = SeparateAIWindow(
            player_ai=ai_proxies['player'],
            boss_bt=boss_bt_root,
            player_name=class_name,
            boss_name=monster_id.replace('_', ' ').title(),
            update_interval=200  # 5 FPS for AI (slower = faster performance)
        )
        ai_window.start()
        print("\n[AI Window] Separate AI visualization window opened!")
        print("  - Update rate: 5 FPS (optimized for performance)")
        print("  - Larger nodes for better readability")
        print("  - Centralized calculation for better performance")

    # Animation
    delta_time = 0.1
    max_time = 120
    time_elapsed = [0.0]
    animation_running = [True]

    def update_frame(frame_num):
        if not animation_running[0]:
            return []

        time_elapsed[0] += delta_time

        # Update all
        player_ai.update(delta_time, time_elapsed[0])
        player.update(delta_time)

        if boss.health > 0:
            boss.update(delta_time)

        # Update shared state manager (centralized calculation, done once)
        if state_manager:
            entities = {'player': player, 'boss': boss}
            ais = {'player': player_ai}
            state_manager.update_game_state(entities, ais, time_elapsed[0], delta_time)
            # Update AI proxies from shared state
            ai_proxies['player'].update_from_shared_state()

        visualizer.update(time_elapsed[0])

        # Check end
        if boss.health <= 0 or player.health <= 0 or time_elapsed[0] >= max_time:
            animation_running[0] = False
            print("\n" + "=" * 80)
            if boss.health <= 0:
                print("[VICTORY!]")
            elif player.health <= 0:
                print("[DEFEAT]")
            else:
                print("[TIME'S UP]")
            print(f"\nFinal:")
            print(f"  Boss: {boss.health:.0f}/{boss.max_health:.0f}")
            print(f"  Player: {player.health:.0f}/{player.max_health:.0f}")
            print(f"  {player.get_combat_stats()}")
            print("=" * 80)

            # Close AI window if exists
            if ai_window:
                ai_window.close()

        return []

    # Create animation - keep reference to prevent garbage collection
    animation = FuncAnimation(
        visualizer.fig,
        update_frame,
        interval=int(delta_time * 1000),
        blit=False,
        repeat=False,
        cache_frame_data=False
    )

    # Show the visualization (this blocks until window is closed)
    plt.show()

    # Clean up AI window
    if ai_window:
        ai_window.close()

    # Show completion message
    print("\n" + "=" * 80)
    print("[VISUALIZATION COMPLETE]")
    print("=" * 80)


def run_simulation_mode():
    """Run simulation mode (multiple battles with statistics)"""
    print("\n" + "=" * 80)
    print("SIMULATION MODE - Batch Combat Analysis")
    print("=" * 80)
    print()

    # Character selection
    character_id, class_name = select_character()

    # Weapon selection
    weapon_id = select_weapon_for_class(class_name)

    # Armor selection
    armor_group_id = select_armor_group(class_name)

    # Boss selection
    monster_id = select_boss()

    # AI Skill
    ai_skill = select_ai_skill()

    # Number of battles
    print("\n" + "=" * 80)
    print("NUMBER OF BATTLES")
    print("=" * 80)
    print("Enter number of battles to simulate (default: 100)")
    print()

    num_input = input("Number of battles: ").strip()
    try:
        num_battles = int(num_input) if num_input else 100
        num_battles = max(1, min(10000, num_battles))  # Limit 1-10000
    except ValueError:
        num_battles = 100

    print("\n" + "=" * 80)
    print("RUNNING SIMULATION...")
    print("=" * 80)

    # Run simulation with equipment
    sim = CombatSimulator(verbose=False)
    logs = sim.run_batch(
        character_id=character_id,
        monster_id=monster_id,
        ai_skill=ai_skill,
        num_battles=num_battles,
        show_progress=True,
        weapon_id=weapon_id,
        armor_group_id=armor_group_id
    )

    # Get statistics
    stats = sim.get_statistics()

    # Print statistics
    sim.print_statistics()

    # Save to CSV
    csv_file = sim.save_logs_to_csv()

    # Ask for visualization
    print("\n" + "=" * 80)
    print("VISUALIZATION")
    print("=" * 80)
    show_viz = input("Show statistical charts? (y/n, default: y): ").strip().lower()

    if show_viz != 'n':
        print("\nGenerating charts...")
        CombatVisualizer.plot_comprehensive_dashboard(logs, stats)
        CombatVisualizer.show_all()

    print("\n" + "=" * 80)
    print("[SIMULATION COMPLETE]")
    print("=" * 80)
    print(f"Results saved to: {csv_file}")
    print("All charts closed. Statistics have been generated.")
    print("=" * 80)


def run_pvp_mode():
    """Run PvP visualization mode"""
    print("\n" + "=" * 80)
    print("PVP MODE - Character vs Character Combat")
    print("=" * 80)
    print()

    # Player 1 selection
    print("PLAYER 1 - Select Character")
    print("=" * 80)
    char1_id, class1_name = select_character()
    weapon1_id = select_weapon_for_class(class1_name)
    armor1_id = select_armor_group(class1_name)

    # Player 2 selection
    print("\n" + "=" * 80)
    print("PLAYER 2 - Select Character")
    print("=" * 80)
    for i, (_, class_name, desc) in enumerate(CHARACTER_OPTIONS, 1):
        print(f"{i}. {class_name} ({desc})")
    print()

    idx = get_input_choice("Enter choice (1-8, default 2): ", len(CHARACTER_OPTIONS), default=2)
    char2_id, class2_name, _ = CHARACTER_OPTIONS[idx]
    weapon2_id = select_weapon_for_class(class2_name)
    armor2_id = select_armor_group(class2_name)

    # AI Skill
    ai_skill = select_ai_skill()

    # AI Visualization option
    print("\n" + "=" * 80)
    print("AI VISUALIZATION")
    print("=" * 80)
    show_ai = input("Show AI Decision Trees? (y/n, default: y): ").strip().lower()
    use_ai_viz = show_ai != 'n'

    print("\n" + "=" * 80)
    print("STARTING PVP COMBAT...")
    print("=" * 80)
    print()

    # Create players (positioned for combat - attack range is ~120)
    player1 = create_player((-100, 0), char1_id, weapon1_id, armor1_id)
    player2 = create_player((100, 0), char2_id, weapon2_id, armor2_id)

    # Create PvP AI for both players
    # Player 1 gets slightly higher skill, Player 2 uses the selected skill level
    ai_player1 = create_pvp_ai(player1, player2, skill_level=min(0.95, ai_skill + 0.1), class_type=class1_name)
    ai_player2 = create_pvp_ai(player2, player1, skill_level=ai_skill, class_type=class2_name)

    # Create PvP visualizer - always use standard (combat only)
    visualizer = SimplePvPVisualizer(player1, player2, class1_name, class2_name)

    # Create shared state system for AI visualization
    state_manager = None
    ai_proxies = None
    ai_window = None

    if use_ai_viz:
        # Create shared state manager and proxies
        entities = {'player1': player1, 'player2': player2}
        ais = {'player1': ai_player1, 'player2': ai_player2}
        state_manager, ai_proxies = create_shared_visualization_system(entities, ais)

        # Create separate AI windows with proxies
        ai_window = DualAIWindow(
            ai_proxies['player1'], ai_proxies['player2'],
            p1_name=class1_name,
            p2_name=class2_name,
            update_interval=200  # 5 FPS for AI
        )
        ai_window.start()
        print("\n[AI Windows] Separate AI visualization windows opened!")
        print("  - Two independent windows for each player")
        print("  - Update rate: 5 FPS (optimized for performance)")
        print("  - Larger nodes for better readability")
        print("  - Centralized calculation for better performance")

    # Animation
    delta_time = 0.1
    max_time = 120
    time_elapsed = [0.0]
    animation_running = [True]

    def update_frame(frame_num):
        if not animation_running[0]:
            return []

        time_elapsed[0] += delta_time

        # Update PvP AI for both players
        ai_player1.update(delta_time, time_elapsed[0])
        ai_player2.update(delta_time, time_elapsed[0])

        # Update both players
        player1.update(delta_time)
        player2.update(delta_time)

        # Update shared state manager (centralized calculation, done once)
        if state_manager:
            entities = {'player1': player1, 'player2': player2}
            ais = {'player1': ai_player1, 'player2': ai_player2}
            state_manager.update_game_state(entities, ais, time_elapsed[0], delta_time)
            # Update AI proxies from shared state
            ai_proxies['player1'].update_from_shared_state()
            ai_proxies['player2'].update_from_shared_state()

        visualizer.update(time_elapsed[0])

        # Check end
        if player1.health <= 0 or player2.health <= 0 or time_elapsed[0] >= max_time:
            animation_running[0] = False
            print("\n" + "=" * 80)
            if player1.health <= 0 and player2.health <= 0:
                print("[DOUBLE KO!]")
            elif player1.health <= 0:
                print(f"[PLAYER 2 WINS!] {class2_name}")
            elif player2.health <= 0:
                print(f"[PLAYER 1 WINS!] {class1_name}")
            else:
                print("[TIME'S UP]")
            print(f"\nFinal:")
            print(f"  Player 1 ({class1_name}): {player1.health:.0f}/{player1.max_health:.0f}")
            print(f"  Player 2 ({class2_name}): {player2.health:.0f}/{player2.max_health:.0f}")
            print(f"  P1 Stats: {player1.get_combat_stats()}")
            print(f"  P2 Stats: {player2.get_combat_stats()}")
            print("=" * 80)

            # Close AI windows if exist
            if ai_window:
                ai_window.close()

        return []

    # Create animation
    animation = FuncAnimation(
        visualizer.fig,
        update_frame,
        interval=int(delta_time * 1000),
        blit=False,
        repeat=False,
        cache_frame_data=False
    )

    plt.show()

    # Clean up AI windows
    if ai_window:
        ai_window.close()

    # Show completion message
    print("\n" + "=" * 80)
    print("[PVP VISUALIZATION COMPLETE]")
    print("=" * 80)


def run_pvp_simulation_mode():
    """Run PvP simulation mode (multiple battles with statistics)"""
    print("\n" + "=" * 80)
    print("PVP SIMULATION MODE - Batch Combat Analysis")
    print("=" * 80)
    print()

    # Player 1 selection
    print("PLAYER 1 - Select Character")
    print("=" * 80)
    char1_id, class1_name = select_character()
    weapon1_id = select_weapon_for_class(class1_name)
    armor1_id = select_armor_group(class1_name)

    # Player 2 selection
    print("\n" + "=" * 80)
    print("PLAYER 2 - Select Character")
    print("=" * 80)
    for i, (_, class_name, desc) in enumerate(CHARACTER_OPTIONS, 1):
        print(f"{i}. {class_name} ({desc})")
    print()

    idx = get_input_choice("Enter choice (1-8, default 2): ", len(CHARACTER_OPTIONS), default=2)
    char2_id, class2_name, _ = CHARACTER_OPTIONS[idx]
    weapon2_id = select_weapon_for_class(class2_name)
    armor2_id = select_armor_group(class2_name)

    # AI Skill
    ai_skill = select_ai_skill()

    # Number of battles
    print("\n" + "=" * 80)
    print("NUMBER OF BATTLES")
    print("=" * 80)
    print("Enter number of battles to simulate (default: 100)")
    print()

    num_input = input("Number of battles: ").strip()
    try:
        num_battles = int(num_input) if num_input else 100
        num_battles = max(1, min(10000, num_battles))  # Limit 1-10000
    except ValueError:
        num_battles = 100

    print("\n" + "=" * 80)
    print("RUNNING PVP SIMULATION...")
    print("=" * 80)

    # Run simulation with equipment
    sim = PvPSimulator(verbose=False)
    results, stats = sim.run_pvp_batch(
        char1_id=char1_id,
        char2_id=char2_id,
        num_battles=num_battles,
        ai_skill=ai_skill,
        show_progress=True,
        weapon1_id=weapon1_id,
        armor1_id=armor1_id,
        weapon2_id=weapon2_id,
        armor2_id=armor2_id
    )

    # Print statistics
    print("\n" + "=" * 80)
    print("PVP SIMULATION RESULTS")
    print("=" * 80)
    print(f"\nTotal Battles: {stats['total_battles']}")
    print(f"\n{class1_name} (Player 1):")
    print(f"  Wins: {stats['p1_wins']} ({stats['p1_win_rate']:.1f}%)")
    print(f"  Avg HP Remaining: {stats['avg_p1_hp']:.0f}")

    print(f"\n{class2_name} (Player 2):")
    print(f"  Wins: {stats['p2_wins']} ({stats['p2_win_rate']:.1f}%)")
    print(f"  Avg HP Remaining: {stats['avg_p2_hp']:.0f}")

    print(f"\nTimeouts: {stats['timeouts']}")
    print(f"Average Combat Time: {stats['avg_combat_time']:.1f}s")

    # Determine balance verdict
    win_rate_diff = abs(stats['p1_win_rate'] - stats['p2_win_rate'])
    print("\n" + "-" * 80)
    print("MATCHUP VERDICT:")
    if win_rate_diff < 10:
        print("  [BALANCED] Perfectly Balanced - Very close matchup!")
    elif win_rate_diff < 20:
        print("  [BALANCED] Balanced - Slight advantage to one side")
    elif win_rate_diff < 35:
        print("  [UNBALANCED] Clear advantage to one side")
    else:
        print("  [SEVERELY UNBALANCED] Dominant matchup")
    print("=" * 80)

    # Ask for visualization
    print("\n" + "=" * 80)
    print("VISUALIZATION")
    print("=" * 80)
    show_viz = input("Show statistical charts? (y/n, default: y): ").strip().lower()

    if show_viz != 'n':
        print("\nGenerating PvP analysis charts...")
        PvPStatsVisualizer.plot_comprehensive_dashboard(results, stats, class1_name, class2_name)
        PvPStatsVisualizer.show_all()

    print("\n" + "=" * 80)
    print("[PVP SIMULATION COMPLETE]")
    print("=" * 80)
    print("All charts closed. PvP analysis has been completed.")
    print("=" * 80)


def wait_for_user():
    """Wait for user to press Enter before returning to menu"""
    print("\n" + "=" * 80)
    input("Press ENTER to return to main menu...")
    print()
    # Close all matplotlib windows
    plt.close('all')


def main():
    """Main menu with loop"""
    while True:
        print("\n" + "=" * 80)
        print("SOULSLIKE COMBAT SIMULATOR")
        print("=" * 80)
        print()
        print("SELECT MODE:")
        print("=" * 80)
        print("1. PvE VISUALIZATION - Watch a single PvE combat with real-time animation")
        print("2. PvE SIMULATION - Run multiple PvE battles and analyze statistics")
        print("3. PvP VISUALIZATION - Character vs Character combat with animation")
        print("4. PvP SIMULATION - Multiple PvP battles with matchup analysis")
        print("5. EXIT - Close the program")
        print()

        choice = input("Enter choice (1-5, default 1): ").strip()

        if choice == "5":
            print("\n" + "=" * 80)
            print("Thank you for using Soulslike Combat Simulator!")
            print("=" * 80)
            break
        elif choice == "2":
            run_simulation_mode()
            wait_for_user()
        elif choice == "3":
            run_pvp_mode()
            wait_for_user()
        elif choice == "4":
            run_pvp_simulation_mode()
            wait_for_user()
        else:
            run_visualization_mode()
            wait_for_user()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
