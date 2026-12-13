"""Measure both depths on identical states, sampled along a reference game."""
import csv, random, time
from pathlib import Path
from extension_p2 import State, original, initial, agents, RandomGhost, names, maps
import sys

def sample(board):
    random.seed(42)
    s=initial(board)
    player=agents.ExpectimaxAgent(depth='1',evalFn='better')
    for t in range(25):
        if t%5==0:
            yield t,s
        for i,a in enumerate([player,RandomGhost(1),RandomGhost(2)]):
            s=original(s,i,a.getAction(s))
            State.explored.clear()
            if s.isWin() or s.isLose():
                return

def probe(s,name,d):
    n=0
    def counted(state,i,a):
        nonlocal n
        n+=1
        return original(state,i,a)
    agent=getattr(agents,name)(depth=str(d),evalFn='better')
    State.generateSuccessor=counted
    try:
        start=time.process_time_ns()
        action=agent.getAction(s)
        return action,n,(time.process_time_ns()-start)/1e6
    finally:
        State.generateSuccessor=original
        State.explored.clear()

if __name__=='__main__':
    dest=Path(sys.argv[1] if len(sys.argv)>1 else 'results_p2')
    dest.mkdir(exist_ok=True)
    with (dest/'probe.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['board','turn','depth','agent','action','calls','cpu_ms'])
        for board in maps[1:]:
            for t,s in sample(board):
                for d in (1,2):
                    for name in names[1:4]:
                        w.writerow([board,t,d,name,*probe(s,name,d)])
