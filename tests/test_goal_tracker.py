
from src.goal_tracker import (
    init_goal_tracker,
    save_goal_progress,
    get_goal_history,
    get_latest_goal_progress
)

init_goal_tracker()

goal_id = "test_monthly_deficit"

save_goal_progress(
    goal_id=goal_id,
    goal_title="Eliminate monthly budget deficit",
    target=10500,
    achieved=5000,
    unit="INR"
)

save_goal_progress(
    goal_id=goal_id,
    goal_title="Eliminate monthly budget deficit",
    target=10500,
    achieved=9000,
    unit="INR"
)

history = get_goal_history(goal_id)
latest = get_latest_goal_progress(goal_id)

print("Total saved records:", len(history))
print("Historical progress:")

for record in history:
    print(record["achieved"])

print("Latest progress:", latest["achieved"])
