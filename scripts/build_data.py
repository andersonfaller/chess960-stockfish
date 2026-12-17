"""Monta chess960_sf18.json ({rows, meta}) a partir de evals.jsonl.

Uso: python3 build_data.py <evals_v2.jsonl> <eval960_v2.py> <saida.json>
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

# Arranjo da primeira fileira (peças brancas, colunas a..h) -> número SP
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
        "arr": arr,                      # ex.: RNBQKBNR
        "ev": r["cp"] / 100,             # avaliação em peões, ponto de vista das brancas
        "win": w / 10,                   # % vitória das brancas (modelo WDL do Stockfish)
        "draw": d / 10,                  # % empate
        "loss": l / 10,                  # % vitória das pretas
        "depth": r["depth"],
        "seldepth": r["seldepth"],
        "nodes": r["nodes"],
        "best": r["best"],
        "pv": r["pv"],
        "mirror": arr_to_sp[arr[::-1]],  # posição espelhada (ala do rei <-> ala da dama)
    })

meta = [
    {"label": "Motor", "value": "Stockfish 18 (binário oficial x86-64-avx2, rede NNUE embutida)"},
    {"label": "Limite por posição", "value": "3.000.000 nós, 1 thread, hash 512 MB, hash limpo antes de cada posição (ucinewgame)"},
    {"label": "Avaliação usada", "value": "Nota exata da última iteração completa da busca (a última linha impressa pode ser só um limite, porque a busca para no meio de uma iteração)"},
    {"label": "Numeração", "value": "SP 0–959 no esquema de Scharnagl; SP 518 = posição clássica"},
    {"label": "eval960_v2.py", "value": open(eval_script).read(), "type": "code", "lang": "python"},
    {"label": "build_data.py", "value": open(__file__).read(), "type": "code", "lang": "python"},
]

with open(out, "w") as f:
    json.dump({"rows": rows, "meta": meta}, f, ensure_ascii=False, separators=(",", ":"))
print(len(rows), "linhas")
