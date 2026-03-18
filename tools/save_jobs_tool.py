from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Any
import json
import os

class SaveJobsInput(BaseModel):
    data: str = Field(
        description="JSON string con los datos de empleos a guardar"
    )

class SaveJobsTool(BaseTool):
    name: str = "SaveJobsTool"
    description: str = (
        "Guarda los datos de ofertas de trabajo en un archivo JSON local llamado "
        "jobs_output.json. Recibe un string JSON con los trabajos encontrados."
    )
    args_schema: type[BaseModel] = SaveJobsInput

    def _run(self, data: str) -> str:
        try:
            # Intentar parsear como JSON
            if isinstance(data, str):
                parsed = json.loads(data)
            else:
                parsed = data

            output_path = "jobs_output.json"
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(parsed, f, ensure_ascii=False, indent=2)

            job_count = len(parsed.get("jobs", []))
            return f"✅ Archivo guardado exitosamente en {output_path} con {job_count} ofertas."

        except json.JSONDecodeError as e:
            # Si no es JSON válido, guardarlo como texto igualmente
            output_path = "jobs_output_raw.txt"
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(data)
            return f"⚠️ No se pudo parsear como JSON. Guardado como texto en {output_path}. Error: {e}"

        except Exception as e:
            return f"❌ Error al guardar: {str(e)}"
