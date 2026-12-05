# Python Generale

A collection of standalone Python scripts covering 2D/3D games, algorithm visualization, and 4D mathematical/physics rendering.

## Project Files

### 1. [`brick_breacker.py`](brick_breacker.py)
A 2D arcade Brick Breaker game built with **Pygame**.

- **Gameplay & Mechanics:**
  - 10-column by 5-row brick grids with multi-hit bricks appearing on higher levels (2-hit bricks starting at level 2, 3-hit top rows at level 4+).
  - Combo scoring system (`1.65s` combo window, up to `x5` multiplier on a 50-point base score per brick).
  - Three collectible power-ups (`14%` drop rate):
    - **M (Multiball):** Spawns two additional angled balls.
    - **W (Wide Paddle):** Increases paddle width (up to `184px`).
    - **S (Slow Ball):** Reduces current ball speeds.
  - Starts with 3 lives; tracks score, level, lives, and active combo timer on the HUD, with particle bursts and floating messages.
- **Controls:**
  - `Left` / `Right` arrows, `A` / `D`, or hold Left Mouse Button to move the paddle.
  - `Space`, `Enter`, or Left Click to launch the ball (and restart on Game Over, or `R` on Game Over).
  - `Esc` to quit.
- **Dependencies:** `pygame` (listed in [`requirements.txt`](requirements.txt)).

---

### 2. [`Bubble_sort.py`](Bubble_sort.py)
An interactive 3D visualization of the **Bubble Sort** algorithm built with the **Ursina** engine.

- **Features:**
  - Renders an array of values (`[2, 3, 4, 5, 1, 6, 7, 8]`) as 3D bars with heights proportional to their values and numeric labels on a dark platform under a gantry crane.
  - Uses an animated overhead scanner with cyan light cones that moves above each pair being compared (`a[i] > a[j] ?`).
  - Smoothly animates adjacent bar swaps in a background thread (`threading.Thread`), highlights compared bars in cyan, and turns sorted bars green.
  - Includes a `START SORT` UI button to trigger the sorting animation.
- **Dependencies:** `ursina`.

---

### 3. [`majorana4d.py`](majorana4d.py)
A 4D-to-3D visualization of Majorana fields (`ψ` matter and `ψ^c = ψ*` time-reversed antimatter) built with **NumPy** and **Matplotlib**.

- **Features:**
  - Generates two closed 4D curves wound around a Clifford torus (`M_WIND = 3`, `N_WIND = 2`, `900` points) and applies composite 4D rotations across the `XW`, `YZ`, and `ZW` planes followed by perspective projection into 3D.
  - Computes and renders flickering zero-mode energy spikes (alternating gold and cyan rays) where matter and antimatter states approach each other (`ψ ≈ ψ*`).
  - Displays a live HUD with simulation time `t` and approximate active zero-mode count.
- **CLI Options:**
  - `--snapshot <file.png>`: Render and save a single frame at `--time` (default `5.0`).
  - `--save <file.gif|file.mp4>`: Export an animation with `--frames` (default `240`) and `--fps` (default `30`).
  - Run with no flags to open an interactive 3D animation window.
- **Dependencies:** `numpy`, `matplotlib` (plus `pillow` for `.gif` or `ffmpeg` for `.mp4` export).

---

### 4. [`vihicule_game.py`](vihicule_game.py)
A 3D neon endless-runner / lane-dodging car game (**Neon Racer 3D**) built with **Pygame** and **PyOpenGL**.

- **Gameplay & Mechanics:**
  - Renders a 3D perspective highway lined with scrolling dashed lane markers and procedurally resized neon pink and blue buildings.
  - Player controls a neon blue vehicle across 3 lanes (`x = -6, 0, 6`) while dodging oncoming neon red traffic cars.
  - Awards `+10` points per overtaken car (displayed in the window title along with speed) and increases game speed by `10` every `100` points.
  - Ends upon collision and prints the final score to the console.
- **Controls:**
  - `Left` / `Right` arrow keys to switch lanes smoothly.
- **Dependencies:** `pygame`, `PyOpenGL`.

## Running the Scripts

```bash
python brick_breacker.py
python Bubble_sort.py
python majorana4d.py
python vihicule_game.py
```
