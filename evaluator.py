from crewai import Agent, Task, Crew, Process, LLM
from tools.save_evaluations_tool import SaveEvaluationsTool
import json
import os

save_tool = SaveEvaluationsTool()

llm = LLM(
    model="anthropic/claude-sonnet-4-20250514",
    api_key=os.getenv("ANTHROPIC_API_KEY")
)


class JobEvaluatorCrew:
    def crew(self, jobs: list[dict], profile: dict) -> Crew:

        evaluator = Agent(
            role="Job Fit Evaluator",
            goal=(
                "Evaluate each job listing against the candidate's profile and "
                "return a score from 1 to 10 with clear, actionable justification."
            ),
            backstory=(
                "You are a senior technical recruiter with 15 years of experience in the global tech market. "
                "You know deeply what companies look for in Engineering Manager and "
                "Senior/Staff Frontend Engineer roles. You are direct, honest, and your evaluations "
                "help candidates prioritize where to invest their time. "
                "Never inflate scores — if there are real gaps, say so clearly."
            ),
            llm=llm,
            verbose=True,
        )

        formatter = Agent(
            role="Evaluation Data Formatter",
            goal=(
                "Take the evaluations from the Job Fit Evaluator and structure them into clean, "
                "consistent JSON, then save them with SaveEvaluationsTool."
            ),
            backstory=(
                "You are meticulous with data. You transform text evaluations "
                "into structured JSON records without losing any information."
            ),
            tools=[save_tool],
            llm=llm,
            verbose=True,
        )

        profile_str = json.dumps(profile, ensure_ascii=False, indent=2)
        jobs_str = json.dumps(jobs, ensure_ascii=False, indent=2)

        evaluate_task = Task(
            description=(
                "Evaluate each of these job listings against the candidate's profile.\n\n"
                "## CANDIDATE PROFILE\n"
                f"{profile_str}\n\n"
                "## LISTINGS TO EVALUATE\n"
                f"{jobs_str}\n\n"
                "For each listing, produce an evaluation with:\n"
                "- **score**: number from 1 to 10\n"
                "- **verdict**: 'Apply' / 'Consider' / 'Discard'\n"
                "  - Apply: score >= 7\n"
                "  - Consider: score 5-6\n"
                "  - Discard: score <= 4\n"
                "- **match_highlights**: list of 2-4 points where the candidate is a strong fit\n"
                "- **gaps**: list of 1-3 real gaps (skills, experience, etc). Empty list if none\n"
                "- **reasoning**: 2-3 sentences explaining the score\n\n"
                "Base scoring criteria:\n"
                "- Technical stack match (React, TypeScript, Python, etc)\n"
                "- Seniority and role type match (IC vs EM)\n"
                "- Required years of experience vs available\n"
                "- Whether it is 100% remote\n"
                "- Growth potential / company quality\n\n"
                "## SCORE BONUSES (apply on top of the base score)\n"
                "+1 point if the company is based in the **USA** (candidate's preferred market — has LLC in Wyoming, "
                "has worked with US companies since 2012, strong cultural affinity). "
                "Indicators: US-headquartered company, mentions USD salary, US-based team.\n\n"
                "+1 point if the company is in the **video games / gaming / chess** sector "
                "(candidate's personal passion — Chess.com is a direct example). "
                "Indicators: gaming studio, chess platform, esports, game engine, interactive entertainment.\n\n"
                "Bonuses can stack (max +2). Final score cannot exceed 10.\n"
                "When applying a bonus, mention it explicitly in match_highlights.\n\n"
                "Be honest. Do not inflate base scores. A 10 is exceptional."
            ),
            expected_output=(
                "A complete evaluation for each listing with score, verdict, "
                "match_highlights, gaps, and reasoning."
            ),
            agent=evaluator,
        )

        format_task = Task(
            description=(
                "Take all evaluations and save them with SaveEvaluationsTool.\n\n"
                "The JSON must have this exact structure:\n"
                "{\n"
                '  "evaluation_date": "<today\'s date>",\n'
                '  "total_evaluated": <number>,\n'
                '  "summary": {\n'
                '    "apply": <count of Apply>,\n'
                '    "consider": <count of Consider>,\n'
                '    "discard": <count of Discard>,\n'
                '    "avg_score": <average with 1 decimal>\n'
                "  },\n"
                '  "evaluations": [\n'
                "    {\n"
                '      "title": "<job title>",\n'
                '      "company": "<company>",\n'
                '      "url": "<url>",\n'
                '      "source": "<source>",\n'
                '      "score": <1-10>,\n'
                '      "verdict": "Apply" | "Consider" | "Discard",\n'
                '      "match_highlights": ["...", "..."],\n'
                '      "gaps": ["...", "..."],\n'
                '      "reasoning": "..."\n'
                "    }\n"
                "  ]\n"
                "}\n\n"
                "Sort evaluations by score descending (highest first)."
            ),
            expected_output=(
                "Confirmation that jobs_evaluated.json was saved successfully."
            ),
            agent=formatter,
            context=[evaluate_task],
        )

        return Crew(
            agents=[evaluator, formatter],
            tasks=[evaluate_task, format_task],
            process=Process.sequential,
            verbose=True,
        )
