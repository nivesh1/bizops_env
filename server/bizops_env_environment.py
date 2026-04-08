# ... (copyright header)

from uuid import uuid4
from openenv.core.env_server.interfaces import Environment
from openenv.core.env_server.types import State

# Fixed imports to match your models.py
try:
    from models import Action, Observation
except ImportError:
    from ..models import Action, Observation


class BizopsEnvironment(Environment):
    # (SUPPORTS_CONCURRENT_SESSIONS remains True)
    SUPPORTS_CONCURRENT_SESSIONS: bool = True

    def __init__(self):
        self._state = State(episode_id=str(uuid4()), step_count=0)
        self._reset_count = 0

    def reset(self) -> Observation:  # Changed to Observation
        self._state = State(episode_id=str(uuid4()), step_count=0)
        self._reset_count += 1

        # IMPORTANT: Ensure these field names match your models.py exactly
        return Observation(
            echoed_message="Bizops Env environment ready!",
            message_length=0,
            done=False,
            reward=0.0,
        )

    def step(self, action: Action) -> Observation:  # Changed to Action and Observation
        self._state.step_count += 1

        # Using 'message' because that is what your logic expects
        message = action.message 
        length = len(message)

        reward = length * 0.1

        return Observation(
            echoed_message=message,
            message_length=length,
            done=False,
            reward=reward,
            metadata={"original_message": message, "step": self._state.step_count},
        )

    @property
    def state(self) -> State:
        return self._state