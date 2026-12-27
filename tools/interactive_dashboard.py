"""
Interactive Balance Dashboard - Web-based real-time simulation dashboard
Uses Plotly Dash for interactive visualizations
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

import dash
from dash import dcc, html, Input, Output, State
import plotly.graph_objs as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from threading import Thread
import queue
import time
from typing import Dict, List
from src.combat.combat_simulator import CombatSimulator
from src.data.stat_loader import get_stat_db
from src.data.equipment_loader import get_equipment_db


class BalanceDashboard:
    """Interactive dashboard for balance analysis"""

    def __init__(self, host='127.0.0.1', port=8050):
        """
        Initialize dashboard

        Args:
            host: Server host
            port: Server port
        """
        self.host = host
        self.port = port
        self.app = dash.Dash(__name__, update_mode='reactive')
        self.stat_db = get_stat_db()
        self.eq_db = get_equipment_db()

        # Simulation state
        self.simulation_queue = queue.Queue()
        self.simulation_running = False
        self.current_results = pd.DataFrame()
        self.progress_data = []

        # Setup layout and callbacks
        self._setup_layout()
        self._setup_callbacks()

    def _setup_layout(self):
        """Setup dashboard layout"""

        # Get character and boss lists
        characters = self.stat_db.list_characters()
        char_names = []
        for char_id in characters:
            char = self.stat_db.get_character(char_id)
            if char:
                char_names.append({'label': char.character_name, 'value': char_id})

        monsters = ['cursed_knight', 'fire_dragon', 'ice_titan', 'shadow_demon', 'ancient_golem']
        monster_names = []
        for monster_id in monsters:
            monster = self.stat_db.get_monster(monster_id)
            if monster:
                monster_names.append({'label': monster.monster_name, 'value': monster_id})

        self.app.layout = html.Div([
            html.H1("Soulslike Balance Dashboard",
                   style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': 30}),

            # Control Panel
            html.Div([
                html.H3("Simulation Controls", style={'color': '#34495e'}),

                # Mode Selection
                html.Div([
                    html.Label("Mode:", style={'fontWeight': 'bold'}),
                    dcc.RadioItems(
                        id='mode-select',
                        options=[
                            {'label': ' PvE (vs Bosses)', 'value': 'pve'},
                            {'label': ' PvP (Character vs Character)', 'value': 'pvp'}
                        ],
                        value='pve',
                        inline=True,
                        style={'marginBottom': 20}
                    ),
                ]),

                html.Div([
                    html.Div([
                        html.Label("Characters to Test:", style={'fontWeight': 'bold'}),
                        dcc.Dropdown(
                            id='character-select',
                            options=[{'label': 'All Characters', 'value': 'all'}] + char_names,
                            value='all',
                            multi=False
                        ),
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),

                    html.Div([
                        html.Label(id='opponent-label', children="Bosses to Test:", style={'fontWeight': 'bold'}),
                        dcc.Dropdown(
                            id='boss-select',
                            options=[{'label': 'All Bosses', 'value': 'all'}] + monster_names,
                            value='all',
                            multi=False
                        ),
                    ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),

                    html.Div([
                        html.Label("Battles per Setup:", style={'fontWeight': 'bold'}),
                        dcc.Input(
                            id='num-battles',
                            type='number',
                            value=30,
                            min=5,
                            max=200,
                            step=5,
                            style={'width': '100%'}
                        ),
                    ], style={'width': '30%', 'display': 'inline-block'}),
                ], style={'marginBottom': 20}),

                html.Div([
                    html.Div([
                        html.Label("AI Skill Level:", style={'fontWeight': 'bold'}),
                        dcc.Slider(
                            id='ai-skill-slider',
                            min=0.5,
                            max=0.99,
                            step=0.05,
                            value=0.85,
                            marks={0.5: '50%', 0.65: '65%', 0.75: '75%', 0.85: '85%', 0.95: '95%', 0.99: '99%'},
                            tooltip={"placement": "bottom", "always_visible": True}
                        ),
                    ], style={'width': '70%', 'display': 'inline-block', 'marginRight': '3%'}),

                    html.Div([
                        html.Button('Start Simulation', id='start-btn', n_clicks=0,
                                  style={'backgroundColor': '#27ae60', 'color': 'white',
                                        'padding': '10px 20px', 'fontSize': 16,
                                        'border': 'none', 'borderRadius': 5, 'cursor': 'pointer',
                                        'width': '100%', 'marginTop': 20}),
                    ], style={'width': '25%', 'display': 'inline-block', 'verticalAlign': 'top'}),
                ], style={'marginBottom': 20}),

                # Progress bar
                html.Div([
                    html.Label("Progress:", style={'fontWeight': 'bold'}),
                    dcc.Interval(id='progress-interval', interval=500, n_intervals=0),
                    html.Div(id='progress-text', children='Ready',
                            style={'fontSize': 14, 'marginTop': 5, 'marginBottom': 5}),
                    html.Div([
                        html.Div(id='progress-bar', style={
                            'width': '0%',
                            'height': '30px',
                            'backgroundColor': '#3498db',
                            'transition': 'width 0.3s',
                            'borderRadius': 5,
                            'textAlign': 'center',
                            'lineHeight': '30px',
                            'color': 'white',
                            'fontWeight': 'bold'
                        })
                    ], style={'width': '100%', 'backgroundColor': '#ecf0f1',
                             'borderRadius': 5, 'marginBottom': 20}),
                ]),

            ], style={'backgroundColor': '#ecf0f1', 'padding': 20, 'borderRadius': 10, 'marginBottom': 30}),

            # Visualization Panels
            html.Div([
                # Win Rate Heatmap
                html.Div([
                    html.H3("Win Rate Matrix", style={'color': '#34495e'}),
                    dcc.Graph(id='heatmap-graph', style={'height': '500px'}),
                ], style={'width': '48%', 'display': 'inline-block', 'marginRight': '2%', 'verticalAlign': 'top'}),

                # Character Rankings
                html.Div([
                    html.H3("Character Rankings", style={'color': '#34495e'}),
                    dcc.Graph(id='rankings-graph', style={'height': '500px'}),
                ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'}),
            ], style={'marginBottom': 30}),

            html.Div([
                # Boss Difficulty
                html.Div([
                    html.H3("Boss Difficulty Analysis", style={'color': '#34495e'}),
                    dcc.Graph(id='boss-difficulty-graph', style={'height': '400px'}),
                ], style={'width': '48%', 'display': 'inline-block', 'marginRight': '2%', 'verticalAlign': 'top'}),

                # Win Rate Distribution
                html.Div([
                    html.H3("Win Rate Distribution", style={'color': '#34495e'}),
                    dcc.Graph(id='distribution-graph', style={'height': '400px'}),
                ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'}),
            ], style={'marginBottom': 30}),

            # Detailed Statistics Table
            html.Div([
                html.H3("Detailed Statistics", style={'color': '#34495e'}),
                html.Div(id='stats-table'),
            ], style={'backgroundColor': '#ecf0f1', 'padding': 20, 'borderRadius': 10}),

            # Store for simulation data
            dcc.Store(id='simulation-data', data={}),
        ], style={'padding': 30, 'fontFamily': 'Arial, sans-serif', 'backgroundColor': '#f8f9fa'})

    def _setup_callbacks(self):
        """Setup interactive callbacks"""

        @self.app.callback(
            [Output('simulation-data', 'data'),
             Output('progress-text', 'children'),
             Output('progress-bar', 'style')],
            [Input('start-btn', 'n_clicks')],
            [State('character-select', 'value'),
             State('boss-select', 'value'),
             State('num-battles', 'value'),
             State('ai-skill-slider', 'value')]
        )
        def run_simulation(n_clicks, char_select, boss_select, num_battles, ai_skill):
            """Run simulation when button is clicked"""
            if n_clicks == 0:
                return {}, 'Ready', {'width': '0%', 'height': '30px', 'backgroundColor': '#3498db',
                                    'borderRadius': 5, 'textAlign': 'center', 'lineHeight': '30px',
                                    'color': 'white', 'fontWeight': 'bold'}

            # Get characters and bosses to test
            if char_select == 'all':
                characters = self.stat_db.list_characters()
            else:
                characters = [char_select]

            if boss_select == 'all':
                bosses = ['cursed_knight', 'fire_dragon', 'ice_titan', 'shadow_demon', 'ancient_golem']
            else:
                bosses = [boss_select]

            # Run simulations
            results = []
            total_tests = len(characters) * len(bosses)
            current_test = 0

            simulator = CombatSimulator(verbose=False)

            for char_id in characters:
                char = self.stat_db.get_character(char_id)
                char_name = char.character_name if char else char_id

                for boss_id in bosses:
                    boss = self.stat_db.get_monster(boss_id)
                    boss_name = boss.monster_name if boss else boss_id

                    # Run battles
                    logs = simulator.run_batch(
                        character_id=char_id,
                        monster_id=boss_id,
                        ai_skill=ai_skill,
                        num_battles=num_battles,
                        show_progress=False
                    )

                    stats = simulator.get_statistics(logs)

                    results.append({
                        'character_id': char_id,
                        'character_name': char_name,
                        'boss_id': boss_id,
                        'boss_name': boss_name,
                        'win_rate': stats['win_rate'],
                        'avg_hp': stats['avg_player_hp'],
                        'avg_time': stats['avg_combat_time'],
                        'total_battles': stats['total_battles']
                    })

                    current_test += 1

            progress_pct = 100
            progress_style = {
                'width': f'{progress_pct}%',
                'height': '30px',
                'backgroundColor': '#27ae60',
                'transition': 'width 0.3s',
                'borderRadius': 5,
                'textAlign': 'center',
                'lineHeight': '30px',
                'color': 'white',
                'fontWeight': 'bold'
            }

            return {'results': results}, f'Completed! ({total_tests} matchups tested)', progress_style

        @self.app.callback(
            Output('heatmap-graph', 'figure'),
            [Input('simulation-data', 'data')]
        )
        def update_heatmap(data):
            """Update win rate heatmap"""
            if not data or 'results' not in data:
                # Empty state
                return go.Figure().add_annotation(
                    text="Run a simulation to see results",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=20, color="gray")
                )

            results = data['results']
            df = pd.DataFrame(results)

            # Create pivot table
            pivot = df.pivot_table(
                values='win_rate',
                index='character_name',
                columns='boss_name',
                aggfunc='mean'
            )

            # Create heatmap
            fig = go.Figure(data=go.Heatmap(
                z=pivot.values,
                x=pivot.columns,
                y=pivot.index,
                colorscale='RdYlGn',
                text=np.round(pivot.values, 1),
                texttemplate='%{text}%',
                textfont={"size": 12},
                colorbar=dict(title="Win Rate %"),
                hoverongaps=False,
                hovertemplate='<b>%{y}</b> vs <b>%{x}</b><br>Win Rate: %{z:.1f}%<extra></extra>'
            ))

            fig.update_layout(
                xaxis_title="Boss",
                yaxis_title="Character",
                font=dict(size=11),
                height=500,
                margin=dict(l=150, r=20, t=40, b=100)
            )

            return fig

        @self.app.callback(
            Output('rankings-graph', 'figure'),
            [Input('simulation-data', 'data')]
        )
        def update_rankings(data):
            """Update character rankings"""
            if not data or 'results' not in data:
                return go.Figure().add_annotation(
                    text="Run a simulation to see results",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=20, color="gray")
                )

            results = data['results']
            df = pd.DataFrame(results)

            # Calculate average win rate per character
            char_avg = df.groupby('character_name')['win_rate'].mean().sort_values(ascending=True)

            # Color code based on win rate
            colors = ['#e74c3c' if x < 50 else '#f39c12' if x < 70 else '#27ae60'
                     for x in char_avg.values]

            fig = go.Figure(data=[
                go.Bar(
                    x=char_avg.values,
                    y=char_avg.index,
                    orientation='h',
                    marker=dict(color=colors),
                    text=[f'{x:.1f}%' for x in char_avg.values],
                    textposition='auto',
                    hovertemplate='<b>%{y}</b><br>Avg Win Rate: %{x:.1f}%<extra></extra>'
                )
            ])

            fig.update_layout(
                xaxis_title="Average Win Rate (%)",
                yaxis_title="Character",
                font=dict(size=11),
                height=500,
                margin=dict(l=150, r=20, t=40, b=60),
                showlegend=False
            )

            # Add target line at 60%
            fig.add_vline(x=60, line_dash="dash", line_color="blue",
                         annotation_text="Target 60%", annotation_position="top")

            return fig

        @self.app.callback(
            Output('boss-difficulty-graph', 'figure'),
            [Input('simulation-data', 'data')]
        )
        def update_boss_difficulty(data):
            """Update boss difficulty analysis"""
            if not data or 'results' not in data:
                return go.Figure().add_annotation(
                    text="Run a simulation to see results",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=20, color="gray")
                )

            results = data['results']
            df = pd.DataFrame(results)

            # Calculate average win rate vs each boss (100 - win_rate = difficulty)
            boss_avg = df.groupby('boss_name')['win_rate'].mean().sort_values(ascending=True)
            boss_difficulty = 100 - boss_avg

            # Color code
            colors = ['#27ae60' if x < 30 else '#f39c12' if x < 50 else '#e74c3c'
                     for x in boss_difficulty.values]

            fig = go.Figure(data=[
                go.Bar(
                    x=boss_difficulty.index,
                    y=boss_difficulty.values,
                    marker=dict(color=colors),
                    text=[f'{x:.1f}%' for x in boss_difficulty.values],
                    textposition='auto',
                    hovertemplate='<b>%{x}</b><br>Difficulty: %{y:.1f}%<br>Avg Win Rate: %{customdata:.1f}%<extra></extra>',
                    customdata=boss_avg.values
                )
            ])

            fig.update_layout(
                xaxis_title="Boss",
                yaxis_title="Difficulty Score (100 - Win Rate)",
                font=dict(size=11),
                height=400,
                margin=dict(l=60, r=20, t=40, b=100),
                showlegend=False
            )

            # Add target line at 40% difficulty (60% win rate)
            fig.add_hline(y=40, line_dash="dash", line_color="blue",
                         annotation_text="Target Difficulty", annotation_position="right")

            return fig

        @self.app.callback(
            Output('distribution-graph', 'figure'),
            [Input('simulation-data', 'data')]
        )
        def update_distribution(data):
            """Update win rate distribution"""
            if not data or 'results' not in data:
                return go.Figure().add_annotation(
                    text="Run a simulation to see results",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=20, color="gray")
                )

            results = data['results']
            df = pd.DataFrame(results)

            fig = go.Figure()

            # Histogram
            fig.add_trace(go.Histogram(
                x=df['win_rate'],
                nbinsx=20,
                name='Matchups',
                marker_color='#3498db',
                hovertemplate='Win Rate: %{x:.0f}%<br>Count: %{y}<extra></extra>'
            ))

            fig.update_layout(
                xaxis_title="Win Rate (%)",
                yaxis_title="Number of Matchups",
                font=dict(size=11),
                height=400,
                margin=dict(l=60, r=20, t=40, b=60),
                showlegend=False
            )

            # Add target range (50-70%)
            fig.add_vrect(x0=50, x1=70, fillcolor="green", opacity=0.1,
                         annotation_text="Target Range", annotation_position="top left")

            return fig

        @self.app.callback(
            Output('stats-table', 'children'),
            [Input('simulation-data', 'data')]
        )
        def update_stats_table(data):
            """Update detailed statistics table"""
            if not data or 'results' not in data:
                return html.Div("Run a simulation to see detailed statistics",
                              style={'textAlign': 'center', 'color': 'gray', 'padding': 20})

            results = data['results']
            df = pd.DataFrame(results)

            # Sort by win rate
            df_sorted = df.sort_values('win_rate', ascending=False)

            # Create HTML table
            table_header = [
                html.Thead(html.Tr([
                    html.Th("Rank", style={'padding': 10, 'textAlign': 'center'}),
                    html.Th("Character", style={'padding': 10}),
                    html.Th("Boss", style={'padding': 10}),
                    html.Th("Win Rate", style={'padding': 10, 'textAlign': 'center'}),
                    html.Th("Avg HP Left", style={'padding': 10, 'textAlign': 'center'}),
                    html.Th("Avg Time", style={'padding': 10, 'textAlign': 'center'}),
                    html.Th("Battles", style={'padding': 10, 'textAlign': 'center'}),
                ]))
            ]

            table_rows = []
            for idx, row in enumerate(df_sorted.itertuples(), 1):
                # Color code win rate
                if row.win_rate >= 70:
                    bg_color = '#d4edda'
                elif row.win_rate >= 50:
                    bg_color = '#fff3cd'
                else:
                    bg_color = '#f8d7da'

                table_rows.append(html.Tr([
                    html.Td(str(idx), style={'padding': 10, 'textAlign': 'center'}),
                    html.Td(row.character_name, style={'padding': 10}),
                    html.Td(row.boss_name, style={'padding': 10}),
                    html.Td(f"{row.win_rate:.1f}%", style={'padding': 10, 'textAlign': 'center', 'backgroundColor': bg_color, 'fontWeight': 'bold'}),
                    html.Td(f"{row.avg_hp:.1f}%", style={'padding': 10, 'textAlign': 'center'}),
                    html.Td(f"{row.avg_time:.1f}s", style={'padding': 10, 'textAlign': 'center'}),
                    html.Td(str(row.total_battles), style={'padding': 10, 'textAlign': 'center'}),
                ], style={'borderBottom': '1px solid #dee2e6'}))

            table_body = [html.Tbody(table_rows)]

            return html.Table(
                table_header + table_body,
                style={'width': '100%', 'borderCollapse': 'collapse', 'backgroundColor': 'white'}
            )

    def run(self, debug=False):
        """
        Start the dashboard server

        Args:
            debug: Enable debug mode
        """
        print("=" * 80)
        print("INTERACTIVE BALANCE DASHBOARD")
        print("=" * 80)
        print(f"\nStarting server at http://{self.host}:{self.port}")
        print("\nFeatures:")
        print("  - Real-time win rate heatmap")
        print("  - Character rankings")
        print("  - Boss difficulty analysis")
        print("  - Win rate distribution")
        print("  - Detailed statistics table")
        print("\nPress Ctrl+C to stop the server")
        print("=" * 80)

        self.app.run_server(host=self.host, port=self.port, debug=debug)


if __name__ == "__main__":
    dashboard = BalanceDashboard()
    dashboard.run(debug=False)
