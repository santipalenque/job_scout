from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import json


class SaveEvaluationsInput(BaseModel):
    data: str = Field(
        description="JSON string with the job listing evaluations"
    )


class SaveEvaluationsTool(BaseTool):
    name: str = "SaveEvaluationsTool"
    description: str = (
        "Saves job listing evaluations to jobs_evaluated.json. "
        "Receives a JSON string with the list of evaluations."
    )
    args_schema: type[BaseModel] = SaveEvaluationsInput

    def _run(self, data: str) -> str:
        try:
            parsed = json.loads(data) if isinstance(data, str) else data

            output_path = "jobs_evaluated.json"
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(parsed, f, ensure_ascii=False, indent=2)

            count = len(parsed.get("evaluations", []))
            return f"✅ Evaluations saved to {output_path} ({count} listings evaluated)."

        except json.JSONDecodeError as e:
            output_path = "jobs_evaluated_raw.txt"
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(data)
            return f"⚠️ Could not parse as JSON. Saved to {output_path}. Error: {e}"

        except Exception as e:
            return f"❌ Error saving file: {str(e)}"
