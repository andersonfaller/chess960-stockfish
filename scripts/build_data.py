"""Build chess960_sf18.json ({rows, meta}) from evals.jsonl.

Usage: python3 build_data.py <evals_v2.jsonl> <eval960_v2.py> <output.json>
"""
import json
import sys

import chess

src, eval_script, out = sys.argv[1], sys.argv[2], sys.argv[3]

recs = {}
with open(src) as f:
    for line in f:
        r = json.loads(line)
        recs[r["sp"]] = r

# Back-rank setup (white pieces, files a..h) -> SP number
arr_to_sp = {}
for sp in range(960):
    arr = chess.Board.from_chess960_pos(sp).fen().split("/")[7].split(" ")[0]
    arr_to_sp[arr] = sp

rows = []
for sp in sorted(recs):
    r = recs[sp]
    arr = r["fen"].split("/")[7].split(" ")[0]
    w, d, l = r["wdl"]
    rows.append({
        "sp": sp,
        "arr": arr,                      # e.g. RNBQKBNR
        "ev": r["cp"] / 100,             # evaluation in pawns, from White's point of view
        "win": w / 10,                   # % White win (Stockfish WDL model)
        "draw": d / 10,                  # % draw
        "loss": l / 10,                  # % Black win
        "depth": r["depth"],
        "seldepth": r["seldepth"],
        "nodes": r["nodes"],
        "best": r["best"],
        "pv": r["pv"],
        "mirror": arr_to_sp[arr[::-1]],  # mirrored position (kingside <-> queenside)
    })

meta = [
    {"label": "Engine", "value": "Stockfish 18 (official x86-64-avx2 binary, embedded NNUE network)"},
    {"label": "Limit per position", "value": "3,000,000 nodes, 1 thread, 512 MB hash, hash cleared before each position (ucinewgame)"},
    {"label": "Evaluation used", "value": "Exact score of the last completed search iteration (the last line printed may be only a bound, because the search stops in the middle of an iteration)"},
    {"label": "Numbering", "value": "SP 0–959 in the Scharnagl scheme; SP 518 = classical position"},
    {"label": "eval960_v2.py", "value": open(eval_script).read(), "type": "code", "lang": "python"},
    {"label": "build_data.py", "value": open(__file__).read(), "type": "code", "lang": "python"},
]

with open(out, "w") as f:
    json.dump({"rows": rows, "meta": meta}, f, ensure_ascii=False, separators=(",", ":"))
print(len(rows), "rows")
