# baseline/run_baseline.py
"""
Baseline agent for Wildfire ICS OpenEnv.
Uses OpenAI GPT-4o to decide actions each step.
Runs all 3 tasks and prints final graded scores.
"""

import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()
from env.wildfire_env import WildfireEnv
from env.models import Action, ActionType
from tasks.tasks_1_containment import TASK_1_CONFIG
from tasks.task_2_assest_protection import TASK_2_CONFIG
from tasks.task_3_multi_front import TASK_3_CONFIG
from graders.grader_task1 import grade_task1
from graders.grader_task2 import grade_task2
from graders.grader_task3 import grade_task3


# ── OpenAI client ─────────────────────────────────────────────────────────────
client = OpenAI()   # reads OPENAI_API_KEY from environment automatically


# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """
You are an Incident Commander controlling a wildfire simulation.
Each turn you receive a JSON observation and must return EXACTLY one JSON action.

Grid cell states: 0=Clear, 1=Burning, 2=Burnt, 3=Firebreak
Divisions: 0=A (rows 0-9, cols 0-9), 1=B (rows 0-9, cols 10-19),
           2=C (rows 10-19, cols 0-9), 3=D (rows 10-19, cols 10-19)
Each division has crew_id 0 and crew_id 1.

Action types:
  SUPPRESS   – extinguish a burning cell (target must be state=1)
  FIREBREAK  – clear a cell to block spread (target must be state=0)
  MOVE       – reposition a crew to a new cell
  HOLD       – stay in place (penalised if fire is nearby, avoid this)

Strategy tips:
  - Prioritise SUPPRESS on cells adjacent to assets or division borders
  - Use FIREBREAK to create a buffer ahead of the fire front
  - Never HOLD if burning cells are adjacent to the crew position
  - In Task 3, always keep at least 1 crew active per division

Return ONLY valid JSON matching this schema, no extra text:
{
  "division_id": <0-3>,
  "crew_id": <0 or 1>,
  "action_type": <"SUPPRESS"|"FIREBREAK"|"MOVE"|"HOLD">,
  "target_cell": [<row>, <col>]
}
""".strip()


# ── Ask GPT for one action ────────────────────────────────────────────────────
def get_action(obs_dict: dict, task_hint: str) -> Action:
    user_msg = f"Task: {task_hint}\n\nObservation:\n{json.dumps(obs_dict, indent=2)}"

    response = client.chat.completions.create(
        model="gpt-4o",
        temperature=0.2,
        max_tokens=256,
        response_format={"type": "json_object"},   # forces valid JSON output
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": user_msg},
        ],
    )

    raw = response.choices[0].message.content.strip()
    data = json.loads(raw)

    return Action(
        division_id=data["division_id"],
        crew_id=data["crew_id"],
        action_type=ActionType(data["action_type"]),
        target_cell=tuple(data["target_cell"]),
    )


# ── Run one full episode ──────────────────────────────────────────────────────
def run_episode(config: dict, grader, task_name: str) -> float:
    env = WildfireEnv(config)
    obs = env.reset()
    done = False
    step = 0

    print(f"\n{'='*55}")
    print(f"  {task_name}  (max {config['max_steps']} steps)")
    print(f"{'='*55}")

    while not done:
        obs_dict = {
            "timestep": obs.timestep,
            "wind": obs.wind.model_dump(),
            "containment_pct": obs.containment_pct,
            "burning_cells": [
                [r, c]
                for r, row in enumerate(obs.grid)
                for c, val in enumerate(row)
                if val == 1
            ][:30],   # cap at 30 to keep prompt short
            "crew_positions": [c.model_dump() for c in obs.crew_positions],
            "assets_at_risk": [a.model_dump() for a in obs.assets_at_risk],
        }

        try:
            action = get_action(obs_dict, task_name)
        except Exception as e:
            print(f"  Step {obs.timestep}: action parse error ({e}), using HOLD fallback")
            action = Action(
                division_id=0, crew_id=0,
                action_type=ActionType.HOLD,
                target_cell=(0, 0),
            )

        obs, reward, done, info = env.step(action)
        step += 1

        print(
            f"  Step {step:02d} | "
            f"div={action.division_id} crew={action.crew_id} "
            f"{action.action_type.value:<10} @ {list(action.target_cell)} | "
            f"reward={reward.value:+.3f}  containment={info['containment_pct']:.2%}"
        )

    final_score = grader(env.state())
    print(f"\n  ✅  Final Score: {final_score:.4f}")
    return final_score


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    results = {}

    results["task_1"] = run_episode(TASK_1_CONFIG, grade_task1, "Task 1 — Single Front Containment")
    results["task_2"] = run_episode(TASK_2_CONFIG, grade_task2, "Task 2 — Asset Protection")
    results["task_3"] = run_episode(TASK_3_CONFIG, grade_task3, "Task 3 — Multi-Front Outbreak")

    print(f"\n{'='*55}")
    print("  FINAL RESULTS")
    print(f"{'='*55}")
    for task, score in results.items():
        bar = "█" * int(score * 20)
        print(f"  {task}: {score:.4f}  {bar}")
    print(f"\n  Average: {sum(results.values())/3:.4f}")