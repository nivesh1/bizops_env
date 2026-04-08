from models import Action, EmailItem, Reward


def compute_reward(action: Action, email: EmailItem | None) -> Reward:

    # Invalid action — email not found
    if action.action_type != "submit" and email is None:
        return Reward(value=-0.5, reason="Invalid item_id — email not found")

    # Submit action — neutral
    if action.action_type == "submit":
        return Reward(value=0.0, reason="Episode submitted")

    # Read action — small reward for inspecting before acting
    if action.action_type == "read":
        return Reward(value=0.1, reason="Read action — inspecting email before acting")

    # Move action — reward correct folder, penalize wrong
    if action.action_type == "move":
        correct_folder = email.correct_folder
        chosen_folder = action.content
        if correct_folder == chosen_folder:
            return Reward(value=1.0, reason=f"Correct — moved to {chosen_folder}")
        else:
            return Reward(value=-1.0, reason=f"Wrong folder — expected {correct_folder}, got {chosen_folder}")

    # Reply action — reward if needed, penalize if unnecessary
    if action.action_type == "reply":
        if email.needs_reply:
            return Reward(value=1.0, reason="Correct — email needed a reply")
        else:
            return Reward(value=-0.5, reason="Unnecessary reply — email did not need one")

    # Repeated action penalty — discourage infinite loops
    if email.replied and action.action_type == "reply":
        return Reward(value=-1.0, reason="Repeated reply — penalizing loop behavior")

    if email.assigned_folder and action.action_type == "move":
        return Reward(value=-0.5, reason="Email already moved — penalizing redundant action")

    return Reward(value=0.0, reason="Unknown action")