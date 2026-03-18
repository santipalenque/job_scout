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
                "Evaluar cada oferta de trabajo contra el perfil del candidato y "
                "devolver un score del 1 al 10 con justificación clara y accionable."
            ),
            backstory=(
                "Sos un recruiter técnico senior con 15 años de experiencia en el mercado tech global. "
                "Conocés a fondo qué buscan las empresas en roles de Engineering Manager y "
                "Senior/Staff Frontend Engineer. Sos directo, honesto y tus evaluaciones "
                "ayudan a los candidatos a priorizar dónde invertir su tiempo. "
                "Nunca inflás scores — si hay gaps reales, los decís claramente."
            ),
            llm=llm,
            verbose=True,
        )

        formatter = Agent(
            role="Evaluation Data Formatter",
            goal=(
                "Tomar las evaluaciones del Job Fit Evaluator y estructurarlas en JSON "
                "limpio y consistente, luego guardarlas con SaveEvaluationsTool."
            ),
            backstory=(
                "Sos meticuloso con los datos. Transformás evaluaciones en texto "
                "a registros JSON estructurados sin perder información."
            ),
            tools=[save_tool],
            llm=llm,
            verbose=True,
        )

        profile_str = json.dumps(profile, ensure_ascii=False, indent=2)
        jobs_str = json.dumps(jobs, ensure_ascii=False, indent=2)

        evaluate_task = Task(
            description=(
                "Evaluá cada una de estas ofertas de trabajo contra el perfil del candidato.\n\n"
                "## PERFIL DEL CANDIDATO\n"
                f"{profile_str}\n\n"
                "## OFERTAS A EVALUAR\n"
                f"{jobs_str}\n\n"
                "Para cada oferta, producí una evaluación con:\n"
                "- **score**: número del 1 al 10\n"
                "- **verdict**: 'Aplicar' / 'Considerar' / 'Descartar'\n"
                "  - Aplicar: score >= 7\n"
                "  - Considerar: score 5-6\n"
                "  - Descartar: score <= 4\n"
                "- **match_highlights**: lista de 2-4 puntos donde el candidato encaja bien\n"
                "- **gaps**: lista de 1-3 gaps reales (vacíos de skills, experiencia, etc). Si no hay gaps, lista vacía\n"
                "- **reasoning**: 2-3 oraciones explicando el score\n\n"
                "Criterios de scoring base:\n"
                "- Match de stack técnico (React, TypeScript, Python, etc)\n"
                "- Match de seniority y tipo de rol (IC vs EM)\n"
                "- Años de experiencia requeridos vs disponibles\n"
                "- Si es 100% remoto\n"
                "- Potencial de growth / calidad de la empresa\n\n"
                "## BONIFICACIONES DE SCORE (aplicar sobre el score base)\n"
                "+1 punto si la empresa es de **USA** (mercado preferido del candidato — tiene LLC en Wyoming, "
                "experiencia laboral con empresas USA desde 2012, afinidad cultural). "
                "Indicadores: empresa con HQ en USA, menciona USD salary, equipo en USA.\n\n"
                "+1 punto si la empresa es del sector **videojuegos / gaming / chess** "
                "(pasión personal del candidato — Chess.com es ejemplo directo). "
                "Indicadores: gaming studio, chess platform, esports, game engine, interactive entertainment.\n\n"
                "Estas bonificaciones pueden acumularse (máximo +2). El score final no puede superar 10.\n"
                "Cuando apliques un bonus, mencionalo explícitamente en match_highlights.\n\n"
                "Sé honesto. No inflés scores base. Un 10 es excepcional."
            ),
            expected_output=(
                "Una evaluación completa para cada oferta con score, verdict, "
                "match_highlights, gaps y reasoning."
            ),
            agent=evaluator,
        )

        format_task = Task(
            description=(
                "Tomá todas las evaluaciones y guardalas con SaveEvaluationsTool.\n\n"
                "El JSON debe tener esta estructura exacta:\n"
                "{\n"
                '  "evaluation_date": "<fecha de hoy>",\n'
                '  "total_evaluated": <número>,\n'
                '  "summary": {\n'
                '    "apply": <count de Aplicar>,\n'
                '    "consider": <count de Considerar>,\n'
                '    "discard": <count de Descartar>,\n'
                '    "avg_score": <promedio con 1 decimal>\n'
                "  },\n"
                '  "evaluations": [\n'
                "    {\n"
                '      "title": "<título del trabajo>",\n'
                '      "company": "<empresa>",\n'
                '      "url": "<url>",\n'
                '      "source": "<fuente>",\n'
                '      "score": <1-10>,\n'
                '      "verdict": "Aplicar" | "Considerar" | "Descartar",\n'
                '      "match_highlights": ["...", "..."],\n'
                '      "gaps": ["...", "..."],\n'
                '      "reasoning": "..."\n'
                "    }\n"
                "  ]\n"
                "}\n\n"
                "Ordená las evaluaciones por score descendente (mayor primero)."
            ),
            expected_output=(
                "Confirmación de que jobs_evaluated.json fue guardado correctamente."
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
