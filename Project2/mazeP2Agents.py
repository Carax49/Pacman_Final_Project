"""Additional controlled experiment with maze distance in the food term."""
import multiAgents as agents
from collections import deque


def maze_eval(s):
    value=agents.betterEvaluationFunction(s)
    if s.isWin() or s.isLose() or not s.getNumFood():
        return value
    pos=s.getPacmanPosition()
    food=s.getFood()
    walls=s.getWalls()
    # Thay đúng phần thưởng khoảng cách Manhattan trong q5.
    m=min(abs(pos[0]-x)+abs(pos[1]-y) for x,y in food.asList())
    # Mỗi bước có chi phí 1 nên BFS gặp chấm gần nhất trước.
    queue=deque([(pos,0)])
    seen={pos}
    while queue:
        (x,y),d=queue.popleft()
        if food[x][y]:
            return value-12/(1+m)+12/(1+d)
        for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if not walls[a][b] and (a,b) not in seen:
                seen.add((a,b))
                queue.append(((a,b),d+1))
    return value

class MazeAlphaBetaAgent(agents.AlphaBetaAgent):
    def __init__(self,depth='1',evalFn='better'):
        super().__init__(depth=depth,evalFn=evalFn)
        self.evaluationFunction=maze_eval
