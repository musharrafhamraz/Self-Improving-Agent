"""API request/response schemas"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class RunRequest(BaseModel):
    """Request schema for starting an agent run"""
    task: str
    goal: str
    success_criteria: str
    max_iterations: int = 5
    quality_threshold: float = 0.85


class RunResponse(BaseModel):
    """Response schema for run creation"""
    job_id: str
    status: str
    message: str


class IterationResponse(BaseModel):
    """Response schema for iteration data"""
    iteration_number: int
    output: str
    critique: str
    score: float
    improved: bool


class JobResultResponse(BaseModel):
    """Response schema for job result"""
    task: str
    goal: str
    success_criteria: str
    iterations: List[IterationResponse]
    best_output: str
    final_score: float
    stopped_reason: str
    lessons_learned: List[str]
    score_progression: List[float]


class JobStatusResponse(BaseModel):
    """Response schema for job status"""
    job_id: str
    status: str
    result: Optional[JobResultResponse] = None
    error: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class LessonResponse(BaseModel):
    """Response schema for lesson data"""
    id: str
    task_type: str
    content: str
    created_at: datetime
    score_delta: float
    times_applied: int
    active: bool


class TaskTypeResponse(BaseModel):
    """Response schema for task type data"""
    task_type: str
    run_count: int
    avg_score: float


class StatsResponse(BaseModel):
    """Response schema for statistics"""
    total_lessons: int
    total_runs: int
    task_stats: List[dict]


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    count: Optional[int] = None
