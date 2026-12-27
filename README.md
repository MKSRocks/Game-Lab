# MKS Game Lab

[**Open the browser arcade**](https://mksrocks.github.io/Game-Lab/) · [The Last Crossing](https://mksrocks.github.io/Game-Lab/crossing.html) · [Ember Vault](https://mksrocks.github.io/Game-Lab/vault.html) · [Neon Relay](https://mksrocks.github.io/Game-Lab/relay.html) · [Orbit Switch](https://mksrocks.github.io/Game-Lab/orbit.html)

### Ember Vault · pathfinding replay

<img src="route.gif" width="280" alt="Solver collecting three crystals and reaching the gate">

Seed 1 takes 182 moves with this strategy. Each move uses breadth-first search to find the nearest crystal, then the exit. This minimizes the distance to the next target, though another pickup order may shorten the whole trip. Run `python replay.py` with Node.js and Pillow installed to regenerate the animation from [the game logic](maze.js).

[![Regression checks](https://github.com/MKSRocks/Game-Lab/actions/workflows/checks.yml/badge.svg)](https://github.com/MKSRocks/Game-Lab/actions/workflows/checks.yml)

**Can a translated line break a game?** A translator replaces a key count with a fixed sentence. It reads naturally, but the player can no longer tell whether to find one key or ten. The first example below catches that regression before import.

## Japanese to English localization QA

Run from this directory with Python 3.10+ and no external packages.

~~~sh
python locqa.py clean.csv
python locqa.py broken.csv --json
python -m unittest -v
~~~

| Fixture line | Finding | What to fix |
|---|---|---|
| 2 | TOKEN | Restore the missing {count} placeholder |
| 3 | TAG | Close the bold tag |
| 4 | WIDTH | Fit Last train into eight cells or widen its label |
| 5 | KEY and KANA | Assign a unique ID and review the untranslated station label |

Use UTF-8 CSV with id,ja,en,limit in that order. Quote multiline dialogue. Exit codes are 0 for clean data, 1 for review findings and 2 for input errors. Width estimates count wide characters twice and combining marks zero. Font metrics, intentional kana, translation quality and complex message syntax still need human review.

## Gameplay engineering

| Source | Design decision | How to verify |
|---|---|---|
| [SentinelController.cpp](SentinelController.cpp) | Unreal guard checks sight four times a second. It returns home when it loses the player and limits strikes to one per 1.5 seconds. | Compiled with Unreal 5.9 on Windows. Add both Sentinel files to a C++ module with AIModule, GameplayTasks and NavigationSystem. Assign a Blueprint subclass to an AI character on a navmesh. Implement Strike and test cover, range and cooldown against player zero. |
| [Loadout.cs](Loadout.cs) | Gear assets define slots. Each actor owns a separate inventory and raises a change event after successful mutations. | Compiled against Unity 6 assemblies. Add Gear.cs and Loadout.cs to Assets. Create two weapons via Create > MKS > Gear. Collect and equip both in sequence. Only the second contributes power. Remove it and verify zero. |
| [pool.cpp](pool.cpp) | Fixed capacity storage uses generation numbers to reject handles after slot reuse. | Run g++ -std=c++17 pool.cpp -o pool then ./pool with assertions enabled. Exercises capacity, double release and 100,000 reuse cycles. |
| [test_arena.py](test_arena.py) | Two UDP clients submit steps. The server owns positions and rejects repeated sequences, blocked moves and impossible steps. | Included in unittest. Uses loopback only. Demonstrates snapshot agreement under local delivery. No internet transport or packet loss recovery. |

Engine samples are isolated components. Editor playtests are pending. The portable suite covers Python and C++ only.
