# Projectile Motion Simulator

An educational Python application for exploring projectile motion through a graphical interface and a command-line fallback.

## Features

- Analytical projectile calculations
- Earth, Moon, and Mars gravity presets
- Compare multiple launch angles
- Live projectile animation
- Wind and linear air-resistance simulation
- Maximum height, range, flight time, time to peak, and velocity components
- PNG plot export
- English Help / About tab
- Windows executable build script

## GUI Modes

Run the desktop application:

```bash
python gui.py
```

### Basic Simulation

Uses the analytical same-height model. Enter speed, angle, and gravity, then press **Run Simulation**.

### Compare Angles

Enter a comma-separated list such as `15, 30, 45, 60, 75` to compare several analytical trajectories in one graph and table.

### Animation

Press **Start Animation** to see a moving projectile marker and trail. Use **Stop** to stop it and **Reset** to clear the tab.

### Wind & Air Resistance

Uses a numerical Euler model with:

- Wind speed in `m/s`;
- A non-negative linear drag coefficient in `1/s`.

The drag model is intentionally simplified for educational use.

### Help / About

Provides English usage instructions, equations, units, assumptions, and project information inside the application.

## Presets

Earth is selected by default. Presets update gravity only:

| Preset | Gravity |
|---|---:|
| Earth | 9.81 m/s² |
| Moon | 1.62 m/s² |
| Mars | 3.71 m/s² |

Wind speed and drag remain user-controlled.

## Command-line Interface

The original CLI remains available:

```bash
python main.py
```

## Installation

Install runtime dependencies:

```bash
python -m pip install -r requirements.txt
```

Runtime dependencies are NumPy, Matplotlib, and pytest.

## Testing

Run the complete test suite:

```bash
python -m pytest -q
```

The tests cover analytical equations, numerical wind/drag behavior, comparison plots, GUI modes, presets, Help / About content, animation lifecycle, and reset behavior.

## Build a Windows Executable

The build process uses PyInstaller as a build-only dependency. Install it with:

```powershell
python -m pip install -r requirements-build.txt
```

Then run:

```powershell
powershell -ExecutionPolicy Bypass -File build_windows.ps1
```

The executable will be created at:

```text
dist/ProjectileMotionSimulator.exe
```

The executable starts the Tkinter GUI and does not open a console window.

## Project Structure

```text
├── gui.py                  # Tkinter GUI and four simulation modes
├── main.py                 # Command-line interface
├── projectile.py           # Analytical formulas and numerical solver
├── plot.py                 # Matplotlib plots and comparison plots
├── presets.py              # Earth, Moon, and Mars presets
├── PROJECT_SPEC.md         # Full English project specification
├── requirements.txt        # Runtime dependencies
├── requirements-build.txt  # PyInstaller build dependency
├── build_windows.ps1       # Windows executable build script
└── tests/                  # Automated tests
```

## Assumptions

- Basic, comparison, and animation modes launch and land at the same height.
- Wind and air resistance use a simplified linear-drag numerical model.
- This project is for educational simulation, not high-fidelity aerodynamic prediction.
