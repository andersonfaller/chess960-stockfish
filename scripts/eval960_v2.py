"""Evaluate the 960 starting positions of Chess960 with Stockfish (plain UCI).

Usage: python3 eval960_v2.py <stockfish_path> <nodes_per_position> <output.jsonl>

Each worker process uses 1 thread and a fresh hash for every position
(ucinewgame), which makes the search deterministic for a given number
of nodes. Because the search stops at the node limit in the middle of an
iteration, the last line printed may be only a bound (lowerbound/upperbound)
on the evaluation. So we keep the EXACT evaluation of the last completed
iteration (the last line without lowerbound/upperbound), together with its
full principal variation.
"""
import json
import os
import subprocess
import sys
import time
from multiprocessing import Process, Queue

import chess

SF, NODES, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
WORKERS = 2
HASH_MB = 512


def parse_info(line):
    t = line.split()
    d = {"bound": None}
    i = 1
    while i < len(t):
        k = t[i]
        if k in ("depth", "seldepth", "nodes", "multipv"):
            d[k] = int(t[i + 1]); i += 2
        elif k == "score":
            d["kind"], d["val"] = t[i + 1], int(t[i + 2]); i += 3
            if i < len(t) and t[i] in ("lowerbound", "upperbound"):
                d["bound"] = t[i]; i += 1
        elif k == "wdl":
            d["wdl"] = [int(t[i + 1]), int(t[i + 2]), int(t[i + 3])]; i += 4
        elif k == "pv":
            d["pv"] = t[i + 1:]; break
        else:
            i += 1
    return d


def worker(q_in, q_out):
    p = subprocess.Popen([SF], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)

    def send(s):
        p.stdin.write(s + "\n"); p.stdin.flush()

    def wait_for(prefix):
        while True:
            line = p.stdout.readline()
            if line.startswith(prefix):
                return line

    send("uci"); wait_for("uciok")
    for name, val in (("Threads", 1), ("Hash", HASH_MB), ("UCI_Chess960", "true"), ("UCI_ShowWDL", "true")):
        send(f"setoption name {name} value {val}")
    send("isready"); wait_for("readyok")
    while True:
        sp = q_in.get()
        if sp is None:
            break
        board = chess.Board.from_chess960_pos(sp)
        board.chess960 = True
        send("ucinewgame"); send("isready"); wait_for("readyok")
        send(f"position fen {board.fen()}")
        t0 = time.time()
        send(f"go nodes {NODES}")
        last_exact, final = None, None
        while True:
            line = p.stdout.readline()
            if line.startswith("bestmove"):
                bestmove = line.split()[1]
                break
            if line.startswith("info") and " score " in line and " pv " in line:
                d = parse_info(line)
                final = d
                if d["bound"] is None:
                    last_exact = d
        dt = time.time() - t0
        b2 = board.copy()
        pv_san = []
        for u in last_exact["pv"][:12]:
            mv = b2.parse_uci(u)
            pv_san.append(b2.san(mv))
            b2.push(mv)
        w, dr, l = last_exact["wdl"]
        q_out.put({
            "sp": sp,
            "fen": board.fen(),
            "cp": last_exact["val"] if last_exact["kind"] == "cp" else None,
            "mate": last_exact["val"] if last_exact["kind"] == "mate" else None,
            "wdl": [w, dr, l],
            "depth": last_exact["depth"],
            "seldepth": last_exact["seldepth"],
            "best": pv_san[0],
            "pv": " ".join(pv_san),
            "final_depth": final["depth"],
            "final_bound": final["bound"],
            "final_cp": final["val"],
            "bestmove_final": bestmove,
            "nodes": final.get("nodes"),
            "secs": round(dt, 2),
        })
    send("quit")
    p.wait()


def main():
    done = set()
    if os.path.exists(OUT):
        with open(OUT) as f:
            for line in f:
                done.add(json.loads(line)["sp"])
    todo = [i for i in range(960) if i not in done]
    print(f"{len(done)} already done, {len(todo)} to do", flush=True)
    q_in, q_out = Queue(), Queue()
    for sp in todo:
        q_in.put(sp)
    procs = [Process(target=worker, args=(q_in, q_out)) for _ in range(WORKERS)]
    for pr in procs:
        q_in.put(None)
        pr.start()
    t0 = time.time()
    with open(OUT, "a") as f:
        for k in range(len(todo)):
            r = q_out.get()
            f.write(json.dumps(r) + "\n")
            f.flush()
            if (k + 1) % 20 == 0 or k + 1 == len(todo):
                el = time.time() - t0
                print(f"{k+1}/{len(todo)}  {el:.0f}s  eta {el/(k+1)*(len(todo)-k-1):.0f}s", flush=True)
    for pr in procs:
        pr.join()


if __name__ == "__main__":
    main()
