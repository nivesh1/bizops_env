from pydantic import BaseModel, Field
from typing import Optional, List, Literal

class EmailItem(BaseModel):
    id: str
    subject: str
    sender: str
    body: str
    correct_folder: Optional[str] = None
    needs_reply: bool = False
    assigned_folder: Optional[str] = None
    replied: bool = False
    reply_content: Optional[str] = None

class Action(BaseModel):
    action_type: Literal["read", "move", "reply", "submit"]
    item_id: Optional[str] = None
    content: Optional[str] = None

class Observation(BaseModel):
    # Change screen_text to be Optional so it doesn't throw a "Field required" error
    screen_text: Optional[str] = "No screen text provided" 
    echoed_message: Optional[str] = None
    items: Optional[list] = []
    # Add any other fields you saw in the error message
    reward: Optional[float] = 0.0

class State(BaseModel):
    emails: List[EmailItem]
    task_id: str
    step_count: int = 0

class Reward(BaseModel):
    value: float = Field(..., description="Reward value for the current step")
    reason: str = Field(..., description="Explanation of why this reward was given")


