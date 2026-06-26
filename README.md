# Breakout — Reinforcement Learning (Monte Carlo Control)

A from-scratch implementation of the classic **Breakout** arcade game as a reinforcement-learning
environment, together with a tabular **Monte Carlo Control** agent (first-visit, ε-greedy) that
learns to play it.

> Course project — Machine Learning (VU), Assignment 3.

## Overview

The project has two halves:

1. **A custom RL environment** (`breakout_engine.py`) with a Gym-style API (`environment_reset`,
   `step`, `state`). It models paddle movement, ball physics, wall and brick collisions, and a
   reward signal.
2. **A learning agent** (`monte_carlo_agent.py`) that estimates action-values from full-episode
   returns and improves its policy with ε-greedy exploration and ε-decay.

## Files

| File | What it does |
|------|--------------|
| `breakout_engine.py` | The `Breakout` environment: reset, step, state encoding, paddle/ball/brick collision logic and rewards. |
| `config_breakout.py` | Game parameters (grid, actions), hyper-parameters (ε, ε-decay, γ, rewards), the brick layouts, and the `Ball` / `Paddle` classes. |
| `monte_carlo_agent.py` | First-visit Monte Carlo Control agent: `select_action`, `learn`, `greedy_action`, with incremental Q-value updates. |
| `Experiment/Experiment_Setup_3.ipynb` | Training runs, evaluation, and result plots. |
| `ML_Assignment3_G12.pptx` | Final presentation. |

## Reward design

| Event | Reward |
|-------|--------|
| Each step | `-1` (encourages finishing quickly) |
| Brick hit | `+1` |
| Ball hits floor | `-2` |
| Paddle hit | `0` |

Three brick layouts are provided: `row5_compact`, `tshape7`, `rect10_2x5`.

## Running it

Requires Python 3.10+.

```bash
pip install -r requirements.txt
```

```python
from breakout_engine import Breakout
from monte_carlo_agent import MonteCarloAgent

env = Breakout(brick_layout="row5_compact")
agent = MonteCarloAgent(env, seed=0)
agent.learn(episodes=2000)
```

Or open `Experiment/Experiment_Setup_3.ipynb` to reproduce the experiments end to end.

## Method in one line

Tabular Monte Carlo Control: play whole episodes, average the discounted returns that follow each
(state, action) pair to estimate **Q(s, a)**, and act ε-greedily with respect to those estimates
while decaying ε over time.
