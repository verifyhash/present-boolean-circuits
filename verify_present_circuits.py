#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for the PRESENT Boolean Circuit Suite.
Verifies all 18 .slp circuits in circuits/index.json:
  - Per-file SHA-256 parity with circuits/index.json
  - Strict 2-input basis {AND, XOR, XNOR} (0 NOT, 0 constant-1 wire, 0 dead gates)
  - Programmatic tally & depth parity with circuits/index.json and filename tags
  - Exhaustive 16/16 evaluation for all 6 S-box and Inverse S-box circuits
  - Official Bogdanov et al. (CHES 2007) PRESENT-80 KATs, PRESENT-128 KATs,
    256 bitsliced random vectors, and Enc/Dec round-trip identity for all 12 cipher circuits
  - Mandatory last-gate mutation negative control (must fail on every circuit)
"""

import hashlib
import json
import os
import random
import re
import sys
from pathlib import Path

SBOX = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]
SBOX_INV = [0] * 16
for _i, _v in enumerate(SBOX):
    SBOX_INV[_v] = _i

P_FWD = [63 if i == 63 else (16 * i) % 63 for i in range(64)]
P_INV = [0] * 64
for _i, _p in enumerate(P_FWD):
    P_INV[_p] = _i

KATS_80 = [
    (0x0000000000000000, 0x00000000000000000000, 0x5579C1387B228445),
    (0x0000000000000000, 0xFFFFFFFFFFFFFFFFFFFF, 0xE72C46C0F5945049),
    (0xFFFFFFFFFFFFFFFF, 0x00000000000000000000, 0xA112FFC72F68417B),
    (0xFFFFFFFFFFFFFFFF, 0xFFFFFFFFFFFFFFFFFFFF, 0x3333DCD3213210D2),
]

KATS_128 = [
    (0x0000000000000000, 0x00000000000000000000000000000000, 0x96DB702A2E6900AF),
    (0x0000000000000000, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF, 0x13238C710272A5D8),
    (0xFFFFFFFFFFFFFFFF, 0x00000000000000000000000000000000, 0x3C6019E5E5EDD563),
    (0xFFFFFFFFFFFFFFFF, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF, 0x628D9FBD4218E5B4),
]


def ref_sbox_layer(state, box=SBOX):
    out = 0
    for i in range(16):
        out |= box[(state >> (4 * i)) & 0xF] << (4 * i)
    return out


def ref_p_layer(state, perm=P_FWD):
    out = 0
    for i in range(64):
        if (state >> i) & 1:
            out |= 1 << perm[i]
    return out


def ref_key_schedule_80(key):
    rks = []
    k = key & ((1 << 80) - 1)
    for r in range(1, 32):
        rks.append((k >> 16) & ((1 << 64) - 1))
        k = ((k << 61) | (k >> 19)) & ((1 << 80) - 1)
        top = SBOX[(k >> 76) & 0xF]
        k = (k & ((1 << 76) - 1)) | (top << 76)
        k ^= r << 15
    rks.append((k >> 16) & ((1 << 64) - 1))
    return rks


def ref_key_schedule_128(key):
    rks = []
    k = key & ((1 << 128) - 1)
    for r in range(1, 32):
        rks.append((k >> 64) & ((1 << 64) - 1))
        k = ((k << 61) | (k >> 67)) & ((1 << 128) - 1)
        t1 = SBOX[(k >> 124) & 0xF]
        t2 = SBOX[(k >> 120) & 0xF]
        k = (k & ((1 << 120) - 1)) | (t1 << 124) | (t2 << 120)
        k ^= r << 62
    rks.append((k >> 64) & ((1 << 64) - 1))
    return rks


def ref_present_enc(pt, key, key_bits):
    rks = ref_key_schedule_80(key) if key_bits == 80 else ref_key_schedule_128(key)
    s = pt
    for r in range(31):
        s ^= rks[r]
        s = ref_sbox_layer(s, SBOX)
        s = ref_p_layer(s, P_FWD)
    return s ^ rks[31]


def ref_present_dec(ct, key, key_bits):
    rks = ref_key_schedule_80(key) if key_bits == 80 else ref_key_schedule_128(key)
    s = ct ^ rks[31]
    for r in range(30, -1, -1):
        s = ref_p_layer(s, P_INV)
        s = ref_sbox_layer(s, SBOX_INV)
        s ^= rks[r]
    return s


def expand_ranges(spec):
    names = []
    for tok in spec.split():
        m = re.fullmatch(r"([a-zA-Z_]+)(\d+):([a-zA-Z_]+)(\d+)", tok)
        if not m or m.group(1) != m.group(3):
            raise ValueError(f"Unsupported wire range token: {tok}")
        prefix = m.group(1)
        lo, hi = int(m.group(2)), int(m.group(4))
        for i in range(lo, hi + 1):
            names.append(f"{prefix}{i}")
    return names


def parse_slp(path):
    text = Path(path).read_text(encoding="utf-8")
    inputs = None
    outputs = None
    in_slp = False
    gates = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("Inputs:"):
            inputs = expand_ranges(line.split(":", 1)[1].strip())
        elif line.startswith("Outputs:"):
            outputs = expand_ranges(line.split(":", 1)[1].strip())
        elif line == "begin SLP":
            in_slp = True
        elif line == "end SLP":
            in_slp = False
        elif in_slp:
            parts = line.split()
            if len(parts) != 4:
                raise ValueError(f"Expected 2-input gate line (OP OUT IN1 IN2), got: {line}")
            op, dst, a, b = parts
            if op not in ("AND", "XOR", "XNOR"):
                raise ValueError(f"Disallowed gate op {op} in {path}")
            gates.append((op, dst, a, b))
    if inputs is None or outputs is None:
        raise ValueError(f"Missing Inputs/Outputs header in {path}")

    wire_id = {w: i for i, w in enumerate(inputs)}
    n_in = len(inputs)
    idx_gates = []
    gd = [0] * n_in
    ad = [0] * n_in
    fo = [0] * n_in
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, dst, a, b in gates:
        if a not in wire_id or b not in wire_id:
            raise ValueError(f"Undefined operand in {path}: {op} {dst} {a} {b}")
        if dst in wire_id:
            raise ValueError(f"Duplicate wire definition in {path}: {dst}")
        ia, ib = wire_id[a], wire_id[b]
        wid = len(wire_id)
        wire_id[dst] = wid
        idx_gates.append((op, ia, ib))
        counts[op] += 1
        fo[ia] += 1
        fo[ib] += 1
        fo.append(0)
        gd.append(max(gd[ia], gd[ib]) + 1)
        ad.append(max(ad[ia], ad[ib]) + (1 if op == "AND" else 0))

    out_ids = [wire_id[w] for w in outputs]
    out_set = set(out_ids)
    dead = sum(1 for wi in range(n_in, len(wire_id)) if fo[wi] == 0 and wi not in out_set)
    metrics = {
        "inputs": n_in,
        "outputs": len(out_ids),
        "total_gates": len(idx_gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": 0,
        "gate_depth": max(gd[o] for o in out_ids),
        "and_depth": max(ad[o] for o in out_ids),
        "dead_gates": dead,
    }
    return inputs, outputs, idx_gates, out_ids, metrics


def eval_bitsliced(idx_gates, out_ids, in_vecs, mask, mutate_last=False):
    w = list(in_vecs)
    last_i = len(idx_gates) - 1
    for gi, (op, a, b) in enumerate(idx_gates):
        if mutate_last and gi == last_i:
            op = "XNOR" if op == "XOR" else ("XOR" if op == "XNOR" else "XOR")
        if op == "AND":
            w.append(w[a] & w[b])
        elif op == "XOR":
            w.append(w[a] ^ w[b])
        else:
            w.append((w[a] ^ w[b]) ^ mask)
    return [w[o] for o in out_ids]


def verify_entry(root, entry):
    fpath = root / entry["file"]
    raw_bytes = fpath.read_bytes()
    sha = hashlib.sha256(raw_bytes).hexdigest()
    assert sha == entry["sha256"], f"SHA-256 mismatch for {entry['file']}"

    # Filename tag parity
    m = re.search(r"_g(\d+)_a(\d+)_gd(\d+)_ad(\d+)\.slp$", entry["file"])
    assert m, f"Filename missing metric tags: {entry['file']}"
    fn_g, fn_a, fn_gd, fn_ad = map(int, m.groups())

    _, _, idx_gates, out_ids, metrics = parse_slp(fpath)
    assert metrics["not"] == 0, f"Non-zero NOT count in {entry['name']}"
    assert metrics["dead_gates"] == 0, f"Dead gates in {entry['name']}: {metrics['dead_gates']}"
    for k in ("inputs", "outputs", "total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
        assert metrics[k] == entry[k], f"Metric {k} mismatch on {entry['name']}: {metrics[k]} vs {entry[k]}"
    assert (fn_g, fn_a, fn_gd, fn_ad) == (
        metrics["total_gates"],
        metrics["and"],
        metrics["gate_depth"],
        metrics["and_depth"],
    ), f"Filename tags mismatch computed metrics on {entry['name']}"

    kind = entry["kind"]
    if kind in ("sbox", "invsbox"):
        box = SBOX if kind == "sbox" else SBOX_INV
        in_vecs = [0, 0, 0, 0]
        exp_vecs = [0, 0, 0, 0]
        for v in range(16):
            out = box[v]
            for b in range(4):
                if (v >> b) & 1:
                    in_vecs[b] |= 1 << v
                if (out >> b) & 1:
                    exp_vecs[b] |= 1 << v
        got = eval_bitsliced(idx_gates, out_ids, in_vecs, 0xFFFF, mutate_last=False)
        assert got == exp_vecs, f"Exhaustive 16/16 check failed on {entry['name']}"
        got_mut = eval_bitsliced(idx_gates, out_ids, in_vecs, 0xFFFF, mutate_last=True)
        assert got_mut != exp_vecs, f"Negative mutation control failed to trigger on {entry['name']}"
        return "16/16 exhaustive + neg-ctrl PASS"

    key_bits = entry["key_bits"]
    kats = KATS_80 if key_bits == 80 else KATS_128
    rng = random.Random(20261212 ^ (key_bits * 131) ^ (7 if kind == "dec" else 3))
    vecs = []
    for pt, key, ct in kats:
        if kind == "enc":
            assert ref_present_enc(pt, key, key_bits) == ct
            vecs.append((pt, key, ct))
        else:
            assert ref_present_dec(ct, key, key_bits) == pt
            vecs.append((ct, key, pt))
    for _ in range(256):
        blk = rng.getrandbits(64)
        key = rng.getrandbits(key_bits)
        if kind == "enc":
            out = ref_present_enc(blk, key, key_bits)
            assert ref_present_dec(out, key, key_bits) == blk
        else:
            out = ref_present_dec(blk, key, key_bits)
            assert ref_present_enc(out, key, key_bits) == blk
        vecs.append((blk, key, out))

    nv = len(vecs)
    mask = (1 << nv) - 1
    in_vecs = [0] * (64 + key_bits)
    exp_vecs = [0] * 64
    for vi, (blk, key, exp) in enumerate(vecs):
        bit = 1 << vi
        for i in range(64):
            if (blk >> i) & 1:
                in_vecs[i] |= bit
            if (exp >> i) & 1:
                exp_vecs[i] |= bit
        for i in range(key_bits):
            if (key >> i) & 1:
                in_vecs[64 + i] |= bit

    got = eval_bitsliced(idx_gates, out_ids, in_vecs, mask, mutate_last=False)
    assert got == exp_vecs, f"Functional verification failed on {entry['name']}"
    got_mut = eval_bitsliced(idx_gates, out_ids, in_vecs, mask, mutate_last=True)
    assert got_mut != exp_vecs, f"Negative mutation control failed to trigger on {entry['name']}"
    return f"4 KATs + 256 random ({nv} vecs) + neg-ctrl PASS"


def main():
    root = Path(__file__).resolve().parent
    index = json.loads((root / "circuits" / "index.json").read_text(encoding="utf-8"))
    assert len(index) == 18, f"Expected 18 circuits, found {len(index)}"
    for entry in index:
        msg = verify_entry(root, entry)
        print(
            f"[PASS] {entry['name']:30s} | {entry['total_gates']:5d}g "
            f"({entry['and']:4d}A {entry['xor']:4d}X {entry['xnor']:4d}XN 0N) "
            f"GD={entry['gate_depth']:3d} AD={entry['and_depth']:2d} | {msg}"
        )
    print(f"\nALL {len(index)}/{len(index)} PRESENT BOOLEAN CIRCUITS VERIFIED PASS.")


if __name__ == "__main__":
    main()
