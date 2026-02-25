# PP Trainer v2.0 -- Consolidated Edition

Professional psychological reaction testing trainer built with Python/Tkinter.

## Overview

PP Trainer tests three core human-computer interaction laws through interactive experiments:

| Module | Description | Formula |
|--------|------------|---------|
| **Reaction Test** | Measures simple and complex reaction times | `T0 = a + b * I` |
| **Fitts' Law** | Tests distance/size effect on pointing time | `t = a + b * log2(S/D+1)` |
| **Hick's Law** | Tests choice count effect on decision time | `t = a + b * log2(n+1)` |

## Running

```bash
python pp_trainer.py
```

The consolidated file `pp_trainer.py` contains all modules in a single file -- no separate imports needed.

### Requirements

- Python 3.8+
- tkinter (bundled with most Python installations)
- openpyxl (optional, for Excel export)

```bash
pip install openpyxl
```

## Architecture

The application uses a single-window navigator pattern. All screens (Main Menu, Reaction Test, Fitts' Law, Hick's Law, Results) are rendered inside one Tk root window. Switching between screens destroys the previous frame and builds the next one.

### Visual Design

- Dark theme with cyan/purple/orange accent colors
- Animated particle backgrounds on the main menu
- Gradient fills and glow effects on titles
- Smooth progress bars with percentage display
- Hover effects on all interactive elements
- Consistent card-based layout across all screens

## Result Files

Test results are saved as newline-delimited JSON:

- `results_reaction.json` -- Reaction test results
- `results_fitts.json` -- Fitts' law results
- `results_hick.json` -- Hick's law results

## Legacy Files

The original multi-file version is preserved for reference:

- `main.py` / `main_enhanced.py` -- Original entry points
- `module_reaction.py` / `module_reaction_enhanced.py` -- Original reaction modules
- `module_fitts.py` -- Original Fitts module
- `module_hick.py` -- Original Hick module
- `results_analyzer.py` -- Original results viewer
- `visual_effects.py` -- Original visual effects utilities
