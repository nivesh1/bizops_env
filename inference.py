import os
from openai import OpenAI
from models import EmailItem
from env import EmailTriageEnv
from tasks import Task1MoveEmails, Task2ReadThenMove, Task3FullTriage, TASK_REGISTRY

# Read API credentials from environment variables
def get_client():
    token = os.environ.get("HF_TOKEN")
    if not token:
        raise ValueError("HF_TOKEN environment variable not set")
    return OpenAI(
        base_url="https://api-inference.huggingface.co/v1/",
        api_key=token
    )

SAMPLE_EMAILS = [
    EmailItem(id="e1", subject="Urgent: Server Down", sender="ops@company.com", body="Production server is down!", correct_folder="urgent", needs_reply=True),
    EmailItem(id="e2", subject="Team Lunch Friday", sender="hr@company.com", body="Join us for lunch this Friday.", correct_folder="social", needs_reply=False),
    EmailItem(id="e3", subject="Invoice #1234", sender="billing@vendor.com", body="Please find attached invoice.", correct_folder="finance", needs_reply=True),
    EmailItem(id="e4", subject="Newsletter", sender="news@medium.com", body="Top stories this week...", correct_folder="spam", needs_reply=False),
    EmailItem(id="e5", subject="Project Update", sender="pm@company.com", body="Here is the weekly project update.", correct_folder="work", needs_reply=False),
]

FOLDER_OPTIONS = ["urgent", "social", "finance", "spam", "work"]


def run_task(task_class, model_id: str) -> float:
    task = task_class(emails=SAMPLE_EMAILS)
    env = EmailTriageEnv(email_dataset=SAMPLE_EMAILS, batch_size=5, max_steps=20)
    obs = env.reset()

    for _ in range(20):
        # Build prompt for the model
        prompt = f"""
You are an email triage agent. Here is your current inbox:

{obs.screen_text}

Emails:
{chr(10).join([f"- id: {e['id']}, subject: {e['subject']}, sender: {e['sender']}, body: {e['body']}" for e in obs.items])}

Available folders: {FOLDER_OPTIONS}

Choose one action from:
- read <item_id>
- move <item_id> <folder>
- reply <item_id> <content>
- submit

Respond with exactly one action in the format above.
"""

        response = get_client().chat.completions.create(
            model=model_id,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=50
        )

        raw = response.choices[0].message.content.strip().lower()
        action = parse_action(raw)

        if action is None:
            continue

        obs, reward, done, info = env.step(action)
        print(f"Action: {raw} | Reward: {reward.value} | Reason: {reward.reason}")

        if done:
            break

    # Grade the final state
    final_state = env.state()
    score = task.grade(final_state)
    print(f"\nTask: {task.task_id} | Score: {score}")
    return score


def parse_action(raw: str):
    from models import Action
    try:
        parts = raw.strip().split()
        if parts[0] == "submit":
            return Action(action_type="submit")
        elif parts[0] == "read":
            return Action(action_type="read", item_id=parts[1])
        elif parts[0] == "move":
            return Action(action_type="move", item_id=parts[1], content=parts[2])
        elif parts[0] == "reply":
            content = " ".join(parts[2:])
            return Action(action_type="reply", item_id=parts[1], content=content)
    except Exception:
        return None


if __name__ == "__main__":
    model_id = "mistralai/Mistral-7B-Instruct-v0.3"
    print(f"Running baseline with model: {model_id}\n")

    scores = {}
    for task_id, task_class in TASK_REGISTRY.items():
        score = run_task(task_class, model_id)
        scores[task_id] = score

    print("\n=== Baseline Results ===")
    for task_id, score in scores.items():
        print(f"{task_id}: {score}")

    avg = sum(scores.values()) / len(scores)
    print(f"Average Score: {avg:.2f}")