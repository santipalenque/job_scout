from evaluator import JobEvaluatorCrew
from dotenv import load_dotenv
import json
import os

load_dotenv()


def run():
    # Cargar ofertas
    if not os.path.exists("jobs_output.json"):
        print("❌ No se encontró jobs_output.json. Corré primero: uv run python main.py")
        return

    with open("jobs_output.json", encoding="utf-8") as f:
        jobs_data = json.load(f)

    jobs = jobs_data.get("jobs", [])
    if not jobs:
        print("❌ No hay ofertas en jobs_output.json")
        return

    # Cargar perfil
    if not os.path.exists("profile.json"):
        print("❌ No se encontró profile.json")
        return

    with open("profile.json", encoding="utf-8") as f:
        profile = json.load(f)

    print(f"\n🧠 Job Evaluator iniciando...")
    print(f"   Ofertas a evaluar: {len(jobs)}")
    print(f"   Candidato: {profile['name']}\n")

    JobEvaluatorCrew().crew(jobs=jobs, profile=profile).kickoff()

    # Guarantee URLs are correct — LLMs sometimes drop them
    url_map = {(j["title"].lower(), j["company"].lower()): j["url"] for j in jobs}
    url_by_title = {j["title"].lower(): j["url"] for j in jobs}
    if os.path.exists("jobs_evaluated.json"):
        with open("jobs_evaluated.json", encoding="utf-8") as f:
            result = json.load(f)
        for ev in result.get("evaluations", []):
            if not ev.get("url"):
                key = (ev["title"].lower(), ev["company"].lower())
                ev["url"] = url_map.get(key) or url_by_title.get(ev["title"].lower(), "")
        with open("jobs_evaluated.json", "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    print("\n✅ Evaluación completada.")

    if os.path.exists("jobs_evaluated.json"):
        with open("jobs_evaluated.json", encoding="utf-8") as f:
            result = json.load(f)

        summary = result.get("summary", {})
        print(f"\n📊 Resumen:")
        print(f"   Aplicar:     {summary.get('apply', 0)}")
        print(f"   Considerar:  {summary.get('consider', 0)}")
        print(f"   Descartar:   {summary.get('discard', 0)}")
        print(f"   Score prom:  {summary.get('avg_score', '-')}")
        print(f"\n📁 Guardado en: jobs_evaluated.json")


if __name__ == "__main__":
    run()
