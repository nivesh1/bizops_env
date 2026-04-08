from typing import List, Tuple, Dict, Any
from models import Action, Observation, State, Reward, EmailItem
from reward import compute_reward
import random

class EmailTriageEnv:
    def __init__(self, email_dataset: List[EmailItem], batch_size: int = 5, max_steps: int = 20):
        self.email_dataset = email_dataset
        self.batch_size = batch_size
        self.max_steps = max_steps
        self._state: State = None

    def reset(self) -> Observation:
        """Returns the initial observation."""
        emails = random.sample(self.email_dataset, self.batch_size)
        self._state = State(
            emails=emails,
            task_id=f"task_{random.randint(1000, 9999)}",
            step_count=0
        )
        return self._get_observation()

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, Dict[str, Any]]:
        """Returns (observation, reward, done, info)."""
        reward = compute_reward(action, self._find_email(action.item_id))
        self._apply_action(action)
        self._state.step_count += 1
        done = self._is_done(action)
        obs = self._get_observation()
        info = {
            "step_count": self._state.step_count,
            "task_id": self._state.task_id,
            "action_taken": action.action_type,
            "reward": reward.value
        }
        return obs, reward, done, info

    def state(self) -> State:
        """Returns the current state."""
        return self._state

    def _get_observation(self) -> Observation:
    screen_text = f"Inbox — {len(self._state.emails)} emails | Step {self._state.step_count}"
    return Observation(
        screen_text=screen_text,
        # Use .dict() or vars() to ensure they are plain data, not complex objects
        items=[e.dict() if hasattr(e, 'dict') else vars(e) for e in self._state.emails]
    )

    def _compute_reward(self, action: Action) -> Reward:
        if action.action_type == "submit":
            return Reward(value=0.0, reason="Episode submitted")

        email = self._find_email(action.item_id)
        if email is None:
            return Reward(value=-0.5, reason="Invalid item_id — email not found")

        if action.action_type == "read":
            return Reward(value=0.1, reason="Read action — small reward for inspecting email")

        if action.action_type == "move":
            correct_folder = email.correct_folder
            chosen_folder = action.content
            if correct_folder == chosen_folder:
                return Reward(value=1.0, reason=f"Correct — moved to {chosen_folder}")
            else:
                return Reward(value=-1.0, reason=f"Wrong folder — expected {correct_folder}, got {chosen_folder}")

        if action.action_type == "reply":
            if email.needs_reply:
                return Reward(value=1.0, reason="Correct — email needed a reply")
            else:
                return Reward(value=-0.5, reason="Unnecessary reply — email did not need one")

        return Reward(value=0.0, reason="Unknown action")

    def _apply_action(self, action: Action) -> None:
        if action.action_type == "move":
            email = self._find_email(action.item_id)
            if email:
                email.assigned_folder = action.content

        elif action.action_type == "reply":
            email = self._find_email(action.item_id)
            if email:
                email.replied = True
                email.reply_content = action.content

    def _is_done(self, action: Action) -> bool:
        if action.action_type == "submit":
            return True
        if self._state.step_count >= self.max_steps:
            return True
        return False

    def _find_email(self, item_id: str) -> EmailItem | None:
        for email in self._state.emails:
            if email.id == item_id:
                return email
        return None