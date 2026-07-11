from pydantic import BaseModel,Field
from typing import Literal


class Answer(BaseModel):
    answer: str
    confidence: float = Field(ge=0,le=1)
    reasoning: str
    source:Literal["deepseek"] = "deepseek"
