import random
import time
import numpy as np
from collections import defaultdict
from breakout_engine import Breakout
from config_breakout import *
import pandas as pd


class MonteCarloAgent:
    """
    Monte Carlo Control Agent (ε-greedy) for Breakout
    - First-visit MC with incremental mean updates
    - Minimal metric tracking
    """

    """
    ================== Initialization & Data Structures ==================
    """

    def __init__(self, env: Breakout, seed: int | None = None):
        self.env = env

        # Q-values and visit counts
        self.Q = defaultdict(lambda: {a: 0.0 for a in ACTIONS})
        self.N = defaultdict(int)

        # Hyperparameters
        self.epsilon = EPSILON
        self.epsilon_decay = EPSILON_DECAY
        self.epsilon_min = EPSILON_MIN
        self.gamma_discount = GAMMA  # Discount Factor

        self.stats = []

        # Minimal metrics
        self.episode_returns = []

        # if seed is not None:
        #    random.seed(seed)
        #     np.random.seed(seed)

    """
    ================== Policy (epsilon-greedy selection & tie-break) ==================
    Chosen to implement an additional tie-breaker to avoid a selection bias
    """

    def select_action(self, state):
        if random.random() < self.epsilon:
            return random.choice(ACTIONS)
        q = self.Q[state]
        best = max(q.values())
        best_actions = [a for a, v in q.items() if v == best]
        return random.choice(best_actions)

    """
    ================== Learning Loop ==================
    """

    def learn(self, episodes=2000, max_steps=500, log_every=200, layouts=None):

        # default to all layouts if none given
        if layouts is None:
            layouts = LAYOUT_NAMES

        for epi in range(episodes):

            episode_start = time.time()

            # equal coverage for starting directions & layouts
            start_dir = START_DIRECTION_X[epi % len(START_DIRECTION_X)]
            new_layout = layouts[epi % len(layouts)]
            state = self.env.environment_reset(new_layout=new_layout, start_direction=start_dir)

            # run episode
            trajectory = []  # "trajectory" of (state, action, reward)
            G_total = 0.0
            action_counts = {a: 0 for a in ACTIONS}  # tracking action counts
            done = False
            steps = 0

            # filling trajectory for single episode
            while not done and steps < max_steps:
                a = self.select_action(state)
                action_counts[a] += 1  # action tracking
                s2, r, done = self.env.step(a)
                trajectory.append((state, a, r))
                G_total += r
                state = s2
                steps += 1

            # MC update (start with last played state, incremental mean)
            G = 0.0
            visited = set()
            for s, a, r in reversed(trajectory):
                G = r + self.gamma_discount * G
                if (s, a) in visited:
                    continue
                visited.add((s, a))
                key = (s, a)
                self.N[key] += 1
                alpha = 1.0 / self.N[key]
                self.Q[s][a] += alpha * (G - self.Q[s][a])

            # epsilon reducing
            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

            # minimal tracking
            self.episode_returns.append(G_total)

            """
            Stat Collection Section 
            - action_counts gets updated in select_action()
            - runtime measuring begins right at the start of the function call 
            """
            # stat collection
            total_bricks = len(self.env.bricks)
            bricks_destroyed = total_bricks - self.env.bricks_left
            runtime_sec = time.time() - episode_start

            self.stats.append({
                "episode": epi + 1,
                "return": G_total,
                "steps": steps,
                "runtime_sec": runtime_sec,
                "bricks_cleared": bricks_destroyed,
                "bricks_total": total_bricks,
                "layout_name": LAYOUT_NAMES[self.env.layout_id],
                "cleared_flag": int(self.env.bricks_left == 0),
                "start_dir": start_dir,
                "epsilon": self.epsilon,
                "q_states": len(self.Q),
                **{f"action_counts_{a}": c for a, c in action_counts.items()}
            })

            # light progress print
            #if (epi + 1) % log_every == 0:
            #    last = self.episode_returns[-100:] if len(self.episode_returns) >= 100 else self.episode_returns
            #    print(f"Episode {epi + 1}: Avg Return (last {len(last)}) = {np.mean(last):.2f}, "
            #          f"Eps = {self.epsilon:.3f}, States = {len(self.Q)}")

        stats_df = pd.DataFrame(self.stats)
        return stats_df


    def greedy_action(self, s):
        """Greedy policy for evaluation"""
        return max(self.Q[s], key=self.Q[s].get)
