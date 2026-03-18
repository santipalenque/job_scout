from crew import JobScoutCrew
import json
import os
from datetime import datetime

def run():
    print("\n🔍 Job Scout Agent iniciando búsqueda...\n")
    
    inputs = {
        "search_date": datetime.now().strftime("%Y-%m-%d"),
    }
    
    result = JobScoutCrew().crew().kickoff(inputs=inputs)
    
    print("\n✅ Búsqueda completada.")
    print(f"📁 Resultados guardados en: jobs_output.json")
    
    if os.path.exists("jobs_output.json"):
        with open("jobs_output.json") as f:
            data = json.load(f)
        print(f"📊 Total ofertas encontradas: {len(data.get('jobs', []))}")

if __name__ == "__main__":
    run()
