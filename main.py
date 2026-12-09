"""Fastest Python solver for 64-Maze Blitz.

Reads a batch of grid mazes from /input/<id>.in (or $MAKEFUN_INPUT_DIR) and
writes one line per maze to /output/<id>.out (or $MAKEFUN_OUTPUT_DIR): the
minimum 4-directional step count from 'S' to 'E', or -1 if unreachable.
Falls back to stdin/stdout when no input file exists (the listing's sample
check pipes through stdin/stdout).

Method: level-synchronised bidirectional BFS over a flat grid padded with
walls, so neighbours need no bounds checks. The grid is built with
b'#'.join(rows), which lays a '#' separator between rows (stride C+1) in one
C-level pass. One marks bytearray holds walls (1), S-visited (2) and
E-visited (3) cells, so each neighbour costs a single byte read; a parallel
dist list stores exact distances (positive for the S side, negative for the
E side), so a meeting returns the true shortest-path length through that
edge. The two sides expand strictly alternating by depth, so the first
meeting found is the shortest path. Unreachable mazes end as soon as one
side's frontier empties -- in particular a maze whose 'S' or 'E' sits in a
small walled pocket finishes almost immediately.
"""

import os
import sys

# bytes.translate table: '#' -> 1 (wall), every other byte -> 0 (open).
_WALL_TABLE = bytes(1 if i == 35 else 0 for i in range(256))


def bfs(rows, r, c):
    """Shortest S->E steps in one maze given as R row byte-strings of length C."""
    w = c + 1  # row stride: C cells + one '#' separator
    # Flat grid: top wall row, rows joined by '#', bottom wall row.
    # The last row's trailing separator comes from the bottom wall block.
    grid = b'#' * w + b'#'.join(rows) + b'#' * (w + 1)
    s = grid.find(b'S')
    e = grid.find(b'E')
    marks = bytearray(grid.translate(_WALL_TABLE))
    marks[s] = 2
    marks[e] = 3
    # Exact distances: dist[v] = dS(v)+1 for S-visited, -(dE(v)+1) for E-visited.
    dist = [0] * len(grid)
    dist[s] = 1
    dist[e] = -1
    fs = [s]
    fe = [e]
    ds = de = 0
    while fs and fe:
        if ds <= de:
            ds += 1
            nxt = []
            append = nxt.append
            for u in fs:
                v = u - 1
                mv = marks[v]
                if mv == 0:
                    marks[v] = 2
                    dist[v] = ds + 1
                    append(v)
                elif mv == 3:
                    return ds - dist[v] - 1
                v = u + 1
                mv = marks[v]
                if mv == 0:
                    marks[v] = 2
                    dist[v] = ds + 1
                    append(v)
                elif mv == 3:
                    return ds - dist[v] - 1
                v = u - w
                mv = marks[v]
                if mv == 0:
                    marks[v] = 2
                    dist[v] = ds + 1
                    append(v)
                elif mv == 3:
                    return ds - dist[v] - 1
                v = u + w
                mv = marks[v]
                if mv == 0:
                    marks[v] = 2
                    dist[v] = ds + 1
                    append(v)
                elif mv == 3:
                    return ds - dist[v] - 1
            fs = nxt
        else:
            de += 1
            nxt = []
            append = nxt.append
            for u in fe:
                v = u - 1
                mv = marks[v]
                if mv == 0:
                    marks[v] = 3
                    dist[v] = -(de + 1)
                    append(v)
                elif mv == 2:
                    return de + dist[v] - 1
                v = u + 1
                mv = marks[v]
                if mv == 0:
                    marks[v] = 3
                    dist[v] = -(de + 1)
                    append(v)
                elif mv == 2:
                    return de + dist[v] - 1
                v = u - w
                mv = marks[v]
                if mv == 0:
                    marks[v] = 3
                    dist[v] = -(de + 1)
                    append(v)
                elif mv == 2:
                    return de + dist[v] - 1
                v = u + w
                mv = marks[v]
                if mv == 0:
                    marks[v] = 3
                    dist[v] = -(de + 1)
                    append(v)
                elif mv == 2:
                    return de + dist[v] - 1
            fe = nxt
    return -1


def solve(data):
    """Solve a whole batch; return the answer bytes (one line per maze)."""
    lines = data.split(b'\n')
    t = int(lines[0])
    i = 1
    out = []
    for _ in range(t):
        r, c = map(int, lines[i].split())
        i += 1
        out.append(str(bfs(lines[i:i + r], r, c)))
        i += r
    return ('\n'.join(out) + '\n').encode()


def main():
    data = None
    out_path = None
    # The harness passes the mounts as env vars on every driver: in the
    # grader's containers they are /input and /output; under grade-local's
    # process driver they are host temp dirs. Never hard-code /input.
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    try:
        names = sorted(n for n in os.listdir(in_dir) if n.endswith('.in'))
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(in_dir + '/' + name, 'rb') as f:
            data = f.read()
        out_path = out_dir + '/' + name[:-3] + '.out'
    else:
        data = sys.stdin.buffer.read()
    result = solve(data)
    if out_path is not None:
        with open(out_path, 'wb') as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(result)


if __name__ == '__main__':
    main()
