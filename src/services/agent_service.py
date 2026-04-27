"""Main agent orchestration service"""

import uuid
from datetime import datetime
from typing import List
from src.core.models import TaskInput, Iteration, Lesson, RunResult
from src.core.prompts import PromptTemplates
from src.services.llm_service import LLMService
from src.services.memory_service import MemoryService


class AgentService:
    """Main agent orchestration service"""
    
    def __init__(self):
        self.llm = LLMService()
        self.memory = MemoryService()
    
    def run(self, task_input: TaskInput) -> RunResult:
        """Execute the agent run"""
        task_type = self._extract_task_type(task_input.task)
        
        # Retrieve lessons
        lessons = self.memory.get_lessons(task_type, limit=5)
        print(f"[MEMORY] Retrieved {len(lessons)} past lessons for task type '{task_type}'")
        
        # Inner loop: Generate → Critique → Improve
        iterations = self._inner_loop(task_input, lessons)
        
        if not iterations:
            return self._create_error_result(task_input)
        
        # Find best iteration
        best_iteration = max(iterations, key=lambda i: i.score)
        stopped_reason = (
            "quality_threshold_met" 
            if best_iteration.score >= task_input.quality_threshold 
            else "max_iterations_reached"
        )
        
        # Outer loop: Distill lessons
        new_lessons = self._outer_loop(task_input, iterations, task_type)
        print(f"[MEMORY] Wrote {len(new_lessons)} new lessons to memory")
        
        # Regression detection
        self._check_regression(task_type, best_iteration.score, new_lessons)
        
        # Save run history
        lesson_ids = [l.id for l in lessons]
        run_result = RunResult(
            task_input=task_input,
            iterations=iterations,
            best_output=best_iteration.output,
            final_score=best_iteration.score,
            stopped_reason=stopped_reason,
            lessons_learned=[l.content for l in new_lessons]
        )
        self.memory.write_run(run_result, lesson_ids)
        
        return run_result
    
    def _inner_loop(self, task_input: TaskInput, lessons: List[Lesson]) -> List[Iteration]:
        """Inner loop: Generate → Critique → Improve → Verify"""
        iterations = []
        
        # Format lessons
        lessons_text = (
            "\n".join([f"- {l.content}" for l in lessons])
            if lessons else "No past lessons."
        )
        
        # Generate initial output
        print("[GENERATE] Generating initial output...")
        prompt = PromptTemplates.GENERATE.format(
            task=task_input.task,
            goal=task_input.goal,
            success_criteria=task_input.success_criteria,
            lessons=lessons_text
        )
        current_output = self.llm.generate(prompt)
        
        if not current_output:
            return iterations
        
        # Iteration loop
        for i in range(task_input.max_iterations):
            iteration_num = i + 1
            print(f"[ITERATION {iteration_num}] Starting...")
            
            # Critique
            print(f"[CRITIQUE] Critiquing output...")
            critique_prompt = PromptTemplates.CRITIQUE.format(
                task=task_input.task,
                goal=task_input.goal,
                success_criteria=task_input.success_criteria,
                output=current_output
            )
            critique = self.llm.generate(critique_prompt)
            
            # Score
            print(f"[SCORE] Scoring output...")
            score_prompt = PromptTemplates.SCORE.format(
                task=task_input.task,
                goal=task_input.goal,
                success_criteria=task_input.success_criteria,
                output=current_output,
                critique=critique
            )
            score = self.llm.score_output(score_prompt)
            print(f"[SCORE] Score: {score:.2f}")
            
            # Save iteration
            iteration = Iteration(
                iteration_number=iteration_num,
                output=current_output,
                critique=critique,
                score=score,
                improved=(iteration_num > 1)
            )
            iterations.append(iteration)
            
            # Check stopping conditions
            if score >= task_input.quality_threshold:
                print(f"[ITERATION {iteration_num}] Quality threshold met!")
                break
            
            if iteration_num == task_input.max_iterations:
                print(f"[ITERATION {iteration_num}] Max iterations reached.")
                break
            
            # Improve
            print(f"[IMPROVE] Improving output based on critique...")
            improve_prompt = PromptTemplates.IMPROVE.format(
                task=task_input.task,
                goal=task_input.goal,
                success_criteria=task_input.success_criteria,
                previous_output=current_output,
                critique=critique
            )
            current_output = self.llm.generate(improve_prompt)
            
            if not current_output:
                break
        
        return iterations
    
    def _outer_loop(
        self, 
        task_input: TaskInput, 
        iterations: List[Iteration],
        task_type: str
    ) -> List[Lesson]:
        """Outer loop: Distill lessons from run"""
        print("[MEMORY] Distilling lessons from run...")
        
        # Format iteration history
        iteration_history = "\n".join([
            f"\nIteration {it.iteration_number}:\n"
            f"Output: {it.output[:200]}...\n"
            f"Critique: {it.critique[:200]}...\n"
            f"Score: {it.score:.2f}"
            for it in iterations
        ])
        
        score_history = " → ".join([f"{it.score:.2f}" for it in iterations])
        final_score = iterations[-1].score if iterations else 0.0
        first_score = iterations[0].score if iterations else 0.0
        
        # Distill lessons
        prompt = PromptTemplates.DISTILL_LESSONS.format(
            task_type=task_type,
            task=task_input.task,
            iteration_history=iteration_history,
            final_score=final_score,
            score_history=score_history
        )
        
        lesson_strings = self.llm.generate_json(prompt, [])
        if not isinstance(lesson_strings, list):
            lesson_strings = []
        
        # Create and save lessons
        lessons = []
        for content in lesson_strings:
            lesson = Lesson(
                id=str(uuid.uuid4()),
                task_type=task_type,
                content=content,
                created_at=datetime.now(),
                score_delta=(final_score - first_score),
                times_applied=0,
                active=True
            )
            self.memory.write_lesson(lesson)
            lessons.append(lesson)
        
        return lessons
    
    def _check_regression(
        self, 
        task_type: str, 
        new_score: float, 
        new_lessons: List[Lesson]
    ) -> bool:
        """Check for performance regression"""
        recent_scores = self.memory.get_recent_scores(task_type, n=5)
        
        if len(recent_scores) < 3:
            return False
        
        baseline = sum(recent_scores) / len(recent_scores)
        
        if new_score < (baseline - 0.10):
            print(
                f"[REGRESSION] Regression detected. "
                f"Score {new_score:.2f} vs baseline {baseline:.2f}. "
                f"Rolling back {len(new_lessons)} lessons."
            )
            
            for lesson in new_lessons:
                self.memory.deactivate_lesson(lesson.id)
            
            return True
        
        return False
    
    @staticmethod
    def _extract_task_type(task: str) -> str:
        """Extract task type from task string"""
        return "_".join(task.lower().split()[:3])
    
    @staticmethod
    def _create_error_result(task_input: TaskInput) -> RunResult:
        """Create error result"""
        return RunResult(
            task_input=task_input,
            iterations=[],
            best_output="",
            final_score=0.0,
            stopped_reason="error",
            lessons_learned=[]
        )
    
    def close(self):
        """Close resources"""
        self.memory.close()
