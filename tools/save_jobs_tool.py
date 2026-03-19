from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Any
import json
import os

class SaveJobsInput(BaseModel):
    data: str = Field(
        description="JSON string with the job listing data to save"
    )

class SaveJobsTool(BaseTool):
    name: str = "SaveJobsTool"
    description: str = (
        "Saves job listing data to a local JSON file called "
        "jobs_output.json. Receives a JSON string with the jobs found."
    )
    args_schema: type[BaseModel] = SaveJobsInput

    def _run(self, data: str) -> str:
        try:
            if isinstance(data, str):
                parsed = json.loads(data)
            else:
                parsed = data

            output_path = "jobs_output.json"
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(parsed, f, ensure_ascii=False, indent=2)

            job_count = len(parsed.get("jobs", []))
            return f"✅ File saved successfully to {output_path} with {job_count} listings."

        except json.JSONDecodeError as e:
            output_path = "jobs_output_raw.txt"
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(data)
            return f"⚠️ Could not parse as JSON. Saved as text to {output_path}. Error: {e}"

        except Exception as e:
            return f"❌ Error saving file: {str(e)}"
