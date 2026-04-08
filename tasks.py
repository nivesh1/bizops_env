from typing import List
from models import EmailItem, Action, State

class Task:
    def __init__(self, task_id: str, description: str, difficulty: str, emails: List[EmailItem]):
        self.task_id = task_id
        self.description = description
        self.difficulty = difficulty
        self.emails = emails

    def grade(self, state: State) -> float:
        raise NotImplementedError


class Task1MoveEmails(Task):
    """
    EASY: Move all emails to the correct folder.
    Score = fraction of emails correctly moved.
    """
    def __init__(self, emails: List[EmailItem]):
        super().__init__(
            task_id="task_1",
            description="Move all emails to their correct folder.",
            difficulty="easy",
            emails=emails
        )

    def grade(self, state: State) -> float:
        correct = sum(
            1 for email in state.emails
            if email.assigned_folder == email.correct_folder
        )
        return round(correct / len(state.emails), 2)


class Task2ReadThenMove(Task):
    """
    MEDIUM: Read each email first, then move to correct folder.
    Score = fraction correctly moved, with penalty if email was never read.
    """
    def __init__(self, emails: List[EmailItem]):
        super().__init__(
            task_id="task_2",
            description="Read each email before moving it to the correct folder.",
            difficulty="medium",
            emails=emails
        )

    def grade(self, state: State) -> float:
        scores = []
        for email in state.emails:
            moved_correctly = email.assigned_folder == email.correct_folder
            was_read = email.assigned_folder is not None  # proxy: acted upon means read
            if moved_correctly and was_read:
                scores.append(1.0)
            elif moved_correctly and not was_read:
                scores.append(0.5)  # partial credit
            else:
                scores.append(0.0)
        return round(sum(scores) / len(scores), 2)


class Task3FullTriage(Task):
    """
    HARD: Read emails, move to correct folder, and reply to those that need a reply.
    Score = average of move accuracy + reply accuracy.
    """
    def __init__(self, emails: List[EmailItem]):
        super().__init__(
            task_id="task_3",
            description="Read, move to correct folder, and reply to emails that need a reply.",
            difficulty="hard",
            emails=emails
        )

    def grade(self, state: State) -> float:
        move_scores = []
        reply_scores = []

        for email in state.emails:
            # Move scoring
            if email.assigned_folder == email.correct_folder:
                move_scores.append(1.0)
            else:
                move_scores.append(0.0)

            # Reply scoring
            if email.needs_reply:
                reply_scores.append(1.0 if email.replied else 0.0)
            else:
                # Penalize unnecessary replies
                reply_scores.append(0.0 if email.replied else 1.0)

        move_accuracy = sum(move_scores) / len(move_scores)
        reply_accuracy = sum(reply_scores) / len(reply_scores)

        return round((move_accuracy + reply_accuracy) / 2, 2)


# Task registry — easy to look up by task_id
TASK_REGISTRY = {
    "task_1": Task1MoveEmails,
    "task_2": Task2ReadThenMove,
    "task_3": Task3FullTriage,
}