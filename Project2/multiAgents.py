# multiAgents.py
# --------------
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

import random

from game import Agent, Directions
from pacman import GameState
from util import manhattanDistance
import util


# Q1 — Reflex Agent
class ReflexAgent(Agent):
    def getAction(self, gameState: GameState):
        legalMoves = gameState.getLegalActions()
        scores = [self.evaluationFunction(gameState, action)
                  for action in legalMoves]

        bestScore = max(scores)
        bestIndices = [index for index in range(len(scores))
                       if scores[index] == bestScore]
        chosenIndex = random.choice(bestIndices)
        return legalMoves[chosenIndex]

    def evaluationFunction(self, currentGameState: GameState, action):
        successor = currentGameState.generatePacmanSuccessor(action)
        score = _evaluateState(successor)

        if action == Directions.STOP:
            score -= 2

        return score


def scoreEvaluationFunction(currentGameState: GameState):
    return currentGameState.getScore()


class MultiAgentSearchAgent(Agent):
    def __init__(self, evalFn='scoreEvaluationFunction', depth='2'):
        self.index = 0
        self.evaluationFunction = util.lookup(evalFn, globals())
        self.depth = int(depth)

    def _search(self, gameState, averageGhosts):
        agentCount = gameState.getNumAgents()

        def visit(state, agent, depth):
            if depth >= self.depth or state.isWin() or state.isLose():
                return self.evaluationFunction(state), Directions.STOP

            actions = state.getLegalActions(agent)
            if not actions:
                return self.evaluationFunction(state), Directions.STOP

            nextAgent = (agent + 1) % agentCount
            nextDepth = depth + int(nextAgent == 0)

            bestAction = actions[0]
            bestValue = float("-inf") if agent == 0 else float("inf")
            total = 0

            for action in actions:
                successor = state.generateSuccessor(agent, action)
                value, _ = visit(successor, nextAgent, nextDepth)

                if agent == 0 and value > bestValue:
                    bestValue, bestAction = value, action
                elif agent != 0 and value < bestValue:
                    bestValue, bestAction = value, action

                total += value

            if agent != 0 and averageGhosts:
                return total / len(actions), bestAction

            return bestValue, bestAction

        return visit(gameState, 0, 0)[1]


# Q2 — Minimax
class MinimaxAgent(MultiAgentSearchAgent):
    def getAction(self, gameState: GameState):
        return self._search(gameState, averageGhosts=False)


# Q3 — Alpha-Beta Pruning
class AlphaBetaAgent(MultiAgentSearchAgent):
    def getAction(self, gameState: GameState):
        agentCount = gameState.getNumAgents()

        def visit(state, agent, depth, alpha, beta):
            if depth >= self.depth or state.isWin() or state.isLose():
                return self.evaluationFunction(state), Directions.STOP

            actions = state.getLegalActions(agent)
            if not actions:
                return self.evaluationFunction(state), Directions.STOP

            nextAgent = (agent + 1) % agentCount
            nextDepth = depth + int(nextAgent == 0)

            bestAction = actions[0]
            bestValue = float("-inf") if agent == 0 else float("inf")

            for action in actions:
                successor = state.generateSuccessor(agent, action)
                value, _ = visit(successor, nextAgent, nextDepth, alpha, beta)

                if agent == 0:
                    if value > bestValue:
                        bestValue, bestAction = value, action

                    if bestValue > beta:
                        break

                    alpha = max(alpha, bestValue)
                else:
                    if value < bestValue:
                        bestValue, bestAction = value, action

                    if bestValue < alpha:
                        break

                    beta = min(beta, bestValue)

            return bestValue, bestAction

        return visit(gameState, 0, 0, float("-inf"), float("inf"))[1]


# Q4 — Expectimax
class ExpectimaxAgent(MultiAgentSearchAgent):
    def getAction(self, gameState: GameState):
        return self._search(gameState, averageGhosts=True)


# Q5 — Better Evaluation Function
def betterEvaluationFunction(currentGameState: GameState):
    return _evaluateState(currentGameState)


def _evaluateState(state):
    score = state.getScore()
    if state.isWin() or state.isLose():
        return score

    position = state.getPacmanPosition()
    food = state.getFood().asList()
    capsules = state.getCapsules()

    score -= 4 * len(food) + 14 * len(capsules)

    if food:
        nearestFood = min(manhattanDistance(position, target) for target in food)
        score += 12 / (1 + nearestFood)

    for ghost in state.getGhostStates():
        distance = manhattanDistance(position, ghost.getPosition())

        if ghost.scaredTimer > distance:
            score += 24 / (1 + distance)
        elif ghost.scaredTimer == 0:
            if distance <= 1:
                score -= 120
            elif distance <= 3:
                score -= 16 / distance

    return score


# Abbreviation
better = betterEvaluationFunction