# search.py
# ---------
# Licensing Information:  You are free to use or extend these projects for
# educational purposes provided that (1) you do not distribute or publish
# solutions, (2) you retain this notice, and (3) you provide clear
# attribution to UC Berkeley, including a link to http://ai.berkeley.edu.
# 
# Attribution Information: The Pacman AI projects were developed at UC Berkeley.
# The core projects and autograders were primarily created by John DeNero
# (denero@cs.berkeley.edu) and Dan Klein (klein@cs.berkeley.edu).
# Student side autograding was added by Brad Miller, Nick Hay, and
# Pieter Abbeel (pabbeel@cs.berkeley.edu).


"""
In search.py, you will implement generic search algorithms which are called by
Pacman agents (in searchAgents.py).
"""

import util

class SearchProblem:
    """
    This class outlines the structure of a search problem, but doesn't implement
    any of the methods (in object-oriented terminology: an abstract class).

    You do not need to change anything in this class, ever.
    """

    def getStartState(self):
        """
        Returns the start state for the search problem.
        """
        util.raiseNotDefined()

    def isGoalState(self, state):
        """
          state: Search state

        Returns True if and only if the state is a valid goal state.
        """
        util.raiseNotDefined()

    def getSuccessors(self, state):
        """
          state: Search state

        For a given state, this should return a list of triples, (successor,
        action, stepCost), where 'successor' is a successor to the current
        state, 'action' is the action required to get there, and 'stepCost' is
        the incremental cost of expanding to that successor.
        """
        util.raiseNotDefined()

    def getCostOfActions(self, actions):
        """
         actions: A list of actions to take

        This method returns the total cost of a particular sequence of actions.
        The sequence must be composed of legal moves.
        """
        util.raiseNotDefined()


def tinyMazeSearch(problem):
    """
    Returns a sequence of moves that solves tinyMaze.  For any other maze, the
    sequence of moves will be incorrect, so only use this for tinyMaze.
    """
    from game import Directions
    s = Directions.SOUTH
    w = Directions.WEST
    return  [s, s, w, s, w, w, s, w]

def depthFirstSearch(problem: SearchProblem):
    """
    Search the deepest nodes in the search tree first.

    Your search algorithm needs to return a list of actions that reaches the
    goal. Make sure to implement a graph search algorithm.

    To get started, you might want to try some of these simple commands to
    understand the search problem that is being passed in:

    print("Start:", problem.getStartState())
    print("Is the start a goal?", problem.isGoalState(problem.getStartState()))
    print("Start's successors:", problem.getSuccessors(problem.getStartState()))
    """
    stack = util.Stack()
    stack.push((problem.getStartState(), []))
    expanded = set()

    while not stack.isEmpty():
        state, path = stack.pop()
        if state in expanded:
            continue
        if problem.isGoalState(state):
            return path

        # Đánh dấu khi lấy ra để DFS có thể đi sâu theo nhánh mới nhất.
        expanded.add(state)
        for next_state, action, step_cost in problem.getSuccessors(state):
            if next_state not in expanded:
                next_path = path + [action]
                stack.push((next_state, next_path))

    return []

def breadthFirstSearch(problem: SearchProblem):
    """Tìm đường ít bước nhất bằng hàng đợi vào trước, ra trước."""
    start_state = problem.getStartState()
    queue = util.Queue()
    queue.push((start_state, []))
    discovered = {start_state}

    while not queue.isEmpty():
        state, path = queue.pop()
        if problem.isGoalState(state):
            return path

        # Lần đầu đưa một trạng thái vào hàng đợi đã là đường ít bước nhất.
        for next_state, action, step_cost in problem.getSuccessors(state):
            if next_state not in discovered:
                discovered.add(next_state)
                next_path = path + [action]
                queue.push((next_state, next_path))

    return []

def uniformCostSearch(problem: SearchProblem):
    """Ưu tiên đường có tổng chi phí đã đi nhỏ nhất."""
    # Khi ước lượng chi phí còn lại bằng 0, A* chỉ xét chi phí đã đi.
    return aStarSearch(problem, nullHeuristic)

def nullHeuristic(state, problem=None):
    """
    A heuristic function estimates the cost from the current state to the nearest
    goal in the provided SearchProblem.  This heuristic is trivial.
    """
    return 0

def aStarSearch(problem: SearchProblem, heuristic=nullHeuristic):
    """Ưu tiên tổng chi phí đã đi và chi phí ước lượng còn lại."""
    start_state = problem.getStartState()
    frontier = util.PriorityQueue()
    frontier.push((start_state, [], 0), heuristic(start_state, problem))
    best_cost = {start_state: 0}

    while not frontier.isEmpty():
        state, path, path_cost = frontier.pop()
        # Một mục cũ có thể còn trong hàng đợi sau khi tìm được đường rẻ hơn.
        if path_cost > best_cost[state]:
            continue
        if problem.isGoalState(state):
            return path

        for next_state, action, step_cost in problem.getSuccessors(state):
            next_cost = path_cost + step_cost
            if next_cost >= best_cost.get(next_state, float("inf")):
                continue

            best_cost[next_state] = next_cost
            next_path = path + [action]
            estimated_remaining = heuristic(next_state, problem)
            priority = next_cost + estimated_remaining
            frontier.push((next_state, next_path, next_cost), priority)

    return []


# Abbreviations
bfs = breadthFirstSearch
dfs = depthFirstSearch
astar = aStarSearch
ucs = uniformCostSearch
