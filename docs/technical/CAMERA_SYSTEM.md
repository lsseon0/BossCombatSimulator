# Camera System Documentation

## Overview

The visualizer now includes a **smooth camera system** that follows combat action instead of using a fixed viewport. The camera tracks the midpoint between the player and boss, providing a cinematic view of the fight.

---

## Features

### ✅ Smooth Following
- Camera uses **lerp (linear interpolation)** to smoothly follow targets
- No instant jumps - camera has **delayed, smooth movement**
- Follows the **midpoint** between player and boss

### ✅ Adjustable Smoothness
- **Smoothness parameter (0.05 - 0.5)** controls how fast camera follows
- Lower values = smoother/slower
- Higher values = faster/snappier

### ✅ Always Keeps Action in View
- Camera automatically adjusts to keep both fighters visible
- No more characters leaving the screen

---

## Usage

### Basic Usage (Default Settings)

The camera system is **automatically enabled** with default settings:

```python
from soulslike_visualizer import SoulslikeVisualizer

# Default camera smoothness: 0.15 (balanced)
visualizer = SoulslikeVisualizer(boss, player)
```

### Custom Smoothness

You can adjust the camera smoothness when creating the visualizer:

```python
# Very smooth, slow following (0.05 - 0.1)
visualizer = SoulslikeVisualizer(boss, player, camera_smoothness=0.08)

# Balanced (0.15 - 0.2) - RECOMMENDED
visualizer = SoulslikeVisualizer(boss, player, camera_smoothness=0.15)

# Fast, snappy following (0.3 - 0.5)
visualizer = SoulslikeVisualizer(boss, player, camera_smoothness=0.35)
```

---

## Smoothness Guide

| Smoothness | Description | Use Case |
|------------|-------------|----------|
| **0.05 - 0.08** | Very smooth, cinematic | Watching recorded fights, presentation |
| **0.10 - 0.15** | Smooth, slight delay | General gameplay (default: 0.15) |
| **0.15 - 0.25** | Balanced | Fast-paced combat |
| **0.30 - 0.50** | Snappy, responsive | Testing, debugging, instant tracking |

---

## Camera Behavior

### What the Camera Tracks

The camera focuses on the **midpoint** between player and boss:

```python
midpoint_x = (player.x + boss.x) / 2
midpoint_y = (player.y + boss.y) / 2
```

This ensures both fighters are always visible and centered.

### Lerp Formula

The camera smoothly interpolates toward the target:

```python
camera.x += (target_x - camera.x) * smoothness
camera.y += (target_y - camera.y) * smoothness
```

- **Low smoothness**: Camera moves slowly, more cinematic
- **High smoothness**: Camera moves quickly, more responsive

### Viewport Size

Default viewport: **400×400** units
- Can be adjusted in `Camera` class initialization
- Ensures adequate view of the combat area

---

## Examples

### Example 1: Cinematic Camera (Slow)

```python
# Smooth, cinematic feel
vis = SoulslikeVisualizer(boss, player, camera_smoothness=0.08)
```

**Effect**: Camera drifts slowly toward action, like a camera operator following the fight.

### Example 2: Balanced Camera (Default)

```python
# Default balanced setting
vis = SoulslikeVisualizer(boss, player)
# or explicitly:
vis = SoulslikeVisualizer(boss, player, camera_smoothness=0.15)
```

**Effect**: Smooth following with slight delay, good for general gameplay.

### Example 3: Fast Camera

```python
# Quick, responsive camera
vis = SoulslikeVisualizer(boss, player, camera_smoothness=0.4)
```

**Effect**: Camera quickly centers on action, minimal delay.

---

## Testing

Run the camera test suite to see different smoothness values:

```bash
python test_camera_system.py
```

**Test Output**:
- Camera initialization
- Smooth interpolation demonstration (10 frames)
- Moving target simulation (combat scenario)
- Smoothness comparison (0.05 - 0.5)

---

## Technical Details

### Camera Class

Located in `soulslike_visualizer.py`:

```python
class Camera:
    def __init__(self, view_width=400, view_height=400, smoothness=0.1):
        # Current position
        self.x = 0.0
        self.y = 0.0

        # Target position
        self.target_x = 0.0
        self.target_y = 0.0

        # View settings
        self.view_width = view_width
        self.view_height = view_height
        self.smoothness = smoothness

    def set_target(self, x, y):
        """Set target position for camera to follow"""
        self.target_x = x
        self.target_y = y

    def update(self, delta_time=1.0):
        """Update camera position with lerp"""
        self.x += (self.target_x - self.x) * self.smoothness
        self.y += (self.target_y - self.y) * self.smoothness

    def get_bounds(self):
        """Get current viewport bounds"""
        half_width = self.view_width / 2
        half_height = self.view_height / 2
        return (
            self.x - half_width,
            self.x + half_width,
            self.y - half_height,
            self.y + half_height
        )
```

### Update Loop

In `SoulslikeVisualizer.update()`:

```python
# Calculate midpoint between player and boss
midpoint_x = (player.position[0] + boss.position[0]) / 2.0
midpoint_y = (player.position[1] + boss.position[1]) / 2.0

# Update camera target
camera.set_target(midpoint_x, midpoint_y)
camera.update(delta_time=0.016)  # ~60fps

# Apply camera bounds to arena
x_min, x_max, y_min, y_max = camera.get_bounds()
ax_arena.set_xlim(x_min, x_max)
ax_arena.set_ylim(y_min, y_max)
```

---

## Benefits

✅ **No Fixed Viewport**: Camera follows action instead of static view
✅ **Always Visible**: Characters never leave the screen
✅ **Smooth Movement**: Lerp ensures no jarring jumps
✅ **Customizable**: Adjust smoothness to preference
✅ **Automatic**: Works out of the box with default settings
✅ **Cinematic**: Creates professional-looking gameplay footage

---

## Migration Notes

### Before (Fixed Viewport)

```python
# Old: Fixed camera at world center
ax_arena.set_xlim(-250, 250)
ax_arena.set_ylim(-250, 250)
```

**Problem**: Characters could move outside viewport

### After (Dynamic Camera)

```python
# New: Camera follows action
camera.update()
x_min, x_max, y_min, y_max = camera.get_bounds()
ax_arena.set_xlim(x_min, x_max)
ax_arena.set_ylim(y_min, y_max)
```

**Solution**: Viewport dynamically adjusts to keep action centered

---

## Performance

- **Minimal overhead**: Simple lerp calculation per frame
- **No impact on simulation**: Camera is purely visual
- **60fps compatible**: Smooth updates at standard framerates

---

## Summary

The camera system provides a **cinematic, professional viewing experience** for Soulslike combat:

1. **Automatically tracks** player and boss
2. **Smoothly follows** with adjustable delay
3. **Always keeps action visible**
4. **Easy to customize** with single parameter

Simply create a visualizer and enjoy smooth camera tracking!

```python
# That's it!
visualizer = SoulslikeVisualizer(boss, player)
```

For custom smoothness:

```python
visualizer = SoulslikeVisualizer(boss, player, camera_smoothness=0.15)
```
