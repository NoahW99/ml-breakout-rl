import random
"""
Config file for quick and easy access to game parameters
"""

GRID_WIDTH = 15
GRID_HEIGHT = 10
BRICK_WIDTH = 3
BRICK_HEIGHT = 1
PADDLE_WIDTH = 5  # not directly used at the moment
PADDLE_HALF = PADDLE_WIDTH // 2
MAX_PADDLE_SPEED = 2
ACTIONS = [-1, 0, 1]
START_DIRECTION_X = [-2, -1, 0, 1, 2]

# TODO: palace epsilon greedy and lambda decay parameters below !!

STEP_REWARD = -1
BRICK_HIT_REWARD = 1
FLOOR_REWARD = -2
PADDLE_HIT_REWARD = 0


EPSILON = 0.40
EPSILON_DECAY = 0.9995
EPSILON_MIN = 0.01
GAMMA = 0.95

"""
Brick Layouts
"""

LAYOUT_DICT = {
    "row5_compact": [
        {"x": 0, "y": 2}, {"x": 6, "y": 2}, {"x": 12, "y": 2},
        {"x": 3, "y": 3}, {"x": 9, "y": 3},
    ],

    "tshape7": [
        # top row of 5
        {"x": 0, "y": 2}, {"x": 3, "y": 2}, {"x": 6, "y": 2}, {"x": 9, "y": 2}, {"x": 12, "y": 2},
        # stem (2 bricks centered below)
        {"x": 6, "y": 3}, {"x": 6, "y": 4},
    ],

    "rect10_2x5": [
        {"x": 0, "y": 2}, {"x": 3, "y": 2}, {"x": 6, "y": 2}, {"x": 9, "y": 2}, {"x": 12, "y": 2},
        {"x": 0, "y": 3}, {"x": 3, "y": 3}, {"x": 6, "y": 3}, {"x": 9, "y": 3}, {"x": 12, "y": 3},
    ]
}
# parse all layout keys to a list, for later use in identifying layouts by list index --> row of 3 is at index 0, so layout_index = 0
LAYOUT_NAMES = list(LAYOUT_DICT.keys())

"""
Component Classes
"""


class Ball:
    def __init__(self, x, y):
        self.location_x = x
        self.location_y = y
        self.trajectory_x = random.choice(START_DIRECTION_X)
        self.trajectory_y = -1


class Paddle:
    def __init__(self, x, y):
        self.center_location = x
        self.location_y = y
        self.speed = 0
