"""Large stochastic Gridworld benchmark for Project 3 algorithms."""

import csv
import json
import random
import sys
from collections import deque
from pathlib import Path
from time import perf_counter

PROJECT3 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT3))

from qlearningAgents import QLearningAgent
from valueIterationAgents import (
    PrioritizedSweepingValueIterationAgent,
    ValueIterationAgent,
)


SIZE = 31
WALL_PROBABILITY = 0.18
SEED = 2026
DISCOUNT = 0.97
SLIP_PROBABILITY = 0.15
VALUE_ITERATION_SWEEPS = 250
PRIORITIZED_UPDATES = 12000
Q_TRAINING_EPISODES = 8000
MAX_STEPS_PER_EPISODE = 350
EVALUATION_EPISODES = 300
THETA = 1e-5

ACTION_DELTAS = {
    "N": (-1, 0),
    "S": (1, 0),
    "E": (0, 1),
    "W": (0, -1),
}
PERPENDICULAR = {
    "N": ("E", "W"),
    "S": ("E", "W"),
    "E": ("N", "S"),
    "W": ("N", "S"),
}
ALL_ACTIONS = tuple(ACTION_DELTAS)


def neighbors(cell, size, walls):
    row, col = cell
    for action, (dr, dc) in ACTION_DELTAS.items():
        nxt = (row + dr, col + dc)
        if 0 <= nxt[0] < size and 0 <= nxt[1] < size and nxt not in walls:
            yield nxt, action


def connected_cells(size, walls, start):
    seen = {start}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        for nxt, _ in neighbors(cell, size, walls):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return seen


def build_scenario():
    rng = random.Random(SEED)
    start = (1, 1)
    goal = (SIZE - 2, SIZE - 2)
    all_interior = [
        (row, col)
        for row in range(1, SIZE - 1)
        for col in range(1, SIZE - 1)
        if (row, col) not in (start, goal)
    ]
    boundary = {
        (row, col)
        for row in range(SIZE)
        for col in range(SIZE)
        if row in (0, SIZE - 1) or col in (0, SIZE - 1)
    }

    # Keep the start-goal component as the navigable map and turn any tiny
    # disconnected pocket into a wall so every represented state is reachable.
    while True:
        walls = boundary | {
            cell for cell in all_interior
            if rng.random() < WALL_PROBABILITY
        }
        reachable = connected_cells(SIZE, walls, start)
        open_cells = {
            (row, col)
            for row in range(SIZE)
            for col in range(SIZE)
            if 0 < row < SIZE - 1 and 0 < col < SIZE - 1
            and (row, col) not in walls
        }
        if goal in reachable:
            walls.update(open_cells - reachable)
            break

    safe_hazard_candidates = [
        cell for cell in sorted(reachable - {start, goal})
        if abs(cell[0] - start[0]) + abs(cell[1] - start[1]) >= 8
        and abs(cell[0] - goal[0]) + abs(cell[1] - goal[1]) >= 5
    ]
    hazards = set(rng.sample(safe_hazard_candidates, 3))
    return {
        "size": SIZE,
        "seed": SEED,
        "start": start,
        "goal": goal,
        "hazards": hazards,
        "walls": walls,
        "states": reachable,
        "wall_probability": WALL_PROBABILITY,
    }


class StochasticGridMDP:
    """Finite grid MDP with slip transitions and terminal goal/hazard cells."""

    def __init__(self, scenario):
        self.size = scenario["size"]
        self.start = scenario["start"]
        self.goal = scenario["goal"]
        self.hazards = scenario["hazards"]
        self.walls = scenario["walls"]
        self.states = tuple(sorted(scenario["states"]))
        self.state_set = set(self.states)
        self.terminals = self.hazards | {self.goal}
        self.slip_probability = SLIP_PROBABILITY
        self.transition_queries = 0

    def getStates(self):
        return list(self.states)

    def getStartState(self):
        return self.start

    def getPossibleActions(self, state):
        return [] if state in self.terminals else list(ALL_ACTIONS)

    def _move(self, state, action):
        dr, dc = ACTION_DELTAS[action]
        nxt = (state[0] + dr, state[1] + dc)
        return nxt if nxt in self.state_set else state

    def getTransitionStatesAndProbs(self, state, action):
        self.transition_queries += 1
        slip = self.slip_probability
        outcomes = (
            (self._move(state, action), 1.0 - slip),
            (self._move(state, PERPENDICULAR[action][0]), slip / 2.0),
            (self._move(state, PERPENDICULAR[action][1]), slip / 2.0),
        )
        aggregated = {}
        for next_state, probability in outcomes:
            aggregated[next_state] = aggregated.get(next_state, 0.0) + probability
        return list(aggregated.items())

    def getReward(self, state, action, nextState):
        if nextState == self.goal:
            return 100.0
        if nextState in self.hazards:
            return -40.0
        return -1.0

    def isTerminal(self, state):
        return state in self.terminals


def bellman_residual(mdp, values, discount):
    residual = 0.0
    for state in mdp.states:
        actions = mdp.getPossibleActions(state)
        if not actions:
            continue
        target = max(
            sum(
                probability * (
                    mdp.getReward(state, action, next_state)
                    + discount * values[next_state]
                )
                for next_state, probability in mdp.getTransitionStatesAndProbs(state, action)
            )
            for action in actions
        )
        residual = max(residual, abs(target - values[state]))
    return residual


def sample_transition(mdp, state, action, rng):
    transitions = mdp.getTransitionStatesAndProbs(state, action)
    draw = rng.random()
    cumulative = 0.0
    for next_state, probability in transitions:
        cumulative += probability
        if draw <= cumulative:
            return next_state
    return transitions[-1][0]


def evaluate_policy(mdp, policy, episodes=EVALUATION_EPISODES):
    returns = []
    successes = 0
    hazard_hits = 0
    steps_taken = []
    for episode in range(episodes):
        rng = random.Random(50000 + episode)
        state = mdp.start
        discounted_return = 0.0
        discount_factor = 1.0
        for step in range(1, MAX_STEPS_PER_EPISODE + 1):
            action = policy(state)
            if action is None:
                break
            next_state = sample_transition(mdp, state, action, rng)
            reward = mdp.getReward(state, action, next_state)
            discounted_return += discount_factor * reward
            discount_factor *= DISCOUNT
            state = next_state
            if state == mdp.goal:
                successes += 1
                steps_taken.append(step)
                break
            if state in mdp.hazards:
                hazard_hits += 1
                steps_taken.append(step)
                break
        else:
            steps_taken.append(MAX_STEPS_PER_EPISODE)
        returns.append(discounted_return)
    return {
        "avg_discounted_return": sum(returns) / len(returns),
        "success_rate_pct": 100.0 * successes / episodes,
        "hazard_rate_pct": 100.0 * hazard_hits / episodes,
        "avg_steps": sum(steps_taken) / len(steps_taken),
        "episodes": episodes,
    }


def train_q_learning(mdp):
    random.seed(SEED + 2)
    agent = QLearningAgent(
        actionFn=mdp.getPossibleActions,
        epsilon=0.30,
        alpha=0.18,
        gamma=DISCOUNT,
    )
    rng = random.Random(SEED + 1)
    training_steps = 0
    success_count = 0
    hazard_count = 0
    start_time = perf_counter()

    for episode in range(Q_TRAINING_EPISODES):
        agent.epsilon = max(0.03, 0.30 * (0.9994 ** episode))
        state = mdp.start
        for _ in range(MAX_STEPS_PER_EPISODE):
            actions = mdp.getPossibleActions(state)
            if not actions:
                break
            action = agent.getAction(state)
            next_state = sample_transition(mdp, state, action, rng)
            reward = mdp.getReward(state, action, next_state)
            agent.update(state, action, next_state, reward)
            training_steps += 1
            state = next_state
            if state == mdp.goal:
                success_count += 1
                break
            if state in mdp.hazards:
                hazard_count += 1
                break

    duration_ms = (perf_counter() - start_time) * 1000.0
    agent.epsilon = 0.0
    return agent, {
        "runtime_ms": duration_ms,
        "training_episodes": Q_TRAINING_EPISODES,
        "training_steps": training_steps,
        "training_success_rate_pct": 100.0 * success_count / Q_TRAINING_EPISODES,
        "training_hazard_rate_pct": 100.0 * hazard_count / Q_TRAINING_EPISODES,
        "training_timeout_rate_pct": 100.0 * (Q_TRAINING_EPISODES - success_count - hazard_count) / Q_TRAINING_EPISODES,
    }


def greedy_q_policy(agent, mdp, state):
    actions = mdp.getPossibleActions(state)
    if not actions:
        return None
    best_value = max(agent.getQValue(state, action) for action in actions)
    return next(action for action in actions if agent.getQValue(state, action) == best_value)


def save_layout(scenario, path):
    lines = []
    for row in range(scenario["size"]):
        chars = []
        for col in range(scenario["size"]):
            cell = (row, col)
            if row in (0, scenario["size"] - 1) or col in (0, scenario["size"] - 1) or cell in scenario["walls"]:
                chars.append("#")
            elif cell == scenario["start"]:
                chars.append("S")
            elif cell == scenario["goal"]:
                chars.append("G")
            elif cell in scenario["hazards"]:
                chars.append("H")
            else:
                chars.append(".")
        lines.append("".join(chars))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    output_dir = Path(__file__).resolve().parent
    scenario = build_scenario()
    mdp = StochasticGridMDP(scenario)
    save_layout(scenario, output_dir / "scenario_31x31.txt")
    interior_walls = sum(
        0 < row < SIZE - 1 and 0 < col < SIZE - 1
        for row, col in scenario["walls"]
    )
    (output_dir / "scenario_config.json").write_text(
        json.dumps(
            {
                "size": SIZE,
                "seed": SEED,
                "open_states": len(mdp.states),
                "wall_cells": interior_walls,
                "wall_fraction_of_interior": round(interior_walls / ((SIZE - 2) ** 2), 4),
                "start": scenario["start"],
                "goal": scenario["goal"],
                "hazards": sorted(scenario["hazards"]),
                "slip_probability": SLIP_PROBABILITY,
                "step_reward": -1,
                "goal_reward": 100,
                "hazard_reward": -40,
                "discount": DISCOUNT,
            },
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    rows = []
    planners = (
        (
            "Value Iteration",
            lambda: ValueIterationAgent(mdp, discount=DISCOUNT, iterations=VALUE_ITERATION_SWEEPS),
            VALUE_ITERATION_SWEEPS,
        ),
        (
            "Prioritized Sweeping",
            lambda: PrioritizedSweepingValueIterationAgent(
                mdp, discount=DISCOUNT, iterations=PRIORITIZED_UPDATES, theta=THETA
            ),
            PRIORITIZED_UPDATES,
        ),
    )
    planner_agents = []
    for name, make_agent, budget in planners:
        query_before = mdp.transition_queries
        start_time = perf_counter()
        agent = make_agent()
        runtime_ms = (perf_counter() - start_time) * 1000.0
        planning_queries = mdp.transition_queries - query_before
        planner_agents.append(agent)
        policy = agent.getPolicy
        residual = bellman_residual(mdp, agent.values, DISCOUNT)
        quality = evaluate_policy(mdp, policy)
        rows.append(
            {
                "algorithm": name,
                "planning_budget": budget,
                "model_transition_queries": planning_queries,
                "bellman_residual": residual,
                "start_value": agent.getValue(mdp.start),
                "avg_discounted_return": quality["avg_discounted_return"],
                "success_rate_pct": quality["success_rate_pct"],
                "hazard_rate_pct": quality["hazard_rate_pct"],
                "avg_steps": quality["avg_steps"],
                "evaluation_episodes": quality["episodes"],
                "runtime_ms": round(runtime_ms, 3),
                "training_steps": "",
            }
        )
        print(f"Finished {name}: {runtime_ms:.1f} ms, Bellman residual {residual:.6g}", flush=True)

    q_agent, q_training = train_q_learning(mdp)
    print(f"Finished Q-Learning training: {q_training['runtime_ms']:.1f} ms", flush=True)
    q_quality = evaluate_policy(mdp, lambda state: greedy_q_policy(q_agent, mdp, state))
    vi_start_value = planner_agents[0].getValue(mdp.start)
    rows.append(
        {
            "algorithm": "Q-Learning",
            "planning_budget": "model-free",
            "model_transition_queries": 0,
            "bellman_residual": "n/a",
            "start_value": round(q_agent.getValue(mdp.start), 6),
            "avg_discounted_return": round(q_quality["avg_discounted_return"], 4),
            "success_rate_pct": round(q_quality["success_rate_pct"], 4),
            "hazard_rate_pct": round(q_quality["hazard_rate_pct"], 4),
            "avg_steps": round(q_quality["avg_steps"], 4),
            "evaluation_episodes": q_quality["episodes"],
            "runtime_ms": round(q_training["runtime_ms"], 3),
            "training_steps": q_training["training_steps"],
        }
    )

    for row in rows:
        row["training_episodes"] = q_training["training_episodes"] if row["algorithm"] == "Q-Learning" else ""
        row["training_success_rate_pct"] = q_training["training_success_rate_pct"] if row["algorithm"] == "Q-Learning" else ""
        row["training_hazard_rate_pct"] = q_training["training_hazard_rate_pct"] if row["algorithm"] == "Q-Learning" else ""
        row["training_timeout_rate_pct"] = q_training["training_timeout_rate_pct"] if row["algorithm"] == "Q-Learning" else ""
        row["vi_start_value_reference"] = round(vi_start_value, 6)

    csv_path = output_dir / "results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Grid: {SIZE}x{SIZE}; open states: {len(mdp.states)}; interior walls: {interior_walls}")
    print(f"Start: {mdp.start}; goal: {mdp.goal}; hazards: {sorted(mdp.hazards)}")
    print(f"Results: {csv_path}")
    for row in rows:
        print(
            f"{row['algorithm']}: runtime_ms={row['runtime_ms']}, "
            f"residual={row['bellman_residual']}, "
            f"avg_return={row['avg_discounted_return']}, "
            f"success={row['success_rate_pct']}%, hazards={row['hazard_rate_pct']}%"
        )


if __name__ == "__main__":
    main()
