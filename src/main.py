import json
import os
import sys

sys.path.append(os.getcwd())

from src.agents import orchestrator

def run_incident_response():
    evidence_path = 'data/sospechosos_idor.json'
    
    if not os.path.exists(evidence_path):
        print(f"Error: {evidence_path} no encontrado.")
        return

    with open(evidence_path, 'r') as f:
        evidence_data = json.load(f)

    print("-" * 50)
    print("EJECUCIÓN DE ORQUESTADOR: ANÁLISIS MULTI-AGENTE")
    print("-" * 50)

    initial_state = {
        "evidence": evidence_data,
        "dry_run_mode": True
    }

    output = orchestrator.invoke(initial_state)

    print("\n[FASE 1] TRIAGE Y CLASIFICACIÓN:")
    print(output.get('triage_report'))

    print("\n" + "="*30)
    print("[FASE 2] ANÁLISIS FORENSE (DETECCIÓN DE TTPs):")
    print(output.get('forensic_analysis'))

    print("\n" + "="*30)
    print("[FASE 3] ESTRATEGIA DE MITIGACIÓN (NIST):")
    print(output.get('mitigation_plan'))
    print("-" * 50)

if __name__ == "__main__":
    run_incident_response()
