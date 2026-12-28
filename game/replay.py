"""Replay the courtyard controls, wall traversal and routes to the island."""

import argparse
import json
from math import isclose
from pathlib import Path
import subprocess
import tempfile

import check_course

GAME = Path(__file__).resolve().parent

# Each route starts at spawn. R between routes must restore every gameplay column.
ROUTES = {
    "speed": "30 up\n30 up shift",
    "orbit": "45 e\n30 up shift\n15 q\n1 c",
    "jump": "1 space\n11\n1 space\n35",
    "ledge": "25 right shift\n80 up shift\n1 up space\n71\n1",
    "stairs": "200 up shift",
    "ramp": "80 right shift\n200 up shift",
    **check_course.ROUTES,
}


def ticks(script):
    return sum(int(line.split()[0]) for line in script.splitlines())


def play(command, seed, routes=ROUTES):
    script = "1\n" + "".join(route + "\n1 r\n" for route in routes.values())
    with tempfile.TemporaryDirectory() as folder:
        keys = Path(folder) / "courtyard.txt"
        keys.write_text(script, encoding="utf-8")
        result = subprocess.run(
            [*command, "--seed", str(seed), "--inputs", str(keys),
             "--ticks", str(ticks(script)), "--every", "1", "--json"],
            check=True, stdout=subprocess.PIPE, text=True,
        )
    frames = []
    for tick, line in enumerate(result.stdout.splitlines(), 1):
        event = json.loads(line)
        assert event["event"] == "state", event
        state = event["state"]
        assert event["tick"] == state["tick"] == tick, event
        assert state.pop("seed") == seed
        frames.append(state)
    assert len(frames) == ticks(script), len(frames)
    return frames


def contacts(path):
    # The event history spans several ticks. Count only newly emitted sounds.
    return [(s, kind, source) for s in path for tick, source, kind, *_ in s["events"]
            if tick == s["tick"] and kind >= 128]


def check_contacts(routes, seed):
    step, jump, land, grip, pull = range(128, 133)
    flight = [(s["air"], kind) for s, kind, _ in contacts(routes["jump"])]
    assert flight == [(1, jump), (0, land)], (seed, "jump", flight)
    climb = [(s["climb"], kind) for s, kind, _ in contacts(routes["ledge"]) if s["climb"]]
    assert climb == [(10, grip), (18, pull), (36, step), (62, step)], (seed, "ledge", climb)

    for name in ("speed", "stairs", "ramp"):
        path = routes[name]
        # A strike at each half cycle, alternating shoes. Pushing against a wall is silent.
        expected = [(b["tick"], step, int(2 * b["phase"]) % 4) for a, b in zip(path, path[1:])
                    if b["pace"] > 0.24 and int(2 * b["phase"]) > int(2 * a["phase"])]
        heard = [(s["tick"], kind, (shoe - 1) % 4) for s, kind, shoe in contacts(path)]
        assert expected and heard == expected, (seed, name, heard, expected)


def check(frames, seed):
    spawn = frames[0]
    assert spawn["run"] == 0 and spawn["x"] == spawn["y"] == spawn["z"] == 0
    routes = {}
    start = 1
    for run, (name, route) in enumerate(ROUTES.items(), 1):
        end = start + ticks(route)
        routes[name] = frames[start:end]
        assert frames[end] == dict(spawn, tick=end + 1, run=run), (name, frames[end])
        start = end + 1
    check_contacts(routes, seed)

    walk, sprint = routes["speed"][29], routes["speed"][-1]
    assert isclose(walk["pace"], 1.35, abs_tol=0.01), walk
    assert isclose(sprint["pace"], 3.6, abs_tol=0.01), sprint
    assert walk["z"] - sprint["z"] > 2 * abs(walk["z"]) > 1
    assert 0 < walk["phase"] < sprint["phase"]
    # Check metres per full animation cycle at steady speed.
    for i, stride in ((29, 1.35), (59, 2.4)):
        a, b = routes["speed"][i - 10], routes["speed"][i]
        assert isclose(a["z"] - b["z"], stride * (b["phase"] - a["phase"]), abs_tol=1e-6), (seed, i)

    # Turn a quarter circle. Forward now travels east. C faces the runner's heading.
    orbit = routes["orbit"]
    assert orbit[44]["turn"] == 90 and orbit[44]["yaw"] == 180
    assert orbit[74]["x"] > 1.5 and abs(orbit[74]["z"]) < 0.01, orbit[74]
    assert orbit[-2]["turn"] == 60 and orbit[-1]["turn"] == orbit[-1]["yaw"] == 90

    # A second press in flight must leave the original jump intact.
    jump = routes["jump"]
    assert jump[23]["air"] == 24 and isclose(jump[23]["y"], 1.15, abs_tol=0.001)
    assert jump[-1]["landing"] and jump[-1]["air"] == jump[-1]["y"] == 0

    ledge = routes["ledge"]
    wall = ledge[104]
    assert wall["y"] == 0 and -3.58 < wall["z"] < -3.50 and wall["vz"] == 0, wall
    pull = ledge[105:177]
    assert all(s["climb"] == i and not s["air"] for i, s in enumerate(pull, 1))
    assert 0 < pull[35]["y"] < 0.72
    top = ledge[-1]
    assert not top["climb"] and top["y"] == 0.72 and -4.2 < top["z"] < -4.1, top

    stairs, ramp = routes["stairs"], routes["ramp"]
    assert [stairs[i]["y"] for i in (134, 144, 154)] == [0.26, 0.52, 0.78]
    assert ramp[199]["x"] > 4 and 0.3 < ramp[199]["y"] < 0.4, ramp[199]
    for path in (stairs, ramp):
        assert all(not s["air"] and not s["climb"] for s in path)
        edge = path[-1]
        assert edge["y"] == 0.78 and isclose(edge["z"], -10.67, abs_tol=0.001), edge
        assert edge["z"] == path[-10]["z"] and edge["vz"] == 0

    check_course.check(routes, contacts, seed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--omnigei", default="omnigei")
    parser.add_argument("--quick", type=Path)
    parser.add_argument("--game", type=Path, default=GAME,
                        help="check a built or installed copy of the starter")
    parser.add_argument("--print-inputs", choices=ROUTES,
                        help="print one route from spawn for omnigei run --inputs and exit")
    args = parser.parse_args()
    if args.print_inputs:
        print(ROUTES[args.print_inputs])
        return
    command = [args.omnigei, "run", str(args.game)]
    if args.quick:
        command.extend(["--quick", str(args.quick)])
    for seed in (17, 53):
        try:
            trial = play(command, seed)
            check(trial, seed)
        except (AssertionError, subprocess.CalledProcessError) as error:
            raise AssertionError(f"Default 3D failed at seed {seed}") from error
        if seed == 17:
            frames = trial
        else:
            for first, other in zip(frames, trial):
                assert first == other, ("seeds 17 and 53", first, other)
    print(f"Default 3D passed all {len(frames)} ticks at seeds 17 and 53.")


if __name__ == "__main__":
    main()
