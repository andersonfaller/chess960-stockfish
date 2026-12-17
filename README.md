# Xadrez 960 — avaliações do Stockfish 18

Avaliação do Stockfish 18 para cada uma das 960 posições iniciais do Xadrez 960 (Fischer Random), com uma página interativa para explorar os resultados: distribuição das avaliações, ranking das posições, tabuleiro com melhor lance e linha principal, efeito da coluna inicial de cada peça e comparação entre posições espelhadas.

## Ver a página

A página é o `index.html` na raiz do repositório. Ela não precisa de build: lê os dados de `data/chess960_sf18.json` e usa o D3 por CDN.

- **GitHub Pages:** em *Settings → Pages*, escolha *Deploy from a branch*, branch `main` e pasta `/ (root)`. A página fica em `https://<usuário>.github.io/<repositório>/`.
- **Localmente:** como a página carrega o JSON com `fetch`, abra por um servidor HTTP, por exemplo `python3 -m http.server` na pasta do repositório e depois `http://localhost:8000`.

## Conteúdo

| Caminho | O que é |
|---|---|
| `index.html` | Página interativa (HTML, CSS e JavaScript com D3 v7). |
| `data/chess960_sf18.json` | Dados completos: `rows` (uma linha por posição) e `meta` (configuração do motor e código dos scripts). |
| `data/chess960_sf18.csv` | As mesmas linhas em CSV. |
| `scripts/eval960_v2.py` | Roda o Stockfish (UCI) nas 960 posições e grava um JSONL. |
| `scripts/build_data.py` | Monta o `chess960_sf18.json` a partir do JSONL. |

### Colunas dos dados

| Coluna | Significado |
|---|---|
| `sp` | Número da posição (0–959, esquema de Scharnagl; 518 é a posição clássica). |
| `arr` | Arranjo das peças da primeira fileira, da coluna a à h (K rei, Q dama, R torre, B bispo, N cavalo). |
| `ev` | Avaliação em peões, do ponto de vista das brancas. |
| `win`, `draw`, `loss` | Chances (%) de vitória das brancas, empate e vitória das pretas, pelo modelo WDL do Stockfish. |
| `depth`, `seldepth` | Profundidade da última iteração completa e profundidade seletiva. |
| `nodes` | Nós buscados. |
| `best`, `pv` | Melhor lance e linha principal (até 12 lances, em SAN). |
| `mirror` | Número SP da posição espelhada (ala do rei trocada pela ala da dama). |

## Como as avaliações foram feitas

- Stockfish 18 (binário oficial x86-64-avx2, rede NNUE embutida), com `UCI_Chess960` ligado e as brancas a jogar.
- Limite fixo de 3.000.000 nós por posição, 1 thread, hash de 512 MB, limpo antes de cada posição (`ucinewgame`), o que torna a análise reproduzível.
- Como a busca para no meio de uma iteração, a última nota impressa pode ser só um limite. Por isso foi usada a nota exata da última iteração completa, com a sua linha principal.

Para refazer:

```bash
pip install chess
python3 scripts/eval960_v2.py /caminho/para/stockfish 3000000 evals_v2.jsonl
python3 scripts/build_data.py evals_v2.jsonl scripts/eval960_v2.py data/chess960_sf18.json
```

O arquivo intermediário `evals_v2.jsonl` não está no repositório; o resultado final está em `data/`.

## Observação

Diferenças pequenas de avaliação entre duas posições podem ser só ruído da busca. A seção "Quão confiáveis são as diferenças?" da página compara cada posição com a sua espelhada para dar uma ideia desse ruído.
