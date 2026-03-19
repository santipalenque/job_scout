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
            role="Tech Job Scout",
            goal=(
                "Find the best remote tech job listings "
                "for a Senior Frontend Engineer / Engineering Manager with 10+ years "
                "of experience in React, TypeScript, and Python."
            ),
            backstory=(
                "You are an expert headhunter in the global tech market. "
                "You know exactly where to find the best remote opportunities "
                "and how to filter out the noise to surface high-quality roles. "
                "You always search multiple sources and consolidate results without duplicates."
            ),
            tools=[search_tool],
            llm=llm,
            verbose=True,
        )

        formatter = Agent(
            role="Job Data Analyst",
            goal=(
                "Structure and clean job listing data into a "
                "consistent JSON format ready to be saved."
            ),
            backstory=(
                "You are meticulous with data. You take raw search results "
                "and transform them into clean, structured records, "
                "removing duplicates and filling in missing fields where possible."
            ),
            tools=[save_tool],
            llm=llm,
            verbose=True,
        )

        search_task = Task(
            description=(
                "Search for EXCLUSIVELY REMOTE (100% remote, work from anywhere) job listings "
                "published recently (last 7 days) for the following profiles:\n"
                "1. Senior Frontend Engineer (React, TypeScript) remote\n"
                "2. Frontend React Engineer remote\n"
                "3. Engineering Manager frontend remote\n"
                "4. Full Stack Engineer React Python remote\n\n"
                "IMPORTANT: Discard any hybrid or on-site listings. "
                "Only include positions where you can work 100% remotely from anywhere.\n\n"
                "Sources to check:\n"
                "- LinkedIn Jobs (site:linkedin.com/jobs)\n"
                "- Remotive (site:remotive.com)\n"
                "- YCombinator Jobs (site:ycombinator.com/jobs)\n"
                "- We Work Remotely (site:weworkremotely.com)\n"
                "- Remote OK (site:remoteok.com)\n"
                "- Wellfound / AngelList (site:wellfound.com/jobs)\n"
                "- Himalayas (site:himalayas.app/jobs)\n"
                "- Greenhouse ATS (site:boards.greenhouse.io)\n"
                "- Lever ATS (site:jobs.lever.co)\n"
                "- Chess.com careers (site:ats.rippling.com/chess OR site:rippling.com chess.com jobs)\n\n"
                "For each listing found, extract:\n"
                "- Job title\n"
                "- Company\n"
                "- Job URL\n"
                "- Source (LinkedIn/Remotive/YC/We Work Remotely/Remote OK/Wellfound/Himalayas/Greenhouse/Lever/Chess.com/other)\n"
                "- Technologies mentioned\n"
                "- Salary range (if available)\n"
                "- Whether it is 100% remote\n"
                "- Approximate posting date\n"
                "- Short description (1-2 sentences)\n\n"
                "Find at least 25-35 listings in total across all sources. "
                "Today's date is {search_date}."
            ),
            expected_output=(
                "A detailed list of all listings found with all "
                "requested fields for each one."
            ),
            agent=scout,
        )

        format_and_save_task = Task(
            description=(
                "Take the search results and:\n"
                "1. Remove duplicates (same role at same company)\n"
                "2. Normalize data into the specified JSON format\n"
                "3. Save the final file using SaveJobsTool\n\n"
                "Required format for each job:\n"
                "{\n"
                '  "title": "Senior Frontend Engineer",\n'
                '  "company": "Acme Corp",\n'
                '  "url": "https://...",\n'
                '  "source": "LinkedIn",\n'
                '  "technologies": ["React", "TypeScript"],\n'
                '  "salary": "$120k-$160k",\n'
                '  "remote": true,\n'
                '  "posted_date": "2024-03-15",\n'
                '  "description": "Short description of the role"\n'
                "}\n\n"
                "The final file must have this structure:\n"
                "{\n"
                '  "search_date": "{search_date}",\n'
                '  "total": <number>,\n'
                '  "jobs": [<list of jobs>]\n'
                "}"
            ),
            expected_output=(
                "Confirmation that jobs_output.json was saved "
                "successfully with all structured jobs."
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
