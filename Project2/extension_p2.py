"""Project 2 experiment for UC Berkeley CS188 (https://ai.berkeley.edu/)."""
import argparse, csv, hashlib, random, time
from pathlib import Path
from statistics import mean
import pacman, layout, multiAgents as agents
from ghostAgents import RandomGhost

from mazeP2Agents import MazeAlphaBetaAgent
from concurrent.futures import ProcessPoolExecutor

State = pacman.GameState
original = State.generateSuccessor

maps = ['smallClassic'] + [f'p2_me_cung_{size}_seed_{seed}'
                           for size in (41,61,81) for seed in (11,23,37)]
names = ['ReflexAgent','MinimaxAgent','AlphaBetaAgent','ExpectimaxAgent', 'MazeAlphaBetaAgent']

def initial(name):
    """Kiểm tra đường đi tới mọi ô trống trước khi chạy."""
    rows = Path('layouts', name+'.lay').read_text().splitlines()
    assert len(set(map(len, rows))) == 1
    cells = {(x,y) for y,row in enumerate(rows) for x,c in enumerate(row) if c!='%'}
    seen = set()
    todo = [next(iter(cells))]
    while todo:
        x,y = todo.pop()
        if (x,y) in seen or (x,y) not in cells:
            continue
        seen.add((x,y))
        todo.extend([(x+1,y),(x-1,y),(x,y+1),(x,y-1)])
    assert seen == cells, cells-seen
    state = State()
    state.initialize(layout.Layout(rows), 2)
    assert state.getNumAgents()==3
    return state

def play(board, name, depth, seed, limit):
    state = initial(board)
    food = state.getNumFood()
    random.seed(seed)
    ghost_rng = random.Random(seed)
    if name == 'ReflexAgent':
        player = agents.ReflexAgent()
    elif name == 'MazeAlphaBetaAgent':
        player = MazeAlphaBetaAgent(depth=str(depth))
    else:
        player = getattr(agents, name)(depth=str(depth), evalFn='better')
    ghosts = [RandomGhost(1), RandomGhost(2)]
    calls = elapsed = 0
    def counted(s,index,action):
        nonlocal calls
        calls += 1
        return original(s,index,action)
    trace = hashlib.sha256()
    for turn in range(1,limit+1):
        # Chỉ đếm trạng thái sinh trong lúc Pacman chọn nước đi.
        State.generateSuccessor = counted
        try:
            start = time.process_time_ns()
            action = player.getAction(state)
            elapsed += time.process_time_ns()-start
        finally:
            State.generateSuccessor = original
            State.explored.clear()
        trace.update(action.encode()+b';')
        state = original(state,0,action)
        # Tách nguồn ngẫu nhiên của ma khỏi cách Reflex chọn khi hòa điểm.
        saved = random.getstate()
        random.setstate(ghost_rng.getstate())
        for ghost in ghosts:
            if state.isWin() or state.isLose():
                break
            state = original(state,ghost.index,ghost.getAction(state))
        ghost_rng.setstate(random.getstate())
        random.setstate(saved)
        State.explored.clear()
        if state.isWin() or state.isLose():
            break
    outcome = 'win' if state.isWin() else 'loss' if state.isLose() else 'limit'
    return dict(board=board,agent=name,depth=depth,seed=seed,limit=limit,
                outcome=outcome,score=state.getScore(),turns=turn,food=food,
                eaten_pct=100*(food-state.getNumFood())/food,calls=calls,
                calls_turn=calls/turn,cpu_ms_turn=elapsed/1e6/turn,trace=trace.hexdigest())

def run_case(case):
    return play(*case)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--games', type=int, default=3)
    parser.add_argument('--limit', type=int, default=500)
    parser.add_argument('--depth', type=int, default=1)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--out', default='results_p2')
    args = parser.parse_args()
    if min(args.games, args.limit, args.depth, args.workers) < 1:
        parser.error('Parameters must be positive')
    dest = Path(args.out)
    dest.mkdir(exist_ok=True)
    for board in maps:
        state = initial(board)
        print(board, state.getNumFood(), flush=True)
    cases = [(b, a, 0 if a == names[0] else args.depth, seed, args.limit)
             for b in maps for seed in range(args.games) for a in names]
    rows = []
    with ProcessPoolExecutor(args.workers) as pool, (dest/'games.csv').open('w', newline='') as f:
        for row in pool.map(run_case, cases):
            if not rows:
                writer = csv.DictWriter(f, fieldnames=row.keys())
                writer.writeheader()
            rows.append(row)
            writer.writerow(row)
            f.flush()
            print(len(rows), row['board'], row['agent'], row['outcome'], flush=True)
    with (dest/'summary.csv').open('w', newline='') as f:
        w = csv.writer(f)
        metrics = ['score','turns','eaten_pct','calls_turn','cpu_ms_turn']
        w.writerow(['layout','agent','games','wins','losses','limits','win_pct'] + metrics)
        for label in ('smallClassic','41','61','81'):
            for name in names:
                group = [r for r in rows if r['agent']==name and
                         (r['board']==label or r['board'].startswith('p2_me_cung_'+label+'_'))]
                counts = [sum(r['outcome']==k for r in group) for k in ('win','loss','limit')]
                w.writerow([label,name,len(group),*counts,round(100*counts[0]/len(group),2)]
                           + [round(mean(r[k] for r in group),4) for k in metrics])


if __name__ == '__main__':
    main()
