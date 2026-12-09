from pydantic import BaseModel, Field


class HintRequest(BaseModel):
    problem_statement: str = Field(min_length=1)
    code: str = ""
    question: str = Field(min_length=1)


class HintResponse(BaseModel):
    hint: str