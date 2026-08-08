# Projectile Motion Simulator

Projectile Motion Simulator is an educational Python application for exploring projectile motion with analytical formulas, graphical plots, multiple-angle comparisons, animation, wind, and linear air resistance.

## 1. Objectives

- Learn the fundamentals of projectile motion.
- Practice collecting and validating numerical input.
- Use NumPy for numerical arrays and simulation data.
- Use Matplotlib for plots and animation.
- Compare analytical and numerical projectile models.

## 2. Interfaces

The project provides two interfaces:

### Tkinter GUI

Run:

```bash
python gui.py
```

The GUI contains four separate tabs:

1. **Basic Simulation**
2. **Compare Angles**
3. **Animation**
4. **Wind & Air Resistance**

### Command-line interface

Run:

```bash
python main.py
```

The CLI remains available as a lightweight fallback interface.

## 3. Basic Simulation

The basic mode models an object launched and landing at the same height without wind or air resistance.

### Inputs

| Input | Symbol | Unit | Default |
|---|---:|---:|---:|
| Initial speed | `v0` | m/s | 20 |
| Launch angle | `theta` | degrees | 45 |
| Gravitational acceleration | `g` | m/s² | 9.81 |

### Outputs

- Maximum height
- Horizontal range
- Total flight time
- Time to peak
- Horizontal velocity component
- Vertical velocity component
- Trajectory plot

## 4. Analytical Equations

The launch angle is converted from degrees to radians:

```text
theta_rad = theta × π / 180
```

Initial velocity components:

```text
vx = v0 × cos(theta_rad)
vy = v0 × sin(theta_rad)
```

Total flight time:

```text
T = 2 × v0 × sin(theta_rad) / g
```

Maximum height:

```text
H = (v0² × sin²(theta_rad)) / (2 × g)
```

Horizontal range:

```text
R = (v0² × sin(2 × theta_rad)) / g
```

Time to peak:

```text
T_peak = v0 × sin(theta_rad) / g
```

Position at time `t`:

```text
x(t) = vx × t
y(t) = vy × t - 0.5 × g × t²
```

## 5. Compare Angles

The Compare Angles tab accepts a comma-separated list such as:

```text
15, 30, 45, 60, 75
```

It calculates an analytical trajectory for every angle, draws all trajectories on one graph, and displays a table containing maximum height, range, and flight time for each angle.

## 6. Animation

The Animation tab uses the analytical same-height model and displays a moving projectile marker with a growing trajectory trail.

Controls:

- Start Animation
- Stop
- Reset

## 7. Wind and Air Resistance

The Wind & Air Resistance tab uses a numerical Euler integration model instead of the closed-form equations.

### Additional inputs

| Input | Unit | Meaning |
|---|---:|---|
| Wind speed | m/s | Positive values push the object in the positive horizontal direction; negative values push it in the opposite direction. |
| Drag coefficient | 1/s | A non-negative linear air-resistance coefficient. |

The model uses:

```text
ax = -k × (vx - wind_speed)
ay = -g - k × vy
```

where `k` is the drag coefficient. The solver advances the state using Euler's method until the projectile reaches the ground, then interpolates the final ground-crossing point so the last height is zero.

## 8. Plot Features

- Distance and height axis labels with units
- Graph title and grid
- Analytical peak marker for analytical modes
- Sampled peak marker for numerical wind/drag mode
- Multiple trajectory lines in Compare Angles
- PNG export through the GUI Save Plot buttons

## 9. Validation Rules

- Initial speed must be finite and greater than zero.
- Launch angle must be finite and between 0 and 90 degrees inclusive.
- Gravitational acceleration must be finite and greater than zero.
- Wind speed must be finite.
- Drag coefficient must be finite and non-negative.
- Numerical time step and maximum simulation time must be finite and greater than zero.
- Text fields must contain valid numbers unless the field has a documented default.

## 10. Project Structure

```text
projectile-motion-simulator/
├── main.py             # English command-line interface
├── gui.py              # Four-tab Tkinter interface
├── projectile.py       # Analytical formulas and numerical solver
├── plot.py             # Matplotlib plots and comparison plots
├── requirements.txt    # NumPy, Matplotlib, and pytest
├── tests/              # Automated tests
└── PROJECT_SPEC.md     # English project specification
```

## 11. Installation

Install the dependencies with:

```bash
pip install -r requirements.txt
```

## 12. Scope and Non-goals

The current project does not include elevated launch height, 3D motion, persistence, networking, or a GUI framework beyond Tkinter. The wind and air-resistance model is intentionally simplified for educational use and is not a high-fidelity aerodynamic model.

## 13. Success Criteria

The project is successful when:

- The GUI clearly separates the four simulation modes.
- All visible application text is in English.
- Basic calculations match the analytical equations.
- Multiple angles can be compared on one graph.
- The projectile can be animated.
- Wind and linear air resistance produce a numerical trajectory.
- Plots can be saved as PNG files.
- Invalid input produces a clear error instead of crashing.
- The CLI continues to run independently.
- The complete test suite passes.

## 14. Planet Presets

The GUI provides Earth, Moon, and Mars presets. Earth is selected by default.
Selecting a preset updates only the gravity field:

| Preset | Gravity |
|---|---:|
| Earth | 9.81 m/s² |
| Moon | 1.62 m/s² |
| Mars | 3.71 m/s² |

Wind speed and drag coefficient remain user-controlled.

## 15. Help / About

The Help / About tab contains English instructions for every mode, input units,
analytical equations, numerical-model assumptions, and project information.

## 16. README and Windows Executable

The project includes an English `README.md` with installation, usage, testing,
and packaging instructions. A Windows executable can be built with:

```powershell
powershell -ExecutionPolicy Bypass -File build_windows.ps1
```

The resulting file is `dist/ProjectileMotionSimulator.exe`.
