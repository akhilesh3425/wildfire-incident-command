# test_env.py
from env.wildfire_env import WildfireEnv
from env.models import Action, ActionType
from tasks.tasks_1_containment import TASK_1_CONFIG
from graders.grader_task1 import grade_task1

env = WildfireEnv(TASK_1_CONFIG)
obs = env.reset()
print(f"Reset OK — timestep: {obs.timestep}, burning cells: {sum(row.count(1) for row in obs.grid)}")

action = Action(division_id=0, crew_id=0, action_type=ActionType.SUPPRESS, target_cell=(4, 4))
obs, reward, done, info = env.step(action)
print(f"Step OK — reward: {reward.value:.3f}, containment: {info['containment_pct']}")

score = grade_task1(env.state())
print(f"Grade Task 1: {score}")