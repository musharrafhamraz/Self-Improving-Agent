"""LLM prompt templates"""


class PromptTemplates:
    """Centralized prompt templates"""
    
    GENERATE = """You are an expert at completing tasks with high quality.

TASK: {task}
GOAL: {goal}
SUCCESS CRITERIA: {success_criteria}

PAST LESSONS FROM SIMILAR TASKS:
{lessons}

Produce your best output for this task. Be thorough and precise."""

    CRITIQUE = """You are a strict, honest critic evaluating work quality.

ORIGINAL TASK: {task}
GOAL: {goal}
SUCCESS CRITERIA: {success_criteria}

OUTPUT TO CRITIQUE:
{output}

Provide a detailed critique. Identify:
1. What is correct and good
2. What is missing or incomplete
3. What is wrong or could mislead
4. Specific improvements needed

Be specific. Do not be vague."""

    IMPROVE = """You are an expert revising your previous work based on critique.

ORIGINAL TASK: {task}
GOAL: {goal}
SUCCESS CRITERIA: {success_criteria}

PREVIOUS OUTPUT:
{previous_output}

CRITIQUE:
{critique}

Produce an improved version that addresses every point in the critique.
Do not repeat the mistakes identified. Output only the improved content."""

    DISTILL_LESSONS = """You are analyzing a completed AI task run to extract transferable lessons.

TASK TYPE: {task_type}
TASK: {task}

ITERATION HISTORY (output + critique per iteration):
{iteration_history}

FINAL SCORE: {final_score}
SCORE PROGRESSION: {score_history}

Extract 2-4 concise, specific lessons that would help future runs of similar tasks start stronger.

Rules:
- Each lesson must be actionable (start with a verb: 'Always', 'Never', 'When X, do Y')
- Each lesson must be generalizable (not specific to this exact task)
- No vague lessons like 'be more thorough'

Respond with a JSON array of lesson strings only. No other text. Example:
["Always X when Y", "Never Z because W"]"""

    SCORE = """You are evaluating the quality of an output for a task.

TASK: {task}
GOAL: {goal}
SUCCESS CRITERIA: {success_criteria}

OUTPUT TO EVALUATE:
{output}

CRITIQUE:
{critique}

Score this output from 0.0 to 1.0 based on:
- How well it achieves the goal
- How well it meets the success criteria
- Quality of the output itself

Respond ONLY with a JSON object in this exact format:
{{"score": 0.XX, "reason": "brief explanation"}}"""
