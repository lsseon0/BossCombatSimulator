"""
AI Decision Tree Visualizer - Real-time graphical visualization of AI decision making
Uses graph-based node/edge representation with highlighting
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import networkx as nx
import math


class AIDecisionVisualizer:
    """
    Visualizes AI decision-making process in real-time using a graph structure
    Shows nodes (decisions/conditions) and edges (decision flow) with highlighting
    """

    def __init__(self, ax, ai_controller, player_name, position='left'):
        """
        Initialize AI decision visualizer

        Args:
            ax: matplotlib axis for drawing
            ai_controller: AI controller instance (PvPAI or PlayerAI)
            player_name: Display name
            position: 'left' or 'right' for layout
        """
        self.ax = ax
        self.ai = ai_controller
        self.player_name = player_name
        self.position = position

        # Graph structure for decision tree
        self.graph = nx.DiGraph()
        self.node_positions = {}
        self.node_visual_objects = {}  # Store patches for updating
        self.edge_visual_objects = {}  # Store arrow patches

        # Color scheme
        self.colors = {
            'active': '#FFD700',      # Gold - currently executing
            'success': '#00FF00',     # Green - condition passed
            'failure': '#FF4444',     # Red - condition failed
            'inactive': '#888888',    # Gray - not evaluated
            'blocked': '#FF00FF',     # Magenta - blocked by state
            'pending': '#AAAAAA',     # Light gray - waiting
            'executing': '#FFA500',   # Orange - action executing
        }

        # Setup the axis
        self.ax.clear()
        self.ax.set_xlim(-0.5, 10.5)
        self.ax.set_ylim(-0.5, 10.5)
        self.ax.axis('off')
        self.ax.set_aspect('equal')

        # Title
        self.ax.text(5, 9.5, f"{player_name} AI Decision Tree",
                    fontsize=12, fontweight='bold', ha='center')

        # Build the decision tree structure
        self._build_decision_tree()

    def _build_decision_tree(self):
        """Build the decision tree graph structure"""
        # Define the tree structure based on AI type
        if hasattr(self.ai, 'boss'):  # PlayerAI (vs Boss)
            self._build_player_ai_tree()
        else:  # PvPAI
            self._build_pvp_ai_tree()

    def _build_player_ai_tree(self):
        """Build decision tree for PlayerAI (Boss combat)"""
        # Root node
        self.graph.add_node('root', label='AI Update', node_type='root')

        # State check
        self.graph.add_node('state_check', label='Can Act?', node_type='condition')
        self.graph.add_edge('root', 'state_check')

        # Reaction timer check
        self.graph.add_node('reaction_timer', label='Reacting?', node_type='condition')
        self.graph.add_edge('state_check', 'reaction_timer')

        # Priority 1: Telegraph check
        self.graph.add_node('check_telegraph', label='Boss Telegraph?', node_type='condition')
        self.graph.add_edge('reaction_timer', 'check_telegraph')

        self.graph.add_node('react_to_telegraph', label='React to Attack', node_type='action')
        self.graph.add_edge('check_telegraph', 'react_to_telegraph')

        # Priority 2: Boss vulnerable
        self.graph.add_node('check_boss_vulnerable', label='Boss Vulnerable?', node_type='condition')
        self.graph.add_edge('check_telegraph', 'check_boss_vulnerable')

        self.graph.add_node('exploit_opening', label='Exploit Opening', node_type='action')
        self.graph.add_edge('check_boss_vulnerable', 'exploit_opening')

        # Priority 3: Proactive attack
        self.graph.add_node('check_proactive_attack', label='Can Attack?', node_type='condition')
        self.graph.add_edge('check_boss_vulnerable', 'check_proactive_attack')

        self.graph.add_node('proactive_attack', label='Proactive Attack', node_type='action')
        self.graph.add_edge('check_proactive_attack', 'proactive_attack')

        # Priority 4: Positioning
        self.graph.add_node('aggressive_positioning', label='Aggressive Pos', node_type='action')
        self.graph.add_node('maintain_distance', label='Maintain Distance', node_type='action')

        self.graph.add_edge('check_proactive_attack', 'aggressive_positioning')
        self.graph.add_edge('check_proactive_attack', 'maintain_distance')

        # Calculate positions (hierarchical layout with spacing)
        # Vertical spacing: 1.5 units between levels
        # Horizontal spacing: 3.0 units between siblings
        self.node_positions = {
            'root': (5, 9.5),
            'state_check': (5, 8.0),
            'reaction_timer': (5, 6.5),
            'check_telegraph': (5, 5.0),
            'react_to_telegraph': (1.5, 3.5),
            'check_boss_vulnerable': (5, 3.5),
            'exploit_opening': (3, 2.0),
            'check_proactive_attack': (5, 2.0),
            'proactive_attack': (7, 2.0),
            'aggressive_positioning': (3, 0.5),
            'maintain_distance': (7, 0.5),
        }

    def _build_pvp_ai_tree(self):
        """Build decision tree for PvPAI"""
        # Root node
        self.graph.add_node('root', label='AI Update', node_type='root')

        # State check
        self.graph.add_node('state_check', label='Can Act?', node_type='condition')
        self.graph.add_edge('root', 'state_check')

        # Reaction timer
        self.graph.add_node('reaction_timer', label='Reacting?', node_type='condition')
        self.graph.add_edge('state_check', 'reaction_timer')

        # Priority 1: Opponent attacking
        self.graph.add_node('check_opponent_attack', label='Opponent Attack?', node_type='condition')
        self.graph.add_edge('reaction_timer', 'check_opponent_attack')

        self.graph.add_node('react_to_attack', label='React to Attack', node_type='action')
        self.graph.add_edge('check_opponent_attack', 'react_to_attack')

        # Priority 2: Opponent vulnerable
        self.graph.add_node('check_opponent_vulnerable', label='Opponent Vulnerable?', node_type='condition')
        self.graph.add_edge('check_opponent_attack', 'check_opponent_vulnerable')

        self.graph.add_node('punish_opponent', label='Punish!', node_type='action')
        self.graph.add_edge('check_opponent_vulnerable', 'punish_opponent')

        # Priority 3: Should attack
        self.graph.add_node('check_should_attack', label='Should Attack?', node_type='condition')
        self.graph.add_edge('check_opponent_vulnerable', 'check_should_attack')

        self.graph.add_node('initiate_attack', label='Initiate Attack', node_type='action')
        self.graph.add_edge('check_should_attack', 'initiate_attack')

        # Priority 4: Spacing
        self.graph.add_node('manage_spacing', label='Manage Spacing', node_type='action')
        self.graph.add_edge('check_should_attack', 'manage_spacing')

        # Calculate positions (hierarchical layout with spacing)
        self.node_positions = {
            'root': (5, 9.5),
            'state_check': (5, 8.0),
            'reaction_timer': (5, 6.5),
            'check_opponent_attack': (5, 5.0),
            'react_to_attack': (1.5, 3.5),
            'check_opponent_vulnerable': (5, 3.5),
            'punish_opponent': (3, 2.0),
            'check_should_attack': (5, 2.0),
            'initiate_attack': (7, 2.0),
            'manage_spacing': (5, 0.5),
        }

    def update(self, current_time=0.0):
        """Update visualization based on current AI state"""
        # Clear previous visual objects
        for obj in self.node_visual_objects.values():
            if obj is not None:
                obj.remove()
        for obj in self.edge_visual_objects.values():
            if obj is not None:
                obj.remove()

        self.node_visual_objects.clear()
        self.edge_visual_objects.clear()

        # Draw edges first (so they appear behind nodes)
        self._draw_edges()

        # Draw nodes
        self._draw_nodes()

        # Draw info panel
        self._draw_info_panel()

    def _get_node_edge_point(self, center, direction, width, height):
        """
        Calculate the point where a line from center intersects the node's edge

        Args:
            center: (x, y) node center position
            direction: (dx, dy) direction vector to target
            width: node width
            height: node height

        Returns:
            (x, y) intersection point on node edge
        """
        cx, cy = center
        dx, dy = direction

        # Avoid division by zero
        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return center

        # Half dimensions
        hw = width / 2.0
        hh = height / 2.0

        # Normalize direction
        length = math.sqrt(dx * dx + dy * dy)
        if length < 1e-6:
            return center
        dx /= length
        dy /= length

        # Calculate intersection with rectangle edges
        # Check all four edges and find the one we intersect

        # Right edge (x = cx + hw)
        if dx > 1e-6:
            t = hw / dx
            y = cy + t * dy
            if abs(y - cy) <= hh:
                return (cx + hw, y)

        # Left edge (x = cx - hw)
        if dx < -1e-6:
            t = -hw / dx
            y = cy + t * dy
            if abs(y - cy) <= hh:
                return (cx - hw, y)

        # Bottom edge (y = cy + hh)
        if dy > 1e-6:
            t = hh / dy
            x = cx + t * dx
            if abs(x - cx) <= hw:
                return (x, cy + hh)

        # Top edge (y = cy - hh)
        if dy < -1e-6:
            t = -hh / dy
            x = cx + t * dx
            if abs(x - cx) <= hw:
                return (x, cy - hh)

        # Fallback
        return center

    def _draw_edges(self):
        """Draw edges with highlighting for active path"""
        active_path = self.ai.active_decision_path if hasattr(self.ai, 'active_decision_path') else []

        for edge in self.graph.edges():
            source, target = edge
            if source not in self.node_positions or target not in self.node_positions:
                continue

            center1 = self.node_positions[source]
            center2 = self.node_positions[target]

            # Node dimensions
            node_width = 2.2
            node_height = 0.8

            # Calculate direction vector
            dx = center2[0] - center1[0]
            dy = center2[1] - center1[1]

            # Get edge points on node boundaries
            pos1 = self._get_node_edge_point(center1, (dx, dy), node_width, node_height)
            pos2 = self._get_node_edge_point(center2, (-dx, -dy), node_width, node_height)

            # Check if this edge is in the active path
            is_active = (source in active_path and target in active_path)

            # Draw arrow with clear visibility
            arrow = FancyArrowPatch(
                pos1, pos2,
                arrowstyle='->,head_width=0.4,head_length=0.5',
                color=self.colors['active'] if is_active else '#666666',
                linewidth=4 if is_active else 2,
                alpha=1.0 if is_active else 0.6,
                zorder=1,
                linestyle='-',
                mutation_scale=20
            )
            self.ax.add_patch(arrow)
            self.edge_visual_objects[edge] = arrow

    def _draw_nodes(self):
        """Draw decision nodes with status coloring"""
        decision_nodes = self.ai.decision_nodes if hasattr(self.ai, 'decision_nodes') else {}
        active_path = self.ai.active_decision_path if hasattr(self.ai, 'active_decision_path') else []

        for node in self.graph.nodes():
            if node not in self.node_positions:
                continue

            pos = self.node_positions[node]
            label = self.graph.nodes[node].get('label', node)
            node_type = self.graph.nodes[node].get('node_type', 'condition')

            # Determine node status and color
            if node == 'root':
                color = self.colors['active']
                alpha = 1.0
            elif node in active_path:
                color = self.colors['executing']
                alpha = 1.0
            elif node in decision_nodes:
                status = decision_nodes[node]
                if status == 'active':
                    color = self.colors['success']
                    alpha = 1.0
                elif status == 'blocked':
                    color = self.colors['blocked']
                    alpha = 0.8
                elif status == 'inactive':
                    color = self.colors['failure']
                    alpha = 0.6
                else:
                    color = self.colors['pending']
                    alpha = 0.4
            else:
                color = self.colors['inactive']
                alpha = 0.3

            # Node size based on type (INCREASED)
            width = 2.2 if node_type == 'action' else 2.0
            height = 0.8

            # Draw node box
            box = FancyBboxPatch(
                (pos[0] - width/2, pos[1] - height/2),
                width, height,
                boxstyle="round,pad=0.08",
                edgecolor='white' if node in active_path else 'black',
                facecolor=color,
                alpha=alpha,
                linewidth=4 if node in active_path else 2,
                zorder=2
            )
            self.ax.add_patch(box)
            self.node_visual_objects[node] = box

            # Draw label (LARGER FONT)
            text = self.ax.text(
                pos[0], pos[1], label,
                fontsize=11 if node_type == 'action' else 10,
                fontweight='bold' if node in active_path else 'normal',
                ha='center', va='center',
                color='black' if alpha > 0.5 else 'white',
                zorder=3
            )

    def _draw_info_panel(self):
        """Draw info panel with current decision details"""
        decision_details = self.ai.decision_details if hasattr(self.ai, 'decision_details') else {}
        last_decision = self.ai.last_decision if hasattr(self.ai, 'last_decision') else None

        # Info box background (LARGER)
        info_box = FancyBboxPatch(
            (0.1, 0.1), 5.5, 2.0,
            boxstyle="round,pad=0.08",
            edgecolor='white',
            facecolor='#333333',
            alpha=0.8,
            zorder=1
        )
        self.ax.add_patch(info_box)

        # Current decision (LARGER FONT)
        y_pos = 1.9
        self.ax.text(0.2, y_pos, "Current Decision:", fontsize=10, fontweight='bold',
                    color='white', ha='left', va='top', zorder=3)
        y_pos -= 0.35

        if last_decision:
            decision_display = last_decision.replace('_', ' ').title()
            self.ax.text(0.3, y_pos, f"• {decision_display}", fontsize=9,
                        color='#FFD700', ha='left', va='top', zorder=3)
            y_pos -= 0.28

            # Show details for current decision
            if last_decision in decision_details:
                details = decision_details[last_decision]
                for key, value in details.items():
                    if key != 'result':
                        self.ax.text(0.4, y_pos, f"{key}: {value}", fontsize=8,
                                    color='#CCCCCC', ha='left', va='top', zorder=3)
                        y_pos -= 0.22
                        if y_pos < 0.2:
                            break
        else:
            self.ax.text(0.3, y_pos, "Idle", fontsize=9,
                        color='#888888', ha='left', va='top', zorder=3)


class BehaviorTreeVisualizer:
    """
    Visualizes Behavior Tree structure for boss AI
    Shows tree hierarchy with node status
    """

    def __init__(self, ax, bt_root, entity_name):
        """
        Initialize BT visualizer

        Args:
            ax: matplotlib axis
            bt_root: Root node of behavior tree
            entity_name: Name of entity (e.g., "Boss")
        """
        self.ax = ax
        self.bt_root = bt_root
        self.entity_name = entity_name

        # Graph structure
        self.graph = nx.DiGraph()
        self.node_positions = {}
        self.node_visual_objects = {}
        self.edge_visual_objects = {}

        # Color scheme (same as decision visualizer)
        self.colors = {
            'success': '#00FF00',
            'failure': '#FF4444',
            'running': '#FFD700',
            'inactive': '#888888',
        }

        # Setup axis
        self.ax.clear()
        self.ax.set_xlim(-0.5, 10.5)
        self.ax.set_ylim(-0.5, 10.5)
        self.ax.axis('off')
        self.ax.set_aspect('equal')

        # Title
        self.ax.text(5, 9.5, f"{entity_name} Behavior Tree",
                    fontsize=12, fontweight='bold', ha='center')

        # Build tree structure
        self._build_tree_structure()

    def _build_tree_structure(self):
        """Build graph from BT node structure"""
        if self.bt_root is None:
            return

        # Traverse tree and build graph
        self._traverse_tree(self.bt_root, None, 0, 0)

        # Calculate positions using hierarchical layout
        if len(self.graph.nodes()) > 0:
            try:
                # Use spring layout as fallback
                self.node_positions = nx.spring_layout(self.graph, k=2, iterations=50)
                # Scale to fit our coordinate system
                for node in self.node_positions:
                    x, y = self.node_positions[node]
                    self.node_positions[node] = (x * 4 + 5, -y * 6 + 6)
            except:
                # Fallback to simple layout
                self.node_positions = {node: (5, 5) for node in self.graph.nodes()}

    def _traverse_tree(self, node, parent_id, depth, sibling_index):
        """Recursively traverse BT and build graph"""
        if node is None:
            return

        # Create unique ID for this node
        node_id = f"{node.name}_{id(node)}"

        # Add to graph
        node_label = node.name
        node_type = node.__class__.__name__
        self.graph.add_node(node_id, label=node_label, node_type=node_type, bt_node=node)

        # Add edge from parent
        if parent_id is not None:
            self.graph.add_edge(parent_id, node_id)

        # Traverse children if composite node
        if hasattr(node, 'children'):
            for i, child in enumerate(node.children):
                self._traverse_tree(child, node_id, depth + 1, i)

    def _get_node_edge_point(self, center, direction, width, height):
        """
        Calculate the point where a line from center intersects the node's edge
        (Same as AIDecisionVisualizer)
        """
        cx, cy = center
        dx, dy = direction

        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return center

        hw = width / 2.0
        hh = height / 2.0

        length = math.sqrt(dx * dx + dy * dy)
        if length < 1e-6:
            return center
        dx /= length
        dy /= length

        # Right edge
        if dx > 1e-6:
            t = hw / dx
            y = cy + t * dy
            if abs(y - cy) <= hh:
                return (cx + hw, y)

        # Left edge
        if dx < -1e-6:
            t = -hw / dx
            y = cy + t * dy
            if abs(y - cy) <= hh:
                return (cx - hw, y)

        # Bottom edge
        if dy > 1e-6:
            t = hh / dy
            x = cx + t * dx
            if abs(x - cx) <= hw:
                return (x, cy + hh)

        # Top edge
        if dy < -1e-6:
            t = -hh / dy
            x = cx + t * dx
            if abs(x - cx) <= hw:
                return (x, cy - hh)

        return center

    def update(self, current_time=0.0):
        """Update visualization based on BT node states"""
        # Clear previous objects
        for obj in self.node_visual_objects.values():
            if obj is not None:
                obj.remove()
        for obj in self.edge_visual_objects.values():
            if obj is not None:
                obj.remove()

        self.node_visual_objects.clear()
        self.edge_visual_objects.clear()

        # Draw edges
        for edge in self.graph.edges():
            source, target = edge
            if source not in self.node_positions or target not in self.node_positions:
                continue

            center1 = self.node_positions[source]
            center2 = self.node_positions[target]

            # Node dimensions (BT nodes)
            node_width = 1.8
            node_height = 0.9

            # Calculate direction vector
            dx = center2[0] - center1[0]
            dy = center2[1] - center1[1]

            # Get edge points on node boundaries
            pos1 = self._get_node_edge_point(center1, (dx, dy), node_width, node_height)
            pos2 = self._get_node_edge_point(center2, (-dx, -dy), node_width, node_height)

            arrow = FancyArrowPatch(
                pos1, pos2,
                arrowstyle='->,head_width=0.2,head_length=0.2',
                color='white',
                linewidth=1,
                alpha=0.5,
                zorder=1
            )
            self.ax.add_patch(arrow)
            self.edge_visual_objects[edge] = arrow

        # Draw nodes
        for node_id in self.graph.nodes():
            if node_id not in self.node_positions:
                continue

            pos = self.node_positions[node_id]
            node_data = self.graph.nodes[node_id]
            label = node_data.get('label', 'Node')
            bt_node = node_data.get('bt_node')

            # Get node status
            if bt_node and hasattr(bt_node, 'status'):
                status = bt_node.status.value.lower()
            else:
                status = 'inactive'

            # Determine color
            color = self.colors.get(status, self.colors['inactive'])
            alpha = 1.0 if status == 'running' else 0.6

            # Draw node (LARGER)
            box = FancyBboxPatch(
                (pos[0] - 0.9, pos[1] - 0.45),
                1.8, 0.9,
                boxstyle="round,pad=0.08",
                edgecolor='white' if status == 'running' else 'black',
                facecolor=color,
                alpha=alpha,
                linewidth=3 if status == 'running' else 2,
                zorder=2
            )
            self.ax.add_patch(box)
            self.node_visual_objects[node_id] = box

            # Draw label (LARGER FONT)
            self.ax.text(
                pos[0], pos[1], label,
                fontsize=10,
                fontweight='bold' if status == 'running' else 'normal',
                ha='center', va='center',
                color='black',
                zorder=3
            )
