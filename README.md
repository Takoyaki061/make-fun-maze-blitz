# maze-blitz — make.fun bounty entry

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Takoyaki061/make-fun-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Takoyaki061/make-fun-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest exact shortest-path solver for batches of grid mazes. Entry for the
[make.fun bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
"64-Maze Blitz: Fastest Python Solver Wins" ($2 in USDC).

## How it works

`main.py` (Python 3.13, stdlib only) reads a batch of mazes from
`$MAKEFUN_INPUT_DIR/<id>.in` (default `/input`) and writes one line per maze
to `$MAKEFUN_OUTPUT_DIR/<id>.out` (default `/output`): the minimum number of
4-directional steps from `S` to `E`, or `-1` if unreachable. With no input
file it reads stdin and writes stdout (the listing's sample check).

The solver is a level-synchronised bidirectional BFS over a flat grid padded
with walls, so neighbours need no bounds checks. The grid is built with
`b'#'.join(rows)`, which lays a `#` separator between rows in one C-level
pass. One marks bytearray holds walls, S-visited and E-visited cells, so each
neighbour costs a single byte read; a parallel distance list stores exact
distances, so a meeting returns the true shortest-path length. The two sides
expand strictly alternating by depth, so the first meeting found is the
shortest path. Unreachable mazes end as soon as one side's frontier empties
— a maze whose `S` or `E` sits in a small walled pocket finishes almost
immediately.

## Local results

Kit grade-local (`--driver process`, Python 3.13.18): **100 of 100 points,
3 of 3 cases passed** (ex1-brief, ex2-edges, p1-practice).

Timed end to end (wall clock, interpreter start included) on this machine,
Python 3.13:

| input | time |
| --- | --- |
| p1-practice (40 mazes, ~212k cells) | 0.048 s |
| 64 mazes of 120x120 (~922k cells, over the 250k hidden cap) | 0.092–0.101 s |
| 64 corridors, 2x120 / 120x2 | 0.035 s |
| single 120x120 braided maze | 0.029 s |

In-process, the solver runs about 2.4x faster than a plain layer-by-layer
flat-grid BFS (the reference's described shape) across generated hidden-like
suites (open grids, dense walls, serpentine corridors, perfect/braided
mazes, unreachable pockets, corridors). Correctness was checked against an
independent oracle BFS on all generated suites, 6,000+ random mazes, and
exhaustively on all 2x2, 2x3 and 3x3 mazes.

## Run

```sh
python3 main.py < sample.txt
```
