# Chess960 — Stockfish 18 evaluations

Stockfish 18 evaluation of each of the 960 starting positions of Chess960 (Fischer Random), with an interactive page to explore the results: distribution of evaluations, ranking of positions, board with best move and principal variation, the effect of each piece's starting file, and a comparison of mirrored positions.

## Viewing the page

The page is `index.html` at the root of the repository. It needs no build step: it reads the data from `data/chess960_sf18.json` and loads D3 from a CDN.

- **GitHub Pages:** in *Settings → Pages*, choose *Deploy from a branch*, branch `main` and folder `/ (root)`. The page is served at `https://<user>.github.io/<repository>/`.
- **Locally:** the page loads the JSON with `fetch`, so open it through an HTTP server, for example `python3 -m http.server` in the repository folder and then `http://localhost:8000`.

## Contents

| Path | What it is |
|---|---|
| `index.html` | Interactive page (HTML, CSS and JavaScript with D3 v7). |
| `data/chess960_sf18.json` | Full data: `rows` (one row per position) and `meta` (engine settings and the source of the scripts). |
| `data/chess960_sf18.csv` | The same rows as CSV. |
| `scripts/eval960_v2.py` | Runs Stockfish (UCI) on the 960 positions and writes a JSONL file. |
| `scripts/build_data.py` | Builds `chess960_sf18.json` from the JSONL file. |

### Data columns

| Column | Meaning |
|---|---|
| `sp` | Position number (0–959, Scharnagl scheme; 518 is the classical position). |
| `arr` | Back-rank setup from file a to h (K king, Q queen, R rook, B bishop, N knight). |
| `ev` | Evaluation in pawns, from White's point of view. |
| `win`, `draw`, `loss` | Chances (%) of a White win, a draw and a Black win, from Stockfish's WDL model. |
| `depth`, `seldepth` | Depth of the last completed iteration and selective depth. |
| `nodes` | Nodes searched. |
| `best`, `pv` | Best move and principal variation (up to 12 plies, in SAN). |
| `mirror` | SP number of the mirrored position (kingside and queenside swapped). |

## How the evaluations were made

- Stockfish 18 (official x86-64-avx2 binary, embedded NNUE network), with `UCI_Chess960` on and White to move.
- A fixed limit of 3,000,000 nodes per position, 1 thread, 512 MB hash cleared before each position (`ucinewgame`), which makes the analysis reproducible.
- Because the search stops in the middle of an iteration, the last score printed may be only a bound. So the exact score of the last completed iteration was used, together with its principal variation.

To reproduce:

```bash
pip install chess
python3 scripts/eval960_v2.py /path/to/stockfish 3000000 evals_v2.jsonl
python3 scripts/build_data.py evals_v2.jsonl scripts/eval960_v2.py data/chess960_sf18.json
```

The intermediate file `evals_v2.jsonl` is not in the repository; the final result is in `data/`.

## Note

Small differences in evaluation between two positions may be just search noise. The page's "How reliable are the differences?" section compares each position with its mirror to give a sense of that noise.
