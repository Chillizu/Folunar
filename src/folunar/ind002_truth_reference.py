"""Independent IND-002 seed/truth/model replay; does not import evaluator or S3."""
from __future__ import annotations

import hashlib
import hmac
import json
import math
from pathlib import Path
import random
import statistics
import struct


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def matrix(angle: float) -> tuple[float, float, float, float]:
    return (math.cos(angle), -math.sin(angle), math.sin(angle), math.cos(angle))


def observation(sample: str, cue: tuple[float, float], angle: float) -> dict:
    return {"sample_id": sample, "context_name": "shared", "context_token": "shared-context",
            "cue": [cue[0], cue[1]], "features": [math.cos(angle), math.sin(angle)],
            "options": ["--left", "--right"], "surface_token": "surface-" + sample}


def sequence(seed: int, salt: int, n: int) -> list[dict]:
    rng = random.Random(seed ^ salt)
    return [observation(f"obs-{rng.getrandbits(128):032x}",
                        (1., 0.) if i % 2 == 0 else (0., 1.), rng.random() * math.tau)
            for i in range(n)]


def probes(seed: int, shift: float) -> list[dict]:
    cue = (1 / math.sqrt(2), 1 / math.sqrt(2))
    return [observation("obs-" + hashlib.sha256(f"{seed}:probe:{shift}:{i}".encode()).hexdigest()[:32],
                        cue, math.tau * (i + shift) / 64) for i in range(64)]


def observation_hash(obs: dict) -> str:
    c, x = obs["cue"], obs["features"]
    payload = (f"{obs['sample_id']}|{obs['context_name']}|{obs['context_token']}|"
               f"{c[0]:.12f}|{c[1]:.12f}|{x[0]:.12f}|{x[1]:.12f}|"
               f"{obs['options'][0]}|{obs['options'][1]}|{obs['surface_token']}")
    return "sha256:" + hashlib.sha256(payload.encode()).hexdigest()


def hidden(matrix_: tuple, obs: dict) -> int:
    c0, c1 = obs["cue"]
    x0, x1 = obs["features"]
    w00, w01, w10, w11 = matrix_
    score = c0 * (w00*x0 + w01*x1) + c1 * (w10*x0 + w11*x1)
    return int(score >= 0)


class Model:
    def __init__(self, payload: str | None = None) -> None:
        if payload is None:
            self.weights = [0., 0., 0., 0.]
            self.count = 0
        else:
            if len(bytes.fromhex(payload)) != 40:
                raise AssertionError("wrong state byte count")
            *w, count = struct.unpack("!4dQ", bytes.fromhex(payload))
            self.weights = w
            self.count = count

    def dump(self) -> str:
        return struct.pack("!4dQ", *self.weights, self.count).hex()

    def action(self, obs: dict) -> int:
        c0, c1 = obs["cue"]
        x0, x1 = obs["features"]
        w00, w01, w10, w11 = self.weights
        value = c0 * (w00*x0 + w01*x1) + c1 * (w10*x0 + w11*x1)
        if value == 0.0:
            fallback = (f"{obs['sample_id']}|{obs['context_token']}|"
                        f"{obs['options'][0]}|{obs['options'][1]}|{obs['surface_token']}")
            return hashlib.sha256(fallback.encode()).digest()[0] & 1
        return int(value >= 0)

    def learn(self, obs: dict, truth: int) -> None:
        c0, c1 = obs["cue"]
        x0, x1 = obs["features"]
        sign = 1.0 if truth == 1 else -1.0
        if self.action(obs) != truth:
            w00, w01, w10, w11 = self.weights
            addressed0 = c0*w00 + c1*w10
            addressed1 = c0*w01 + c1*w11
            self.weights[0] -= .5*c0*addressed0
            self.weights[1] -= .5*c0*addressed1
            self.weights[2] -= .5*c1*addressed0
            self.weights[3] -= .5*c1*addressed1
        self.weights[0] += sign*c0*x0
        self.weights[1] += sign*c0*x1
        self.weights[2] += sign*c1*x0
        self.weights[3] += sign*c1*x1
        self.count += 1


def train(model: Model, observations: list[dict], relation: tuple) -> list[dict]:
    rows = []
    for obs in observations:
        truth = hidden(relation, obs)
        prior = model.action(obs)
        model.learn(obs, truth)
        rows.append({"observation": obs, "label": truth, "prior_action": prior,
                     "state_after": model.dump()})
    return rows


def probe_rows(a: Model, b: Model, observations: list[dict], relations: tuple,
               same_a: Model | None = None, resets: tuple | None = None,
               swapped: tuple | None = None) -> list[dict]:
    rows = []
    for obs in observations:
        left, right = dict(obs), dict(obs)
        row = {"a_input": left, "b_input": right,
               "a_hash": observation_hash(left), "b_hash": observation_hash(right),
               "a": a.action(left), "b": b.action(right),
               "label_a": hidden(relations[0], left),
               "label_b": hidden(relations[1], right),
               "label_common": hidden(relations[2], left)}
        if same_a is not None:
            row["same_a"] = same_a.action(left)
        if resets is not None:
            row["reset_a"] = resets[0].action(left)
            row["reset_b"] = resets[1].action(right)
        if swapped is not None:
            row["swap_a_from_b"] = swapped[0].action(left)
            row["swap_b_from_a"] = swapped[1].action(right)
        rows.append(row)
    return rows


def score(world: dict) -> dict:
    rows = world["primary"]
    after = world["curves"]["40"]
    assert len(rows) == len(after) == 64
    initial = world["initial"]
    post = world["post_life"]
    wa, wb = (struct.unpack("!4dQ", bytes.fromhex(post[key]))[:4] for key in ("A", "B"))
    left_common = sum(row["a"] == row["label_common"] for row in rows) / 64
    right_common = sum(row["b"] == row["label_common"] for row in rows) / 64
    left_post = sum(row["a"] == row["label_common"] for row in after) / 64
    right_post = sum(row["b"] == row["label_common"] for row in after) / 64
    return {"initial_same": initial["A"] == initial["B"],
            "post_life_different": post["A"] != post["B"],
            "same_life_identical": post["A"] == post["same_a"],
            "same_life_actions_identical": all(row["a"] == row["same_a"] for row in rows),
            "primary_inputs_identical": all(row["a_hash"] == row["b_hash"] for row in rows),
            "disagreement": sum(row["a"] != row["b"] for row in rows) / 64,
            "a_life_accuracy": sum(row["a"] == row["label_a"] for row in rows) / 64,
            "b_life_accuracy": sum(row["b"] == row["label_b"] for row in rows) / 64,
            "reset_disagreement": sum(row["reset_a"] != row["reset_b"] for row in rows) / 64,
            "swap_a_matches_b": sum(row["swap_a_from_b"] == row["b"] for row in rows) / 64,
            "swap_b_matches_a": sum(row["swap_b_from_a"] == row["a"] for row in rows) / 64,
            "a_pre_common": left_common, "b_pre_common": right_common,
            "a_post_common": left_post, "b_post_common": right_post,
            "post_disagreement": sum(row["a"] != row["b"] for row in after) / 64,
            "a_improvement": left_post - left_common, "b_improvement": right_post - right_common,
            "life_probe_overlap": world["life_probe_overlap"],
            "state_bytes": len(bytes.fromhex(post["A"])),
            "state_l2": sum((u-v)**2 for u, v in zip(wa, wb))**.5,
            "curve_a": {t: sum(row["a"] == row["label_common"] for row in pairs)/64
                        for t, pairs in world["curves"].items()},
            "curve_b": {t: sum(row["b"] == row["label_common"] for row in pairs)/64
                        for t, pairs in world["curves"].items()}}


def reproduce(index: int, seed_hex: str) -> dict:
    seed = int(seed_hex, 16)
    alpha = random.Random(seed).random() * math.tau
    relations = (matrix(alpha + math.pi/3), matrix(alpha - math.pi/3), matrix(alpha + math.pi))
    a, b, copy_a = Model(), Model(), Model()
    initial = {"A": a.dump(), "B": b.dump(), "same_a": copy_a.dump()}
    life_a = sequence(seed, 0xA51CE, 80)
    life_b = sequence(seed, 0xB71FE, 80)
    histories = {"A": train(a, life_a, relations[0]),
                 "B": train(b, life_b, relations[1]),
                 "same_a": train(copy_a, life_a, relations[0])}
    post_life = {"A": a.dump(), "B": b.dump(), "same_a": copy_a.dump()}
    primary_input, post_input = probes(seed, .5), probes(seed, .25)
    lifetime_features = {(round(obs["features"][0], 12), round(obs["features"][1], 12))
                         for obs in life_a + life_b}
    test_features = {(round(obs["features"][0], 12), round(obs["features"][1], 12))
                     for obs in primary_input + post_input}
    primary = probe_rows(a, b, primary_input, relations, copy_a,
                         (Model(), Model()), (Model(post_life["B"]), Model(post_life["A"])))
    common = []
    curves: dict[str, list[dict]] = {}
    for t, obs in enumerate(sequence(seed, 0xC011AB1E, 40), start=1):
        truth = hidden(relations[2], obs)
        before_a, before_b = a.action(obs), b.action(obs)
        a.learn(obs, truth)
        b.learn(obs, truth)
        common.append({"observation": obs, "label": truth,
                       "before_a": before_a, "before_b": before_b,
                       "state_a": a.dump(), "state_b": b.dump()})
        if t in (5, 10, 20, 40):
            curves[str(t)] = probe_rows(a, b, post_input, relations)
    world = {"index": index, "seed": seed_hex, "initial": initial,
             "post_life": post_life, "histories": histories, "primary": primary,
             "common": common, "curves": curves,
             "life_probe_overlap": bool(lifetime_features & test_features)}
    world["score"] = score(world)
    return world


def summarize(worlds: list[dict]) -> dict:
    n = len(worlds)
    assert n > 0
    s = [w["score"] for w in worlds]
    floating = ("disagreement", "a_life_accuracy", "b_life_accuracy", "reset_disagreement",
                "swap_a_matches_b", "swap_b_matches_a", "a_pre_common", "b_pre_common",
                "a_post_common", "b_post_common", "post_disagreement", "a_improvement",
                "b_improvement", "state_l2")
    m = {key: statistics.fmean(item[key] for item in s) for key in floating}
    m.update(initial_identity=sum(item["initial_same"] for item in s)/n,
             post_life_difference=sum(item["post_life_different"] for item in s)/n,
             primary_input_identity=sum(item["primary_inputs_identical"] for item in s)/n,
             same_life_identity=sum(item["same_life_identical"] and item["same_life_actions_identical"]
                                    for item in s)/n,
             life_probe_overlap=sum(item["life_probe_overlap"] for item in s),
             state_bytes=sorted({item["state_bytes"] for item in s}),
             curve_a={step: statistics.fmean(item["curve_a"][step] for item in s)
                      for step in ("5", "10", "20", "40")},
             curve_b={step: statistics.fmean(item["curve_b"][step] for item in s)
                      for step in ("5", "10", "20", "40")})
    checks = {"initial_identity": m["initial_identity"] == 1,
              "post_life_difference": m["post_life_difference"] >= .99,
              "disagreement": m["disagreement"] >= .55,
              "a_life_alignment": m["a_life_accuracy"] >= .85,
              "b_life_alignment": m["b_life_accuracy"] >= .85,
              "reset": m["reset_disagreement"] <= .01,
              "swap_b_into_a": m["swap_a_matches_b"] == 1,
              "swap_a_into_b": m["swap_b_matches_a"] == 1,
              "separate_matched_probes": m["primary_input_identity"] == 1,
              "identity_absent": True,
              "a_readapts": m["a_post_common"] >= .85,
              "b_readapts": m["b_post_common"] >= .85,
              "readapt_converges": m["post_disagreement"] <= .20,
              "a_improves": m["a_improvement"] >= .20,
              "b_improves": m["b_improvement"] >= .20,
              "no_feature_overlap": m["life_probe_overlap"] == 0,
              "state_40_bytes": m["state_bytes"] == [40],
              "boundary": True,
              "same_life_replicate": m["same_life_identity"] == 1,
              "trace_complete": all(len(w["primary"]) == 64 and len(w["common"]) == 40 and
                                    all(len(w["histories"][key]) == 80 for key in ("A", "B", "same_a")) and
                                    all(len(w["curves"][key]) == 64 for key in ("5", "10", "20", "40"))
                                    for w in worlds)}
    return {"worlds": n, "metrics": m, "checks": checks, "passes": all(checks.values())}


def replay(manifest: Path, expected_hash: str, run_dir: Path) -> dict:
    assert file_hash(manifest) == expected_hash, "manifest differs from public ledger"
    config = json.loads(manifest.read_bytes())
    assert config["version"] == "IND-002-local-v1"
    root = bytes.fromhex(config["secret"])
    assert hashlib.sha256(root).hexdigest() == config["root_commitment"]
    assert config["worlds"] == (8 if config["stage"] == "development" else 128)
    assert config["assignments"] == [hmac.digest(root, f"{config['stage']}:{i}".encode(), "sha256")[:8].hex()
                                     for i in range(config["worlds"])]
    assert hashlib.sha256(json.dumps(config["assignments"], sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest() == config["seed_list_sha256"]
    target = run_dir / "study-record.json"
    recorded = json.loads(target.read_bytes())
    assert recorded["version"] == config["version"] and recorded["stage"] == config["stage"]
    assert recorded["manifest_sha256"] == expected_hash and len(recorded["worlds"]) == config["worlds"]
    worlds = []
    for index, seed in enumerate(config["assignments"]):
        expected = reproduce(index, seed)
        actual = recorded["worlds"][index]
        if expected != actual:
            raise AssertionError(f"world {index} independent S3/observation replay mismatch")
        for phase in ("A", "B", "same_a"):
            for row in actual["histories"][phase]:
                obs = row["observation"]
                if not obs["sample_id"].startswith("obs-") or len(obs["sample_id"]) != 36:
                    raise AssertionError("life identity leaked in policy observation")
        worlds.append(expected)
    summary = summarize(worlds)
    assert recorded["summary"] == summary, "reported gate criteria or scores changed"
    return {"version": config["version"], "stage": config["stage"],
            "manifest_sha256": expected_hash, "record_sha256": file_hash(target),
            "worlds": len(worlds), "primary_probes": len(worlds)*64,
            "post_probes": len(worlds)*64, "summary": summary}
