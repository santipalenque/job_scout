from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import json


class SaveEvaluationsInput(BaseModel):
    data: str = Field(
        description="JSON string con las evaluaciones de las ofertas de trabajo"
    )


class SaveEvaluationsTool(BaseTool):
    name: str = "SaveEvaluationsTool"
    description: str = (
        "Guarda las evaluaciones de ofertas de trabajo en jobs_evaluated.json. "
        "Recibe un JSON string con la lista de evaluaciones."
    )
    args_schema: type[BaseModel] = SaveEvaluationsInput

    def _run(self, data: str) -> str:
        try:
            parsed = json.loads(data) if isinstance(data, str) else data

            output_path = "jobs_evaluated.json"
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(parsed, f, ensure_ascii=False, indent=2)

            count = len(parsed.get("evaluations", []))
            return f"✅ Evaluaciones guardadas en {output_path} ({count} ofertas evaluadas)."

        except json.JSONDecodeError as e:
            output_path = "jobs_evaluated_raw.txt"
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(data)
            return f"⚠️ No se pudo parsear como JSON. Guardado en {output_path}. Error: {e}"

        except Exception as e:
            return f"❌ Error al guardar: {str(e)}"
