"""Two experimental versions of the CODING round generator, to find out why today's makes mistakes. Both take
generate_round's arguments and return its shape, so generate.py can swap them in. The app uses neither.

    generate_thinking   today's single call, unchanged except that the writer THINKS first.
    generate_split      the same guidance divided over smaller calls, all thinking:
                            plan (both questions) -> write (one call each) -> solve and explain (one call each)

thinking vs today shows what thinking does; split vs thinking shows what splitting does. So split gets no
guidance that today's prompt doesn't have, even where better guidance would obviously help.

Free check with stubbed models, from server/ (--prompts also prints every prompt split sends):
    .venv/Scripts/python.exe -m evals.variants
"""
from __future__ import annotations

import argparse
import asyncio
import json
import time
from typing import Literal

from pydantic import BaseModel, Field, field_validator
from pydantic_ai import Agent
from pydantic_ai.settings import ModelSettings
from pydantic_ai.usage import UsageLimits

from grading import grader_model
from simulation import (
    CODING_EXAMPLE_COUNT,
    _CodingExample,
    _GeneratedQuestionBase,
    example_check_agent,
    generate_round,
    log_run,
    render_constraints,
    render_examples,
    render_statement,
    round_agent,
)

# The same level the app's example checker uses. Gemini counts thinking tokens as output, so max_tokens is
# a runaway cap well above the 4000 the writer has today.
THINKING_SETTINGS = ModelSettings(max_tokens=12000, thinking="medium")


# --- VERSION A: TODAY'S CALL, THINKING --------------------------------------------------------
async def generate_thinking(
    job: dict, round_type, candidate_background: str = "", recent_questions: list[dict] | None = None
) -> list[dict]:
    with round_agent.override(model_settings=THINKING_SETTINGS):
        return await generate_round(job, round_type, candidate_background, recent_questions)


# --- VERSION B: SPLIT -------------------------------------------------------------------------
# The coding round's question_guidance, each sentence given to the step it's about. Copied from the DB row, which
# is what the app and the baseline use: on 2026-12-16 it was older than data/questions.json and still asked for
# the signature and constraints inside the text. The newer wording would be a second difference between versions.
# Left out: how to describe approaches "in each brief", since this call stopped writing briefs.
ROUND_INTRO = "A technical coding round with leetcode-style data-structure and algorithm problems."
COMPANY_GUIDANCE = (
    "Where it fits naturally, dress a problem in the company's domain, but keep it a standard, well-defined "
    "algorithm problem solvable in about 20 minutes."
)
PLAN_GUIDANCE = (
    f"{ROUND_INTRO} Choose the problems so the first is easier than the second, calibrated to the candidate's "
    "level (entry: easy then easy-to-medium; mid: medium; senior: medium then medium-to-hard). The problems "
    "must exercise different core data structures or algorithmic techniques from each other. Choose each "
    "technique deliberately, across the full breadth of a typical coding interview, and prefer a less obvious "
    f"technique over the first one the company's domain suggests. {COMPANY_GUIDANCE}"
)
WRITE_GUIDANCE = (
    f"{ROUND_INTRO} {COMPANY_GUIDANCE} The question's text must be a complete, self-contained problem "
    "statement in plain text (no markdown headings): the task, the function signature, and the constraints. "
    "Do NOT write examples in the text: give exactly two in the question's example_inputs field instead "
    "(they are shown to the candidate after the text), each small enough to work out by hand. Problems are "
    "LANGUAGE-AGNOSTIC: the candidate codes in whatever language they choose, regardless of the company's "
    "tech stack. Never name, require, or suggest a programming language, and never write the signature in "
    "one language's syntax; give it neutrally, as functionName(paramName: "
    "plain-English description of its type) -> plain-English description of the return type."
)


def describe(base: type[BaseModel], field: str) -> str:
    """A field's description in today's output type, so both versions ask for that field in the same words."""
    return base.model_fields[field].description


class PlannedQuestion(BaseModel):
    technique: str = Field(description=describe(_GeneratedQuestionBase, "technique"))
    known_problem: str = Field(description="the well-known problem this question is a version of, or 'none'")
    difficulty: Literal["easy", "easy-to-medium", "medium", "medium-to-hard"]
    setting: str = Field(description="one line on how the problem is dressed in the company's domain, or "
                                     "'none' where it doesn't fit naturally")


class RoundPlan(BaseModel):
    questions: list[PlannedQuestion] = Field(min_length=2, max_length=2,
                                             description="exactly 2 questions, in the order they will be asked")


class WrittenQuestion(BaseModel):
    text: str = Field(description=describe(_GeneratedQuestionBase, "text"))
    signature: str = Field(min_length=1, description=describe(_GeneratedQuestionBase, "signature"))
    constraints: list[str] = Field(min_length=1, description=describe(_GeneratedQuestionBase, "constraints"))
    title: str = Field(description=describe(_GeneratedQuestionBase, "title"))
    example_inputs: list[str] = Field(
        min_length=CODING_EXAMPLE_COUNT, max_length=CODING_EXAMPLE_COUNT,
        description=f"exactly {CODING_EXAMPLE_COUNT} example inputs, shown to the candidate after the text. "
                    f"Each is {describe(_CodingExample, 'input')}",
    )

    @field_validator("example_inputs")
    @classmethod
    def _inputs_are_json_objects(cls, values: list[str]) -> list[str]:
        for value in values:
            if not isinstance(json.loads(value), dict):
                raise ValueError("each input must be a JSON object mapping parameter names to values")
        return values


# Today's writer instructions, minus the paragraph on candidate backgrounds (coding rounds don't use one).
plan_agent = Agent(
    grader_model,
    output_type=RoundPlan,
    instructions=(
        "You plan the questions for one round of a realistic mock interview at a specific company. Another "
        "writer turns each plan into the full question. The round guidance says what the round contains; "
        "follow it exactly, in its order. Tailor every question to this company and job using the job "
        "summary, and calibrate difficulty to the candidate's level. Do not invent facts about the company "
        "beyond what the summary states."
    ),
    model_settings=THINKING_SETTINGS,
)

write_agent = Agent(
    grader_model,
    output_type=WrittenQuestion,
    instructions=(
        "You write ONE question for a round of a realistic mock interview at a specific company, from its "
        "plan. The plan says which technique the question exercises, the known problem it is a version of, "
        "its difficulty and its setting; follow it exactly. Tailor the question to this company and job "
        "using the job summary. Do not invent facts about the company beyond what the summary states."
    ),
    model_settings=THINKING_SETTINGS,
)


def job_section(job: dict) -> str:
    """The job as today's prompt lays it out."""
    return (
        f"COMPANY: {job['company']}\n"
        f"JOB TITLE: {job['title']}\n"
        f"CANDIDATE LEVEL: {job['level']} ({job['level_name']})\n"
        f"JOB SUMMARY: {job['summary']}\n\n"
    )


def build_plan_prompt(job: dict, round_type, recent_questions: list[dict] | None) -> str:
    recent_section = ""
    if recent_questions:
        recent_lines = "\n".join(f"- {q['title']}: {q['text_excerpt']}" for q in recent_questions)
        recent_section = (
            f"\n\nRECENTLY ASKED (this candidate's last {round_type.name} rounds):\n{recent_lines}\n"
            "Identify the underlying technique of each. Plan questions whose core technique differs "
            "from all of them, not the same technique re-skinned in a new domain."
        )
    return (
        f"{job_section(job)}ROUND: {round_type.name}\nROUND GUIDANCE: {PLAN_GUIDANCE}{recent_section}\n\n"
        f"Plan exactly {round_type.plan_size} question(s)."
    )


def build_write_prompt(job: dict, round_type, plan: PlannedQuestion) -> str:
    return (
        f"{job_section(job)}ROUND: {round_type.name}\nROUND GUIDANCE: {WRITE_GUIDANCE}\n\n"
        f"QUESTION PLAN:\n"
        f"Technique: {plan.technique}\n"
        f"Known problem: {plan.known_problem}\n"
        f"Difficulty: {plan.difficulty}\n"
        f"Setting: {plan.setting}\n\n"
        "Write this one question."
    )


async def solve_examples(written: WrittenQuestion) -> tuple[list[dict], str]:
    """The app's example checker with the prompt check_examples gives it, but its result and explanation are
    always used, since no one else has written any. Returns the examples and the statement's missing rule."""
    question = written.model_dump()
    inputs = "\n".join(f"{i}. {value}" for i, value in enumerate(written.example_inputs, start=1))
    prompt = (
        f"PROBLEM:\n{render_statement(question)}\n\n{render_constraints(written.constraints)}\n\n"
        f"EXAMPLE INPUTS (JSON objects of the arguments, in order):\n{inputs}"
    )
    started = time.perf_counter()
    result = await example_check_agent.run(prompt, usage_limits=UsageLimits(request_limit=3))
    log_run("example_check", result, started)

    examples = []
    for value, solved in zip(written.example_inputs, result.output.examples):
        examples.append({"input": value, "explanation": solved.explanation, "result": solved.result})
    return examples, result.output.missing_rule.strip()


async def write_question(job: dict, round_type, plan: PlannedQuestion) -> dict:
    """Write one planned question and solve its examples. A statement missing a rule is rewritten once, with
    what was missing as feedback; a second miss is kept, as today."""
    prompt = build_write_prompt(job, round_type, plan)
    feedback = ""
    for _ in range(2):
        started = time.perf_counter()
        result = await write_agent.run(prompt + feedback, usage_limits=UsageLimits(request_limit=3))
        log_run(f"round_write[{round_type.slug}]", result, started)
        written = result.output
        examples, missing_rule = await solve_examples(written)
        if not missing_rule:
            break
        feedback = (
            "\n\nA previous draft of this question was rejected because its statement left out a rule needed "
            f"to work out its results:\n- {written.title}: {missing_rule}\n"
            "Every coding task must define its conditions exactly, in the text itself."
        )

    # the keys generate_round returns, plus the plan, to compare with what the judge says was written
    question = written.model_dump(exclude={"example_inputs"})
    question.update(technique=plan.technique, approach="", examples=examples, type_slug="coding",
                    plan=plan.model_dump())
    question["text"] = (f"{render_statement(question)}\n\n{render_examples(examples)}"
                        f"\n\n{render_constraints(question['constraints'])}")
    return question


async def generate_split(
    job: dict, round_type, candidate_background: str = "", recent_questions: list[dict] | None = None
) -> list[dict]:
    """`candidate_background` is accepted to match generate_round and ignored: coding rounds never get one."""
    started = time.perf_counter()
    result = await plan_agent.run(build_plan_prompt(job, round_type, recent_questions),
                                  usage_limits=UsageLimits(request_limit=3))
    log_run(f"round_plan[{round_type.slug}]", result, started)
    plans = result.output.questions
    return list(await asyncio.gather(*(write_question(job, round_type, plan) for plan in plans)))


# --- FREE CHECK -------------------------------------------------------------------------------
async def check_with_stubs(show_prompts: bool) -> None:
    """Runs both versions on scripted models: no LLM calls. Reads the round and question types from the DB."""
    from pydantic_ai.messages import ModelResponse, ToolCallPart
    from pydantic_ai.models.function import FunctionModel
    from pydantic_ai.profiles import ModelProfile

    from evals.generate import load_jobs
    from tools.rounds import get_round_type_by_slug

    round_type = await get_round_type_by_slug("coding")
    job = load_jobs()["mid"][0]
    recent = [{"title": "Old Question", "text_excerpt": "Find the pair that sums to target."}]
    prompts = []      # (step, prompt) in call order
    seen_settings = []  # (thinking, max_tokens) the writer was sent, for version A

    def answer(info, output: dict) -> ModelResponse:
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, output)])

    def prompt_text(messages) -> str:
        return messages[-1].parts[-1].content

    def plan_stub(messages, info):
        prompts.append(("plan", prompt_text(messages)))
        return answer(info, {"questions": [
            {"technique": name, "known_problem": "none", "difficulty": "medium", "setting": "none"}
            for name in ("ALPHA", "BETA")]})

    def write_stub(messages, info):
        prompt = prompt_text(messages)
        prompts.append(("write", prompt))
        name = "ALPHA" if "Technique: ALPHA" in prompt else "BETA"
        draft = "SECOND" if "previous draft" in prompt else "FIRST"
        return answer(info, {"text": f"{name} {draft} task.", "signature": "f(n: integer) -> integer",
                             "constraints": ["n is positive"], "title": name,
                             "example_inputs": ['{"n": 1}', '{"n": 2}']})

    def solve_stub(messages, info):
        prompt = prompt_text(messages)
        prompts.append(("solve", prompt))
        missing = "what n means" if "BETA FIRST" in prompt else ""
        return answer(info, {"missing_rule": missing, "examples": [
            {"explanation": "Solved one.", "result": "10"}, {"explanation": "Solved two.", "result": "20"}]})

    def round_stub(messages, info):
        # pydantic-ai moves `thinking` from the settings to the request parameters
        seen_settings.append((info.model_request_parameters.thinking, info.model_settings["max_tokens"]))
        example = {"input": '{"n": 1}', "explanation": "Writer.", "result": "10"}
        question = {"technique": "t", "text": "Task.", "signature": "f(n: integer) -> integer",
                    "constraints": ["n is positive"], "title": "Title", "approach": "a", "type_slug": "coding",
                    "examples": [example, example]}
        return answer(info, {"questions": [question, question]})

    # 1. split: order, retry of the incomplete question only, the solver's answers used, recent rounds shown
    with (plan_agent.override(model=FunctionModel(plan_stub)),
          write_agent.override(model=FunctionModel(write_stub)),
          example_check_agent.override(model=FunctionModel(solve_stub))):
        split = await generate_split(job, round_type, recent_questions=recent)
    assert [q["title"] for q in split] == ["ALPHA", "BETA"]
    assert split[0]["text"].startswith("ALPHA FIRST") and split[1]["text"].startswith("BETA SECOND")
    steps = [step for step, _ in prompts]
    assert (steps.count("plan"), steps.count("write"), steps.count("solve")) == (1, 3, 3)
    assert [e["result"] for e in split[0]["examples"]] == ["10", "20"]
    assert split[0]["examples"][1]["explanation"] == "Solved two."
    assert "Old Question" in prompts[0][1]
    assert not any("Old Question" in prompt for step, prompt in prompts if step != "plan")

    # 2. thinking: the writer gets the new settings, and only inside this version
    thinking_model = FunctionModel(round_stub, profile=ModelProfile(supports_thinking=True))
    with (round_agent.override(model=thinking_model),
          example_check_agent.override(model=FunctionModel(solve_stub))):
        thinking = await generate_thinking(job, round_type, recent_questions=recent)
        await generate_round(job, round_type, recent_questions=recent)
    assert seen_settings == [("medium", 12000), (None, 4000)], seen_settings

    # 3. both return every key the rest of the evals read
    assert set(thinking[0]) <= set(split[0]), set(thinking[0]) - set(split[0])

    if show_prompts:
        for step, prompt in prompts:
            print(f"\n===== {step} =====\n{prompt}")
    print("ok")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompts", action="store_true", help="print the prompts split sends")
    asyncio.run(check_with_stubs(parser.parse_args().prompts))
