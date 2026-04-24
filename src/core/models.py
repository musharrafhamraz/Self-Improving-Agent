"""Data models for the agent system"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class TaskInput(BaseModel):
    task: str
    goal: str
    success_criteria: str
    max_iterations: int = 5
    quality_threshold: float = 0.85


class Iteration(BaseModel):
    iteration_number: int
    output: str
    critique: str
    score: float
    improved: bool


class Lesson(BaseModel):
    id: str
    task_type: str
    content: str
    created_at: datetime
    score_delta: float
    times_applied: int = 0
    active: bool = True


class RunResult(BaseModel):
    task_input: TaskInput
    iterations: List[Iteration]
    best_output: str
    final_score: float
    stopped_reason: str
    lessons_learned: List[str]
