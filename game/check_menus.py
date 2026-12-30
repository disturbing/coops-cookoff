"""Plays every route of the yard with the game's own files and with each menu. Every tick has to be the same.

    python3 -B check_menus.py [OMNIGEI] [MENU ...]
"""
import json
from pathlib import Path
import subprocess
import sys

import replay

GAME = Path(__file__).resolve().parent
MENUS = ("cookoff:yard_workshop", "cookoff:yard_people", "cookoff:yard_neon", "cookoff:yard_picture_book", "cookoff:night_ferry", "tomas")


def played(omnigei, seed):
    """The state after each tick. Notes of the quick build are no ticks."""
    keep = ["sh", "-c", '"$@" | grep -v "^{.event.:.note."', "sh"]
    return replay.play([*keep, omnigei, "run", str(GAME)], seed)


def main(omnigei="omnigei", *menus):
    now = json.loads((GAME / "omnigei.json").read_text()).get("menu", "none")
    try:
        first = {}
        for menu in ("none", *(menus or MENUS)):
            subprocess.run([omnigei, "order", "use", menu], cwd=GAME, check=True, stdout=subprocess.DEVNULL)
            for seed in (17, 53):
                states = played(omnigei, seed)
                replay.check(states, seed)
                own = first.setdefault(seed, states)
                apart = next((i for i, (a, b) in enumerate(zip(own, states), 1) if a != b), None)
                if apart or len(own) != len(states):
                    sys.exit(f"{menu}, seed {seed}: another game from tick {apart}")
                print(f"{menu}, seed {seed}: {len(states)} ticks, all the same", flush=True)
    finally:
        subprocess.run([omnigei, "order", "use", now], cwd=GAME, check=True, stdout=subprocess.DEVNULL)


main(*sys.argv[1:])
