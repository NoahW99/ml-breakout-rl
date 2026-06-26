import random
from config_breakout import *

"""
Main Breakout class and engine.
Contains all game logic and (future) reward logic + MC Agent interface
Currently only runs in AI-written console renderer --> round_based_render.py
Not yet finished, but current features seem to work#
"""


class Breakout:

    # basic ass constructor
    def __init__(self, brick_layout, random_seed=None):

        self.brick_layout = LAYOUT_DICT[brick_layout]
        self.ball = Ball(GRID_WIDTH // 2, GRID_HEIGHT - 2)
        self.paddle = Paddle(GRID_WIDTH // 2, GRID_HEIGHT - 1)

        self.bricks = list(self.brick_layout)
        self.bricks_alive = [True] * len(self.brick_layout)
        self.bricks_left = len(self.bricks)
        self.layout_id = LAYOUT_NAMES.index(brick_layout)

    """
    ================== Helper functions ==================
    """

    def reset_ball(self):
        """
        Resets ball position / trajectory and paddle state --> called when ball collides with floor
        Used as per requirement together with reset_bricks in floor collision
        """
        self.ball = Ball(GRID_WIDTH // 2, GRID_HEIGHT - 2)
        self.ball.trajectory_y = -1
        self.ball.trajectory_x = random.choice(START_DIRECTION_X)

        self.paddle.speed = 0
        self.paddle.center_location = GRID_WIDTH // 2

    def reset_bricks(self):
        """
        Reactivate all bricks from the boolean list and reset number of bricks left
        """
        for i in range(len(self.bricks_alive)):
            self.bricks_alive[i] = True
        self.bricks_left = len(self.bricks_alive)

    def brick_index_at(self, x, y):
        """
        Identifies brick index at a specific coordinate,
        used to update state tracking lists after a collision at a specific coordinate
        x and y represent the coordinates of the ball
        """

        for i in range(len(self.bricks)):  # iterate over all bricks
            if not self.bricks_alive[i]:  # skip dead bricks
                continue
            brick_x = self.bricks[i]["x"]
            brick_y = self.bricks[i]["y"]

            if y == brick_y:  # check if y position matches, if not skip
                left_end = brick_x
                right_end = brick_x + BRICK_WIDTH - 1
                if x >= left_end and x <= right_end:
                    return i  # the actual brick index as per the list --> so we know which one to deactivate

        return -1

    def move_paddle(self, action):

        """
        - moves paddle based on action --> action -1, 0, 1
        - checks if speed is within bounds --> only updates speed if it is
        - checks if location is within bounds --> only updates location if it is
        """

        # new speed and location based on current action
        new_speed = self.paddle.speed + action

        # speed check
        if new_speed <= MAX_PADDLE_SPEED and new_speed >= -MAX_PADDLE_SPEED:
            self.paddle.speed = new_speed

        new_center_position = self.paddle.center_location + self.paddle.speed

        # location check
        if new_center_position - MAX_PADDLE_SPEED >= 0 and new_center_position + MAX_PADDLE_SPEED <= GRID_WIDTH - 1:
            self.paddle.center_location = new_center_position

    """
    ================== Game Collision logic ==================
    """

    def check_paddle_collision(self):

        """
        - checks if the ball hits the paddle
        - skips the entire method when the ball is not on the correct y-position
        - checks on which x position the paddle is hit by the ball, adjusts trajectory accordingly --> as per task requirement
        Paddle trajectories --> [-2, -1, 0, 1, 2]
        """

        # next potential ball position
        next_y = self.ball.location_y + self.ball.trajectory_y
        next_x = self.ball.location_x + self.ball.trajectory_x

        # y-position check
        if next_y != self.paddle.location_y:
            return 0

        # collision check
        if next_x <= self.paddle.center_location + PADDLE_HALF and next_x >= self.paddle.center_location - PADDLE_HALF:
            self.ball.trajectory_y *= -1
            # offset calculation --> where on the paddle did we hit --> turn into trajectory_
            offset = next_x - self.paddle.center_location
            self.ball.trajectory_x = offset

            return PADDLE_HIT_REWARD

        return 0

    def check_wall_collision(self):

        """
        - checks for roof collisions (based on next position) and inverts y-trajectory
        - checks for wall collisions (based on next position) and inverts x-trajectory
        - checks for floor collisions (based on next position) and calls reset_ball()
        """

        next_x = self.ball.location_x + self.ball.trajectory_x
        next_y = self.ball.location_y + self.ball.trajectory_y

        # Floor hit detection
        if next_y >= GRID_HEIGHT:
            self.reset_ball()
            self.reset_bricks()
            return FLOOR_REWARD

        # Roof hit detection
        if next_y < 0:
            self.ball.trajectory_y *= -1
            self.ball.location_y = 0 + self.ball.trajectory_y

        # Wall hit detection
        if next_x < 0:
            self.ball.trajectory_x *= -1
            self.ball.location_x = 0 + self.ball.trajectory_x
        elif next_x >= GRID_WIDTH:
            self.ball.trajectory_x *= -1
            self.ball.location_x = (GRID_WIDTH - 1) + self.ball.trajectory_x

        return 0

    def check_brick_collision(self):
        """
        Checks for a collision with a brick
        - if ball hits alive brick:
        - remove brick --> alive_list at index = false
        - flip y-trajectory
        - increase score
        :return reward
        """

        next_x = self.ball.location_x + self.ball.trajectory_x
        next_y = self.ball.location_y + self.ball.trajectory_y

        brick_index_check = self.brick_index_at(next_x, next_y)

        if brick_index_check != -1:
            self.bricks_alive[brick_index_check] = False  # kill brick
            self.bricks_left -= 1
            self.ball.trajectory_y *= -1
            return BRICK_HIT_REWARD

        return 0

    """
    =============== MC Agent Interface Section ===============
    """

    def state(self):
        """
        this function will contain the state readable for the MC Agent
        Contains:
        - ball location
        - ball trajectory
        - paddle parameters
        - alive bricks (bit_mask)
            - we use a bitmask as it is smaller, better to process and essentially the same as the bool list
        - brick layout_id
        """
        brick_bitmask = 0

        for i in range(len(self.bricks_alive)):
            if self.bricks_alive[i]:
                brick_bitmask |= (1 << i)

        return (
            self.ball.location_x,
            self.ball.location_y,
            self.ball.trajectory_x,
            self.ball.trajectory_y,
            self.paddle.center_location,
            self.paddle.speed,
            brick_bitmask,
            self.layout_id,
        )

    def environment_reset(self, new_layout=None, start_direction=None, random_seed=None):
        """
        Agent API Endpoint for resetting and modifying the enviroment
        Can:
        - change the layout
        - specify a specific start direction
        - change random seed (depricated functionality)
        """

        # check if a new random seed is chosen
        # if random_seed is not None:
        #    random.seed(random_seed)

        # check if a new layout is chosen
        if new_layout is not None:
            self.brick_layout = LAYOUT_DICT[new_layout]
            self.bricks = list(self.brick_layout)
            self.bricks_alive = [True] * len(self.brick_layout)
            self.bricks_left = len(self.bricks)
            self.layout_id = LAYOUT_NAMES.index(new_layout)
        else:
            self.reset_bricks()

        # reset ball
        self.reset_ball()

        # check if explicit start direction is given
        if start_direction is not None:
            self.ball.trajectory_x = start_direction

        return self.state()

    """
    =============== Main Game Loop Section ===============
    """

    def step(self, action):
        """
        performs a single step of the game
        - moves paddle based on user / MC Agent action
        - moves ball
        """
        # Start of reward calculation
        reward = STEP_REWARD
        done = False

        self.move_paddle(action)

        wall_reward = self.check_wall_collision()
        reward += wall_reward

        # TODO Bug: when FLOOR-REWARD is 0, floor collision is not detected
        if wall_reward == FLOOR_REWARD:
            return self.state(), reward, done

        reward += self.check_brick_collision()
        reward += self.check_paddle_collision()

        self.ball.location_x += self.ball.trajectory_x
        self.ball.location_y += self.ball.trajectory_y

        if self.bricks_left == 0:
            done = True

        return self.state(), reward, done
