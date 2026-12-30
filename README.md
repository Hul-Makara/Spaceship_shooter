# Simple Star Shooter

A beginner-friendly, six-stage space shooter built with Python and Pygame. Pilot your ship, blast through waves of enemies, collect temporary power-ups, and take on the mothership in the final stage.

## Features

- Six stages with changing enemy speed, firing patterns, and movement.
- A final mothership boss with a health bar and a more aggressive half-health phase.
- Shield and Double Shot power-ups dropped by defeated enemies.
- A scrolling starfield, score display, lives, and in-game menus.
- Pixel-art player and enemy sprites included in the repository.

## Requirements

- Python 3
- Pygame

Install Pygame with:

```bash
python -m pip install pygame
```

## Run the game

From the project directory, run:

```bash
python simple_star_shooter.py
```

## Controls

| Key | Action |
| --- | --- |
| Left / Right Arrow or A / D | Move the ship |
| Space | Fire |
| Enter | Start, continue to the next stage, or return to the menu after a game |
| Esc | Return to the menu; quit when on the menu |

## Gameplay

Start from the menu and clear each stage by defeating its required number of enemies. Enemy ships descend toward the player and may fire back; later stages add faster or zigzagging enemies. Collect falling power-ups by flying into them:

- **S - Shield:** absorbs one hit.
- **D - Double Shot:** fires two bullets at once.

The final stage pits you against the mothership. Defeat it to win. You begin with five lives; avoid enemy ships and projectiles to keep them.

## Project layout

| File or directory | Purpose |
| --- | --- |
| `simple_star_shooter.py` | Main game loop, menus, collisions, and HUD |
| `settings.py` | Window settings, colors, starting lives, and stage configuration |
| `player.py` | Player ship, movement, shooting, and power-up timers |
| `enemies.py` | Enemy ships and the mothership boss |
| `bullet.py` | Projectile behavior and drawing |
| `powerup.py` | Falling power-up behavior and drawing |
| `Image/Allies.png` | Player ship sprite |
| `Image/Enemies.png` | Enemy and boss sprite |

To adjust the game's window, lives, or stage difficulty, edit the corresponding values in `settings.py`.
