"""Additional controls and assertions for replay.py, all starting from spawn."""

from math import isclose


# Sprint into the near face of the centre block with the hands 50 cm away.
# Let go of Space until the runner reaches the launch platform.
APPROACH = "25 right shift\n61 up shift\n1 up shift space\n213 up shift"
# Surface of still water relative to the starter pavement.
SEA = -2.42
ROUTES = {
    "turn_right": "32 up shift\n36 right shift\n90",
    "turn_left": "32 up shift\n36 left shift\n90",
    "slipway": APPROACH + "\n132 up shift\n28 right\n12\n220 down shift\n54 left shift\n120 down shift",
    "island": APPROACH + "\n1 up shift space\n64 up\n50 up space\n72 up\n360 up shift",
    "dive": APPROACH + "\n72 up shift\n90\n60 p\n90 space\n60 right-mouse\n90 space",
    "return": APPROACH + "\n120 down shift",
    "wall": "130 down shift\n1 down space\n82\n100 right\n1 right space\n64 right",
    "west": "50 left shift\n35 up shift\n1 up shift space\n200 up shift",
}


def vault(path, contacts):
    poses = [s for s in path if s["vault"]]
    assert [s["vault"] for s in poses] == list(range(1, 47))
    assert all(not s["climb"] and not s["air"] for s in poses)
    assert all(a["z"] > b["z"] for a, b in zip(poses, poses[1:]))
    assert isclose(poses[22]["y"], .90, abs_tol=.001)
    assert poses[-1]["y"] == 0 and poses[-1]["vz"] < -3
    hits = [(s["vault"], kind) for s, kind, _ in contacts(poses)]
    assert hits == [(1, 129), (17, 131), (25, 132), (46, 130)], hits


def crossing(path, contacts):
    # A crossing changes the controller region exactly once per pass.
    through = next((i for i, s in enumerate(path) if s["ocean"]), None)
    assert through and path[through]["gate"] == 36, "Missed the gate"
    approach = path[through-1]
    assert abs(approach["x"] - 1.85) <= 1.52 and approach["z"] < -12
    assert all(s["ocean"] for s in path[through:])
    assert [s["gate"] for s in path if s["gate"]] == list(range(36, 0, -1))
    assert [s["splash"] for s in path if s["splash"]] == list(range(36, 0, -1))
    events = contacts(path)
    assert [s["gate"] for s, kind, _ in events if kind == 134] == [36]
    assert [s["splash"] for s, kind, _ in events if kind == 133] == [36]
    assert not any(s["wet"] and kind == 128 for s, kind, _ in events)
    assert all(not s["wet"] or s["ocean"] for s in path)


def mantle(low, high, seed):
    # Once the palms plant, a taller ledge must leave exactly the same
    # hand and shoe contacts relative to its lip as the reference block.
    block = [s for s in low if s["climb"]]
    wall = [s for s in high if s["climb"]]
    assert len(block) == 72 and len(wall) == 63
    assert isclose(wall[-1]["y"], 1.34) and isclose(block[-1]["y"], .72)
    assert all(a["y"] <= b["y"] for a, b in zip(wall, wall[1:]))
    for tick, (a, b) in enumerate(zip(block[9:], wall), 10):
        if tick >= 10:
            dy = (b["y"] - 1.34) - (a["y"] - .72)
            dz = (b["z"] - b["edge_z"]) + (a["z"] - a["edge_z"])
            assert abs(dy) < .001 and abs(dz) < .001, (seed, "mantle", tick, dy, dz)


def check(routes, contacts, seed):
    # Standing outside the opening, even high up on a wall, stays in the yard.
    for name, path in routes.items():
        if name not in ("dive", "island", "return", "slipway"):
            assert all(not (s["ocean"] or s["wet"] or s["gate"]) for s in path), (seed, name)
    # Check the transfer on both sides, including simultaneous steering
    # and braking. Course completion alone misses a cancelled lean.
    for name, sign in (("turn_left", 1), ("turn_right", -1)):
        path = routes[name]
        cut = path[32:68]
        assert all(s["pace"] > 0 and not s["air"] for s in cut), (seed, name)
        assert any(sign*s["bank"] > .3 and s["drive"] < -.2 for s in cut), (seed, name)
        assert isclose(cut[-1]["vx"], -sign*3.6, abs_tol=.001), (seed, name)
        assert abs(cut[-1]["vz"]) < .001, (seed, name)
        assert all(abs(b["yaw"] - a["yaw"]) <= 12.001 for a,b in zip(path, path[1:])), (seed, name)
        assert all(abs(path[-1][k]) < .001 for k in ("pace", "bank", "drive")), (seed, name)
    wall = routes["wall"]
    assert [s["reach"] for s in wall if s["reach"]] == list(range(1, 21))
    assert [s["climb"] for s in wall if s["climb"]] == list(range(10, 73))
    mantle(routes["ledge"], wall, seed)
    steps = [s for s in wall if s["balance"]]
    assert len(steps) >= 90 and steps[-1]["x"] - steps[0]["x"] > 1.5
    assert all(s["z"] >= 6 and isclose(s["y"], 1.34) for s in steps)
    assert max(s["y"] for s in wall) > 2.4 and wall[-1]["balance"]
    # The balance jump and the pier walk-off below share the descent
    # clock. Only a real jump is above its takeoff plane at tick 25.
    apex = next(s for s in wall if s["air"] == 25)
    assert isclose(apex["take_y"], 1.34) and apex["y"] > apex["take_y"] + 1.1

    west = routes["west"]
    vault(west, contacts)
    assert west[-1]["z"] == -10.67 and west[-1]["x"] < -1.85
    for name in ("dive", "island"):
        vault(routes[name], contacts)
        crossing(routes[name], contacts)

    # The same state coordinates, speed and camera height carry through the
    # arch on both sides. No discrete transfer to a second scene.
    for name in ("dive", "island", "return", "slipway"):
        pairs = [(a,b) for a,b in zip(routes[name],routes[name][1:]) if a["ocean"] != b["ocean"]]
        assert len(pairs) == (2 if name in ("return", "slipway") else 1), (seed, name)
        for a,b in pairs:
            assert (a["z"]+12.2)*(b["z"]+12.2) <= 0, (seed, name, a["z"], b["z"])
            assert abs(a["z"]-b["z"]) <= .061 and abs(a["x"]-b["x"]) <= .061
            assert isclose(a["y"], .78) and isclose(b["y"], .78)
            assert abs(a["eye"]-b["eye"]) < .005
    # Walk off, swim to the open toe of the ramp and come all the way back.
    slip = routes["slipway"]
    last = max(i for i,s in enumerate(slip) if s["wet"])
    assert slip[last]["z"] < -25.0
    ramp = [s for s in slip[last+1:] if 4.25 < s["x"] < 6.65 and s["z"] < -14.5]
    assert len(ramp) > 160 and ramp[-1]["y"] - ramp[0]["y"] > 3.7
    assert all(abs(s["y"] - (.78 + .36 * (s["z"]+14.5))) < .001 for s in ramp)
    assert all(not s["landfall"] for s in slip)
    assert not slip[-1]["ocean"] and slip[-1]["z"] > -11.0

    # Turn around on the platform and pass back through the arch.
    back = routes["return"]
    assert [s["ocean"] for s in back if s["gate"] == 36] == [1, 0]
    assert not any(s["wet"] or s["landfall"] for s in back)
    assert all(s["pull"] == 0 for s in back), (seed, "dry return")
    assert not back[-1]["ocean"] and back[-1]["z"] > -11

    # Dropping off the platform also permits submerging and resurfacing.
    # Exercise each control independently and reset from the water.
    dive = routes["dive"]
    assert all(not s["plunge"] for s in dive)
    edge = next(i for i, s in enumerate(dive) if s["air"])
    drop = dive[edge]
    assert drop["air"] == 25 and drop["pace"] > 3.5 and drop["y"] < drop["take_y"]
    assert isclose(drop["take_y"], dive[edge-1]["y"]) and isclose(drop["take_y"], SEA + 3.2)
    assert all(s["wet"] and not s["landfall"] for s in dive[-301:])
    for segment in (dive[-300:-150], dive[-150:]):
        assert segment[59]["depth"] > 1.5 and segment[59]["y"] < SEA - 2.0
        assert segment[-1]["depth"] < .1 and segment[-1]["y"] > SEA - 1.3

    path = routes["island"]
    # Moving the distant skyline is an effect of entering the water.
    entry = next(i for i, s in enumerate(path) if s["wet"])
    assert all(s["pull"] == 0 for s in path[:entry]), (seed, "dry pier")
    assert any(.1 < s["pull"] < .9 for s in path), (seed, "approach skipped")
    assert all(0 <= a["pull"] <= b["pull"] <= 1 for a, b in zip(path, path[1:])), seed
    assert all(s["pull"] == 1 for s in path if s["z"] <= -48), (seed, "shore")
    flight = [s for s in path if s["plunge"]]
    assert [s["plunge"] for s in flight] == list(range(1, 65))
    assert [s["plunge"] for s in flight if s["splash"] == 36] == [49]
    assert max(s["y"] for s in flight) > SEA + 3.2 and flight[-1]["depth"] > 1
    assert not flight[0]["wet"] and flight[-1]["wet"]
    strikes = [s for s, kind, _ in contacts(path) if kind == 135]
    assert strikes and all(s["wet"] and s["depth"] < .42 for s in strikes)

    # The fast stroke must carry the player across open water. Reaching the
    # island means regaining grounded locomotion on the generated shore.
    wet = [s for s in path if s["wet"]]
    assert wet[0]["z"] - wet[-1]["z"] > 30
    # Check steady normal and boosted strokes, excluding the initial dive.
    free = [s for s in wet if not s["plunge"] and s["depth"] < .1]
    assert any(7 < -s["vz"] < 8 for s in free)
    assert max(-s["vz"] for s in free) > 11
    assert wet[-1]["tick"] - wet[0]["tick"] < 6 * 60
    assert all(abs(a["z"] - b["z"]) < .5 for a, b in zip(wet, wet[1:]))
    beach = path[-1]
    assert beach["landfall"] and not beach["wet"] and not beach["air"]
    assert beach["z"] < -65 and beach["y"] > SEA
