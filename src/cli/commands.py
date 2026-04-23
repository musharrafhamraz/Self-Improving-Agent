"""CLI commands"""

import typer
from typing import Optional
from src.core.models import TaskInput
from src.services.agent_service import AgentService
from src.services.memory_service import MemoryService

app = typer.Typer()


@app.command()
def run(
    task: str,
    goal: str,
    success_criteria: str,
    max_iter: int = typer.Option(5, "--max-iter", help="Maximum iterations"),
    threshold: float = typer.Option(0.85, "--threshold", help="Quality threshold")
):
    """Run the self-improving agent on a task"""
    
    task_input = TaskInput(
        task=task,
        goal=goal,
        success_criteria=success_criteria,
        max_iterations=max_iter,
        quality_threshold=threshold
    )
    
    agent = AgentService()
    result = agent.run(task_input)
    agent.close()
    
    # Print results
    print("\n" + "=" * 60)
    print("=== RUN COMPLETE ===")
    print("=" * 60)
    print(f"Stopped reason: {result.stopped_reason}")
    print(f"Iterations: {len(result.iterations)}")
    print(f"Final score: {result.final_score:.2f}")
    
    score_progression = " → ".join([f"{it.score:.2f}" for it in result.iterations])
    print(f"Score progression: {score_progression}")
    
    print("\n" + "=" * 60)
    print("=== BEST OUTPUT ===")
    print("=" * 60)
    print(result.best_output)
    
    print("\n" + "=" * 60)
    print("=== LESSONS LEARNED ===")
    print("=" * 60)
    if result.lessons_learned:
        for i, lesson in enumerate(result.lessons_learned, 1):
            print(f"{i}. {lesson}")
    else:
        print("No lessons extracted.")
    
    print("\n")


@app.command(name="memory-list")
def memory_list(
    task_type: Optional[str] = typer.Option(None, "--task-type", help="Filter by task type")
):
    """List all active lessons"""
    
    mem = MemoryService()
    lessons = mem.get_all_lessons(task_type)
    mem.close()
    
    if not lessons:
        print("No active lessons found.")
        return
    
    print(f"\n{'=' * 80}")
    print(f"Active Lessons{f' for task type: {task_type}' if task_type else ''}")
    print(f"{'=' * 80}\n")
    
    for lesson in lessons:
        print(f"ID: {lesson.id}")
        print(f"Task Type: {lesson.task_type}")
        print(f"Content: {lesson.content}")
        print(f"Score Delta: {lesson.score_delta:.2f}")
        print(f"Created: {lesson.created_at}")
        print(f"{'-' * 80}\n")


@app.command(name="memory-clear")
def memory_clear(
    task_type: str = typer.Option(..., "--task-type", help="Task type to clear")
):
    """Deactivate all lessons for a task type"""
    
    mem = MemoryService()
    count = mem.clear_task_type(task_type)
    mem.close()
    
    print(f"Deactivated {count} lessons for task type '{task_type}'")


@app.command(name="memory-stats")
def memory_stats():
    """Show memory statistics"""
    
    mem = MemoryService()
    stats = mem.get_stats()
    mem.close()
    
    print(f"\n{'=' * 60}")
    print("=== MEMORY STATISTICS ===")
    print(f"{'=' * 60}\n")
    print(f"Total Active Lessons: {stats['total_lessons']}")
    print(f"Total Runs: {stats['total_runs']}")
    
    if stats['task_stats']:
        print(f"\n{'Task Type':<30} {'Avg Score':<12} {'Runs':<10}")
        print(f"{'-' * 60}")
        for task_stat in stats['task_stats']:
            print(f"{task_stat['task_type']:<30} {task_stat['avg_score']:<12.2f} {task_stat['run_count']:<10}")
    
    print("\n")


if __name__ == "__main__":
    app()
