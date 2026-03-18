from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool
from tools.save_jobs_tool import SaveJobsTool
import os

search_tool = SerperDevTool()
save_tool = SaveJobsTool()

llm = LLM(
    model="anthropic/claude-sonnet-4-20250514",
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

class JobScoutCrew:
    def crew(self) -> Crew:

        scout = Agent(
            role="Job Scout especializado en tecnología",
            goal=(
                "Encontrar las mejores ofertas de trabajo remotas en tecnología "
                "para un Senior Frontend Engineer / Engineering Manager con 10 años "
                "de experiencia en React, TypeScript y Python."
            ),
            backstory=(
                "Sos un headhunter experto en el mercado tech global. "
                "Conocés exactamente dónde buscar las mejores oportunidades remotas "
                "y sabés filtrar el ruido para encontrar roles de alta calidad. "
                "Siempre buscás en múltiples fuentes y consolidás resultados sin duplicados."
            ),
            tools=[search_tool],
            llm=llm,
            verbose=True,
        )

        formatter = Agent(
            role="Analista de datos de empleo",
            goal=(
                "Estructurar y limpiar los datos de ofertas de trabajo en un "
                "formato JSON consistente y listo para guardar."
            ),
            backstory=(
                "Sos meticuloso con los datos. Tomás información cruda de búsquedas "
                "y la transformás en registros estructurados y limpios, "
                "eliminando duplicados y completando campos faltantes cuando es posible."
            ),
            tools=[save_tool],
            llm=llm,
            verbose=True,
        )

        search_task = Task(
            description=(
                "Buscá ofertas de trabajo remotas publicadas recientemente (últimos 7 días) "
                "para los siguientes perfiles:\n"
                "1. Senior Frontend Engineer (React, TypeScript)\n"
                "2. Frontend React Engineer (remote)\n"
                "3. Engineering Manager frontend\n"
                "4. Full Stack Engineer React Python (remote)\n\n"
                "Fuentes a consultar:\n"
                "- LinkedIn Jobs (site:linkedin.com/jobs)\n"
                "- Remotive (site:remotive.com)\n"
                "- YCombinator Jobs (site:ycombinator.com/jobs)\n"
                "- Chess.com careers (site:ats.rippling.com/chess OR site:rippling.com chess.com jobs)\n\n"
                "Para cada oferta encontrada, extraé:\n"
                "- Título del puesto\n"
                "- Empresa\n"
                "- URL de la oferta\n"
                "- Fuente (LinkedIn/Remotive/YC/Chess.com/otro)\n"
                "- Tecnologías mencionadas\n"
                "- Rango salarial (si está disponible)\n"
                "- Si es 100% remoto\n"
                "- Fecha de publicación aproximada\n"
                "- Breve descripción (1-2 oraciones)\n\n"
                "Buscá al menos 15-20 ofertas en total entre todas las fuentes. "
                "La fecha de hoy es {search_date}."
            ),
            expected_output=(
                "Una lista detallada de todas las ofertas encontradas con todos "
                "los campos solicitados para cada una."
            ),
            agent=scout,
        )

        format_and_save_task = Task(
            description=(
                "Tomá los resultados de la búsqueda y:\n"
                "1. Eliminá duplicados (mismo puesto en misma empresa)\n"
                "2. Normalizá los datos en el formato JSON especificado\n"
                "3. Guardá el archivo final usando la herramienta SaveJobsTool\n\n"
                "Formato requerido para cada job:\n"
                "{\n"
                '  "title": "Senior Frontend Engineer",\n'
                '  "company": "Acme Corp",\n'
                '  "url": "https://...",\n'
                '  "source": "LinkedIn",\n'
                '  "technologies": ["React", "TypeScript"],\n'
                '  "salary": "$120k-$160k",\n'
                '  "remote": true,\n'
                '  "posted_date": "2024-03-15",\n'
                '  "description": "Breve descripción del rol"\n'
                "}\n\n"
                "El archivo final debe tener esta estructura:\n"
                "{\n"
                '  "search_date": "{search_date}",\n'
                '  "total": <número>,\n'
                '  "jobs": [<lista de jobs>]\n'
                "}"
            ),
            expected_output=(
                "Confirmación de que el archivo jobs_output.json fue guardado "
                "exitosamente con todos los trabajos estructurados."
            ),
            agent=formatter,
            context=[search_task],
        )

        return Crew(
            agents=[scout, formatter],
            tasks=[search_task, format_and_save_task],
            process=Process.sequential,
            verbose=True,
        )
