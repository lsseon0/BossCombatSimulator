# Simulation Mode Documentation

## Overview

The simulation mode allows you to run **hundreds or thousands of combat battles** without visualization, collecting detailed statistics and exporting results to CSV for analysis.

---

## Features

### ✅ Fast Batch Simulation
- Run 1-10,000 battles automatically
- No GUI overhead - pure calculation
- Average: ~0.01-0.02s per battle

### ✅ Comprehensive Logging
- Every battle logged with timestamp
- Player and boss stats tracked
- Combat metrics recorded (dodges, parries, attacks)

### ✅ CSV Export
- Auto-saved to `logs/` folder
- Timestamped filenames
- Import into Excel, Python, or analytics tools

### ✅ Statistical Analysis
- Win rate, loss rate, timeout rate
- Average combat time
- Average HP remaining
- Average actions per battle

### ✅ Visual Analytics
- 4-panel dashboard with charts
- Win rate pie chart
- Combat time distribution
- Action statistics bars
- HP comparison

---

## Usage

### Run Simulation Mode

```bash
python main_menu.py
```

Select option **2. SIMULATION MODE**

### Input Flow

#### 1. Character Selection
```
SELECT YOUR CHARACTER
1. Hunter (Balanced)
2. Warrior (Aggressive)
3. Knight (Tank)
4. Rogue (Agile)
5. Berserker (Damage)
6. Tank (Defensive)
7. Glass Cannon (High Risk)
8. Speedster (Fast)

Enter choice (1-8, default 1):
```

#### 2. Boss Selection
```
SELECT YOUR OPPONENT
1. Tutorial Boss (Easy)
2. Cursed Knight (Normal)
3. Fire Dragon (Hard)
4. Shadow Demon (Fast)
5. Ice Titan (Tank)

Enter choice (1-5, default 2):
```

#### 3. AI Skill Level
```
SELECT AI SKILL LEVEL
1. Beginner (60% dodge chance)
2. Normal (75% dodge chance)
3. Skilled (85% dodge chance)
4. Expert (95% dodge chance)

Enter choice (1-4, default 3):
```

#### 4. Number of Battles
```
NUMBER OF BATTLES
Enter number of battles to simulate (default: 100)

Number of battles: 500
```

#### 5. Simulation Runs
```
Running 500 battles...
  Character: default_hunter
  Monster: cursed_knight
  AI Skill: 85%

  Progress: 50/500 (10%) - ETA: 0.5s
  Progress: 100/500 (20%) - ETA: 0.4s
  ...
  Progress: 500/500 (100%) - ETA: 0.0s

Completed 500 battles in 6.25s
  Average: 0.013s per battle
```

#### 6. Statistics Display
```
======================================================================
COMBAT STATISTICS
======================================================================
Total Battles: 500

Results:
  Wins:      250 ( 50.0%)
  Losses:    240 ( 48.0%)
  Timeouts:   10 (  2.0%)

Average Combat Time: 65.3s

Average Stats:
  Player HP Remaining: 32.5%
  Boss HP Remaining:   28.1%
  Dodges per battle:   15.3
  Parries per battle:  8.7
  Attacks per battle:  42.1
======================================================================

Saved 500 combat logs to: logs/combat_log_20251017_143052.csv
```

#### 7. Visualization (Optional)
```
VISUALIZATION
Show statistical charts? (y/n, default: y): y

Generating charts...
[4-panel dashboard displayed]
```

---

## CSV Log Format

### File Location
- `logs/combat_log_YYYYMMDD_HHMMSS.csv`

### Columns

| Column | Description | Example |
|--------|-------------|---------|
| `timestamp` | Battle timestamp | 2025-10-17 14:30:52 |
| `character_id` | Character ID | default_hunter |
| `character_name` | Character name | Hunter |
| `monster_id` | Monster ID | cursed_knight |
| `monster_name` | Monster name | Cursed Knight |
| `ai_skill` | AI skill level | 0.85 |
| `winner` | Battle result | player / boss / timeout |
| `combat_time` | Battle duration (s) | 65.3 |
| `player_hp_remaining` | Player HP left | 150.0 |
| `player_hp_percent` | Player HP % | 50.0 |
| `player_dodges` | Successful dodges | 15 |
| `player_parries` | Successful parries | 8 |
| `player_attacks` | Attacks landed | 42 |
| `player_damage_taken` | Total damage taken | 150.0 |
| `boss_hp_remaining` | Boss HP left | 0.0 |
| `boss_hp_percent` | Boss HP % | 0.0 |
| `boss_final_phase` | Final phase reached | 2 |

### Sample CSV
```csv
timestamp,character_id,character_name,monster_id,monster_name,ai_skill,winner,combat_time,player_hp_remaining,player_hp_percent,player_dodges,player_parries,player_attacks,player_damage_taken,boss_hp_remaining,boss_hp_percent,boss_final_phase
2025-10-17 14:30:52,default_hunter,Hunter,cursed_knight,Cursed Knight,0.85,player,65.30,150.0,50.0,15,8,42,150.0,0.0,0.0,2
2025-10-17 14:30:53,default_hunter,Hunter,cursed_knight,Cursed Knight,0.85,boss,72.10,0.0,0.0,12,5,38,300.0,350.5,29.2,2
...
```

---

## Visualization Dashboard

### 4-Panel Layout

#### 1. Combat Results (Pie Chart)
- Win percentage (green)
- Loss percentage (red)
- Timeout percentage (yellow)
- Exploded wins slice for emphasis

#### 2. Combat Time Distribution (Histogram)
- Wins (green bars)
- Losses (red bars)
- X-axis: Combat time in seconds
- Y-axis: Frequency

#### 3. Average Actions (Bar Chart)
- Dodges (blue)
- Parries (yellow)
- Attacks (red)
- Values labeled on bars

#### 4. Average Statistics (Bar Chart)
- Player HP remaining (%)
- Boss HP remaining (%)
- Average combat time (scaled)

---

## Use Cases

### 1. Balance Testing
```
# Test different AI skill levels
Run 1000 battles at 60% skill
Run 1000 battles at 85% skill
Run 1000 battles at 95% skill

# Compare win rates
# Adjust character/boss stats in CSV
```

### 2. Character Comparison
```
# Test all 8 characters vs same boss
Hunter vs Cursed Knight (100 battles)
Warrior vs Cursed Knight (100 battles)
Tank vs Cursed Knight (100 battles)
...

# Compare win rates and combat times
```

### 3. Boss Difficulty Analysis
```
# Test same character vs all bosses
Hunter vs Tutorial Boss (100 battles)
Hunter vs Cursed Knight (100 battles)
Hunter vs Fire Dragon (100 battles)
Hunter vs Shadow Demon (100 battles)
Hunter vs Ice Titan (100 battles)

# Compare difficulty curves
```

### 4. Statistical Analysis
```python
# Load CSV in Python
import pandas as pd
df = pd.read_csv('logs/combat_log_20251017_143052.csv')

# Calculate advanced stats
print(df.groupby('winner').mean())
print(df['combat_time'].describe())

# Plot custom charts
import matplotlib.pyplot as plt
df.boxplot(column='combat_time', by='winner')
plt.show()
```

---

## Performance

### Speed
- **No Visualization**: ~0.01-0.02s per battle
- **1,000 battles**: ~10-20 seconds
- **10,000 battles**: ~2-3 minutes

### Limits
- Minimum: 1 battle
- Maximum: 10,000 battles per run
- No hard disk space limit (CSV files)

---

## Comparison: Visualization vs Simulation Mode

| Feature | Visualization Mode | Simulation Mode |
|---------|-------------------|-----------------|
| **Purpose** | Watch single battle | Analyze many battles |
| **Speed** | Real-time (2-5 min) | Fast (~0.01s/battle) |
| **Output** | Visual animation | CSV logs + charts |
| **Battles** | 1 at a time | 1-10,000 batch |
| **Use Case** | Entertainment, debugging | Statistics, balance |
| **Camera** | Smooth following | N/A |
| **Interactivity** | Watch in real-time | Review after completion |

---

## Tips

### For Best Results

1. **Start Small**: Run 10-50 battles first to estimate time
2. **Use High AI Skill**: 85-95% for realistic player behavior
3. **Save CSVs**: Keep logs for longitudinal analysis
4. **Compare Matchups**: Test character vs multiple bosses
5. **Adjust Balance**: Modify CSV stats based on win rates

### For Data Analysis

1. **Import to Excel**: Pivot tables and charts
2. **Use Python/R**: pandas, matplotlib, seaborn
3. **Track Over Time**: Compare different versions
4. **A/B Testing**: Test balance changes
5. **Machine Learning**: Train models on combat data

---

## Architecture

```
main_menu.py (Mode Selection)
    │
    ├─> run_visualization_mode()
    │   └─> SoulslikeVisualizer (Real-time animation)
    │
    └─> run_simulation_mode()
        ├─> CombatSimulator.run_batch()
        │   ├─> simulate_combat() × N
        │   └─> Suppressed stdout
        ├─> CombatSimulator.save_logs_to_csv()
        │   └─> logs/combat_log_*.csv
        ├─> CombatSimulator.print_statistics()
        │   └─> Console output
        └─> CombatVisualizer.plot_comprehensive_dashboard()
            └─> matplotlib charts
```

---

## Summary

Simulation mode provides **powerful data collection and analysis** capabilities:

✅ **Batch Processing**: 1-10,000 battles automatically
✅ **CSV Export**: Professional data format
✅ **Statistical Analysis**: Win rates, averages, distributions
✅ **Visual Analytics**: Comprehensive dashboard
✅ **Fast Execution**: ~0.01-0.02s per battle
✅ **Flexible**: Test any character vs any boss

Perfect for:
- Game balance testing
- Character/boss comparison
- AI behavior analysis
- Data-driven design decisions
- Research and experimentation

---

## Example Session

```bash
$ python main_menu.py

SOULSLIKE COMBAT SIMULATOR
SELECT MODE:
1. VISUALIZATION MODE - Watch a single combat
2. SIMULATION MODE - Run multiple battles

Enter choice (1-2): 2

SIMULATION MODE - Batch Combat Analysis
SELECT YOUR CHARACTER
Enter choice (1-8): 1

SELECT YOUR OPPONENT
Enter choice (1-5): 2

SELECT AI SKILL LEVEL
Enter choice (1-4): 3

NUMBER OF BATTLES
Number of battles: 1000

Running 1000 battles...
  Character: default_hunter
  Monster: cursed_knight
  AI Skill: 85%

  Progress: 1000/1000 (100%) - ETA: 0.0s

Completed 1000 battles in 12.50s
  Average: 0.013s per battle

COMBAT STATISTICS
Total Battles: 1000
Wins: 520 (52.0%)
Losses: 470 (47.0%)
Timeouts: 10 (1.0%)

Saved 1000 combat logs to: logs/combat_log_20251017_143052.csv

Show statistical charts? (y/n): y

[Dashboard displayed]
```

**Ready to analyze combat data at scale!** 📊
