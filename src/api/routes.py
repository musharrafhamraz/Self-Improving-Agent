"""API routes"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Optional, List
from datetime import datetime
import uuid

from src.api.schemas import (
    RunRequest, RunResponse, JobStatusResponse, LessonResponse,
    StatsResponse, MessageResponse, JobResultResponse, IterationResponse
)
from src.core.models import TaskInput
from src.services.agent_service import AgentService
from src.services.memory_service import MemoryService

router = APIRouter(prefix="/api/v1", tags=["agent"])

# In-memory job store (use Redis/database in production)
jobs = {}


def run_agent_job(job_id: str, task_input: TaskInput):
    """Background task to run the agent"""
    try:
        jobs[job_id]["status"] = "running"
        
        agent = AgentService()
        result = agent.run(task_input)
        agent.close()
        
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["result"] = JobResultResponse(
            task=result.task_input.task,
            goal=result.task_input.goal,
            success_criteria=result.task_input.success_criteria,
            iterations=[
                IterationResponse(
                    iteration_number=it.iteration_number,
                    output=it.output,
                    critique=it.critique,
                    score=it.score,
                    improved=it.improved
                )
                for it in result.iterations
            ],
            best_output=result.best_output,
            final_score=result.final_score,
            stopped_reason=result.stopped_reason,
            lessons_learned=result.lessons_learned,
            score_progression=[it.score for it in result.iterations]
        )
        jobs[job_id]["completed_at"] = datetime.now()
    
    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)
        jobs[job_id]["completed_at"] = datetime.now()


@router.post("/run", response_model=RunResponse)
def create_run(request: RunRequest, background_tasks: BackgroundTasks):
    """Start a new agent run asynchronously"""
    job_id = str(uuid.uuid4())
    
    task_input = TaskInput(
        task=request.task,
        goal=request.goal,
        success_criteria=request.success_criteria,
        max_iterations=request.max_iterations,
        quality_threshold=request.quality_threshold
    )
    
    jobs[job_id] = {
        "job_id": job_id,
        "status": "pending",
        "result": None,
        "error": None,
        "created_at": datetime.now(),
        "completed_at": None
    }
    
    background_tasks.add_task(run_agent_job, job_id, task_input)
    
    return RunResponse(
        job_id=job_id,
        status="pending",
        message=f"Agent run started. Use /api/v1/jobs/{job_id} to check status."
    )


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
def get_job_status(job_id: str):
    """Get the status and result of a job"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobStatusResponse(**jobs[job_id])


@router.get("/jobs", response_model=List[JobStatusResponse])
def list_jobs(limit: int = 50):
    """List all jobs (most recent first)"""
    sorted_jobs = sorted(
        jobs.values(),
        key=lambda x: x["created_at"],
        reverse=True
    )
    return [JobStatusResponse(**job) for job in sorted_jobs[:limit]]


@router.get("/lessons", response_model=List[LessonResponse])
def get_lessons(task_type: Optional[str] = None, limit: int = 50):
    """Get active lessons from memory"""
    memory = MemoryService()
    
    if task_type:
        lessons = memory.get_lessons(task_type, limit=limit)
    else:
        lessons = memory.get_all_lessons()[:limit]
    
    memory.close()
    
    return [
        LessonResponse(
            id=lesson.id,
            task_type=lesson.task_type,
            content=lesson.content,
            created_at=lesson.created_at,
            score_delta=lesson.score_delta,
            times_applied=lesson.times_applied,
            active=lesson.active
        )
        for lesson in lessons
    ]


@router.delete("/lessons/{lesson_id}", response_model=MessageResponse)
def deactivate_lesson(lesson_id: str):
    """Deactivate a specific lesson"""
    memory = MemoryService()
    memory.deactivate_lesson(lesson_id)
    memory.close()
    
    return MessageResponse(message=f"Lesson {lesson_id} deactivated")


@router.delete("/lessons/task-type/{task_type}", response_model=MessageResponse)
def clear_task_type_lessons(task_type: str):
    """Deactivate all lessons for a specific task type"""
    memory = MemoryService()
    count = memory.clear_task_type(task_type)
    memory.close()
    
    return MessageResponse(
        message=f"Deactivated {count} lessons for task type '{task_type}'",
        count=count
    )


@router.get("/stats", response_model=StatsResponse)
def get_stats():
    """Get memory statistics"""
    memory = MemoryService()
    stats = memory.get_stats()
    memory.close()
    
    return StatsResponse(**stats)


@router.get("/task-types")
def get_task_types():
    """Get list of all task types with metrics"""
    memory = MemoryService()
    stats = memory.get_stats()
    memory.close()
    
    return {
        "task_types": [
            {
                "task_type": ts["task_type"],
                "run_count": ts["run_count"],
                "avg_score": ts["avg_score"]
            }
            for ts in stats["task_stats"]
        ]
    }
