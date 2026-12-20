#!/usr/bin/env python3
"""Harbor - Procedural Industrial Floating Harbor Generator for Godot 3D.

Deterministic seeded scene: miniature industrial port under pink sunset.
Output: harbor.json with array of boxes [x,y,z,width,height,depth,"hexcolor",glow_bool]
Coordinates are box centers. Sea at y=-0.45, Y-up coordinate system.
Main dock bounds x[-7,7], z[-3,3], top y=0 must remain clear.
Camera: (10,12,15) looking at origin, orthographic size 22.

Usage: python3 harbor.py <seed>
"""

import json
import random
import sys
from typing import List, Any


def clear(boxes):
    result = []
    for box in boxes:
        x, y, z, width, height, depth, color, glow = box
        if width == 0.4 and depth == 6:
            x += 0.2
        if color == "ff8844":
            color = "154e66"
        blocked = (y + height / 2 > .001 and y - height / 2 < 2.4 and abs(x) < 7 + width / 2 and abs(z) < 3 + depth / 2)
        foreground_tower = z > 3 and height > 1
        if blocked or foreground_tower:
            continue
        result.append([x, y, z, width, height, depth, color, glow])
    return result

def generate_harbor(seed: int) -> List[List[Any]]:
    """Generate the complete harbor scene as a list of boxes."""

    # Random state with fixed seed for determinism
    rng = random.Random(seed)

    boxes = []

    # === SEA (large flat plane) ===
    boxes.append([0, -0.5, 0, 60, 0.1, 40, "ff8844", False])

    # === MAIN DOCK PLANKING ===
    # Wooden planks across the main dock area
    plank_width = 0.4
    num_planks = 35  # spans x[-7,7]
    for i in range(num_planks):
        x_pos = -7 + plank_width * i
        color = "8b7355" if i % 2 == 0 else "a0826d"
        boxes.append([x_pos, -0.05, 0, plank_width, 0.1, 6, color, False])

    # Dock support beams underneath
    beam_positions = [-6, -2, 2, 6]
    for x_beam in beam_positions:
        boxes.append([x_beam, -0.3, 0, 0.3, 0.3, 6, "654321", False])

    # === BOLLARDS around perimeter ===
    bollard_spots = [
        (-6.5, -2.5), (-6.5, 0), (-6.5, 2.5),
        (6.5, -2.5), (6.5, 0), (6.5, 2.5),
        (-3, -2.8), (3, -2.8),
        (-3, 2.8), (3, 2.8),
    ]
    for x_b, z_b in bollard_spots:
        # Post
        boxes.append([x_b, 0.3, z_b, 0.25, 0.6, 0.25, "4a4a4a", False])
        # Cap (slightly wider)
        boxes.append([x_b, 0.65, z_b, 0.35, 0.1, 0.35, "5a5a5a", False])
        # Chain link suggestion (small spheres approximated by tiny boxes)
        for dz in [-0.1, 0.1]:
            boxes.append([x_b, 0.45, z_b + dz, 0.05, 0.05, 0.05, "3a3a3a", False])

    # === ASYMMETRIC CARGO CRANES ===
    crane_configs = [
        {"x": -5, "z": -1.5, "height": 3.5, "arm_length": 3, "angle_offset": 15},
        {"x": 5.5, "z": 1.5, "height": 4, "arm_length": 2.5, "angle_offset": -20},
        {"x": 0, "z": 2.5, "height": 2.8, "arm_length": 2, "angle_offset": 10},
    ]

    for config in crane_configs:
        cx = config["x"]
        cz = config["z"]
        ch = config["height"]
        arm_len = config["arm_length"]
        angle_rad = config["angle_offset"] * 3.14159 / 180

        # Crane tower base
        boxes.append([cx, ch/2 - 0.1, cz, 0.5, ch, 0.5, "2c3e50", False])

        # Rotating cabin
        boxes.append([cx, ch - 0.3, cz, 0.7, 0.5, 0.7, "34495e", False])

        # Arm extending outward (asymmetric!)
        end_x = cx + arm_len * 0.8
        end_z = cz + arm_len * 0.6
        # Multiple segments for articulated look
        segments = 4
        for seg in range(segments):
            t = seg / segments
            sx = cx + (end_x - cx) * t
            sz = cz + (end_z - cz) * t
            sy = ch - 0.5 + (0.8 * (1-t))  # slight droop
            boxes.append([sx, sy, sz, 0.2, 0.15, 0.2, "e67e22", False])

        # Counterweight on opposite side
        cw_x = cx - arm_len * 0.3
        cw_z = cz - arm_len * 0.2
        boxes.append([cw_x, ch - 0.3, cw_z, 0.3, 0.4, 0.3, "7f8c8d", False])

        # Warning lights on top
        boxes.append([cx, ch + 0.1, cz, 0.15, 0.15, 0.15, "ff0000", True])

    # === CONTAINER SHIPS AND STACKS ===
    # Distant cargo ship silhouette (back right)
    ship_body_color = "1a1a2e"
    ship_deck_color = "2d3436"

    # Large container ship hull
    ship_configs = [
        {"x": -12, "z": -8, "width": 8, "depth": 3, "stacks": 3},
        {"x": 10, "z": -6, "width": 6, "depth": 2.5, "stacks": 2},
    ]

    for ship in ship_configs:
        sx = ship["x"]
        sz = ship["z"]
        sw = ship["width"]
        sd = ship["depth"]
        stacks = ship["stacks"]

        # Hull (partially submerged effect)
        boxes.append([sx, -0.7, sz, sw, 0.6, sd, ship_body_color, False])
        # Deck
        boxes.append([sx, -0.3, sz, sw - 0.5, 0.2, sd - 0.3, ship_deck_color, False])

        # Superstructure at back
        super_x = sx - sw/2 + 1
        boxes.append([super_x, 0.8, sz, 1.5, 1.8, sd-0.8, "16213e", False])
        # Windows on superstructure (luminous)
        for wy in [0.5, 0.9, 1.3]:
            boxes.append([super_x, wy, sz-sd/2+0.2, 0.4, 0.3, 0.05, "00ffff", True])
            boxes.append([super_x, wy, sz+sd/2-0.2, 0.4, 0.3, 0.05, "00ffff", True])

        # Container stacks on deck
        container_colors = ["e74c3c", "3498db", "f39c12", "2ecc71", "9b59b6"]
        for stack_idx in range(stacks):
            stack_x = sx + (stack_idx - stacks//2) * 2
            num_containers = rng.randint(2, 4)
            for c in range(num_containers):
                cy = 0 + c * 0.8
                ccolor = container_colors[(stack_idx + c) % len(container_colors)]
                boxes.append([stack_x, cy + 0.4, sz, 1.8, 0.8, sd*0.7, ccolor, False])

    # === DISTANT SILHOUETTED TOWERS (background skyline) ===
    tower_positions = [
        (-18, -12), (-15, -15), (-10, -13),
        (12, -14), (15, -12), (18, -15),
    ]

    for tx, tz in tower_positions:
        height_var = rng.uniform(4, 8)
        width_var = rng.uniform(1.5, 3)
        depth_var = rng.uniform(1.5, 3)

        # Main tower structure - dark navy
        tower_y = height_var / 2
        boxes.append([tx, tower_y, tz, width_var, height_var, depth_var, "0f1123", False])

        # Luminous windows scattered
        num_windows = int(height_var / 1.5)
        for w in range(num_windows):
            wy = rng.uniform(0.5, height_var - 0.5)
            wx_offset = rng.uniform(-width_var/3, width_var/3)
            wz_offset = rng.uniform(-depth_var/3, depth_var/3)

            # Window colors: mix of cyan and orange warm light
            window_color = "00ccff" if rng.random() > 0.3 else "ff9500"
            glow = rng.random() > 0.5

            boxes.append([
                tx + wx_offset,
                wy,
                tz + wz_offset,
                0.4, 0.5, 0.1,
                window_color,
                glow
            ])

        # Antenna or spire on some towers
        if rng.random() > 0.5:
            antenna_height = rng.uniform(1, 3)
            boxes.append([tx, height_var + antenna_height/2, tz, 0.1, antenna_height, 0.1, "2c2c2c", False])

    # === ADDITIONAL INDUSTRIAL ELEMENTS ===

    # Storage tanks near dock edge
    tank_positions = [(-6.5, 2.5), (-6.5, -2.5), (6.5, 2.5)]
    for tx, tz in tank_positions:
        # Cylindrical tank approximated by stacked boxes
        for layer in range(3):
            radius = 0.5 - layer * 0.1
            boxes.append([tx, layer * 0.5 + 0.25, tz, radius*2, 0.5, radius*2, "3d3d3d", False])

    # Piping runs along dock
    pipe_paths = [
        {"start": (-6, -0.1), "end": (6, -0.1), "segments": 8},
        {"start": (-6, 0.1), "end": (6, 0.1), "segments": 8},
    ]

    for path in pipe_paths:
        x0, z0 = path["start"]
        x1, z1 = path["end"]
        nseg = path["segments"]
        pipe_color = "708090"

        for s in range(nseg):
            t0 = s / nseg
            t1 = (s + 1) / nseg
            px = x0 + (x1 - x0) * (t0 + t1)/2
            pz = z0 + (z1 - z0) * (t0 + t1)/2
            boxes.append([px, 0.05, pz, abs(x1-x0)/nseg, 0.1, 0.15, pipe_color, False])

    # Reflection strips in water (metallic sheen approximation)
    for rx in range(-8, 9, 2):
        reflect_color = "ffa500" if rx % 4 == 0 else "add8e6"
        boxes.append([rx, -0.4, rng.uniform(-3, 3), 0.3, 0.05, 2, reflect_color, True])

    # Ambient lighting posts
    light_post_positions = [(-4, 0), (0, 0), (4, 0)]
    for lx, lz in light_post_positions:
        # Pole
        boxes.append([lx, 0.75, lz, 0.1, 1.5, 0.1, "2f2f2f", False])
        # Light fixture
        boxes.append([lx, 1.5, lz, 0.3, 0.2, 0.3, "ffffaa", True])
        # Glow halo (larger translucent box)
        boxes.append([lx, 1.5, lz, 0.5, 0.5, 0.5, "ffee88", True])

    # Floating debris/barrels in water
    barrel_count = 8
    for _ in range(barrel_count):
        bx = rng.uniform(-15, 15)
        bz = rng.uniform(-10, 10)
        by = -0.35
        barrels = ["8b4513", "daa520", "cd853f"]
        bcolor = rng.choice(barrels)
        boxes.append([bx, by, bz, 0.4, 0.4, 0.4, bcolor, False])

    # Distant seagulls (tiny white dots high up)
    bird_count = 6
    for _ in range(bird_count):
        bx = rng.uniform(-20, 20)
        bz = rng.uniform(-18, -8)
        by = rng.uniform(6, 10)
        boxes.append([bx, by, bz, 0.1, 0.05, 0.05, "ffffff", False])

    return clear(boxes)


def validate_determinism(seed: int):
    """Run multiple generations with same seed to verify consistency."""

    first_run = None
    test_count = 3

    for run_idx in range(test_count):
        current_seed = seed
        boxes = generate_harbor(current_seed)

        if first_run is None:
            first_run = boxes
        else:
            # Compare outputs
            if len(first_run) != len(boxes):
                print(f"FAIL: Run {run_idx} produced {len(boxes)} boxes, expected {len(first_run)}")
                return False

            for i, (box1, box2) in enumerate(zip(first_run, boxes)):
                if box1 != box2:
                    print(f"FAIL: Box {i} differs at run {run_idx}")
                    print(f"  Expected: {box1}")
                    print(f"  Got:      {box2}")
                    return False

    print(f"PASS: Determinism verified over {test_count} identical runs with seed {seed}")
    return True


def main():
    """Main entry point - accepts seed from command line."""
    if len(sys.argv) != 2:
        print("Usage: python3 harbor.py <seed>")
        print("Example: python3 harbor.py 123")
        sys.exit(1)

    try:
        SEED = int(sys.argv[1])
    except ValueError:
        print(f"Error: Seed must be an integer, got '{sys.argv[1]}'")
        sys.exit(1)

    print(f"Generating harbor with seed {SEED}...")

    # Generate scene
    scene_boxes = generate_harbor(SEED)

    # Validate determinism
    if not validate_determinism(SEED):
        print("ERROR: Determinism validation failed!")
        exit(1)

    # Verify constraints
    total_boxes = len(scene_boxes)
    print(f"Total boxes generated: {total_boxes}")

    if total_boxes >= 480:
        print(f"WARNING: Approaching limit ({total_boxes}/480)")

    # Write output
    output_data = scene_boxes

    with open("harbor.json", "w") as f:
        json.dump(output_data, f, indent=2)

    print(f"✓ Successfully wrote harbor.json with {len(output_data)} boxes")


if __name__ == "__main__":
    main()
