import json
import os
from agents import orchestrator

def run_incident_response():
    print("🤖 Iniciando Orquestador de IA para Respuesta a Incidentes...")
    
    # 1. Leer la evidencia generada por Polars
    evidence_path = "data/sospechosos_idor.json"
    
    if not os.path.exists(evidence_path):
        print("❌ No se encontró evidencia. Ejecuta primero el analyzer.py")
        return

    with open(evidence_path, 'r') as f:
        evidence_data = json.load(f)

    # 2. Ejecutar la orquestación de agentes
    initial_state = {
        "evidence": evidence_data,
        "analysis": "",
        "risk_level": "",
        "mitigation_plan": ""
    }
    
    final_output = orchestrator.invoke(initial_state)

    # 3. Mostrar el reporte final
    print("\n" + "="*50)
    print("📢 REPORTE FINAL DE INCIDENCIA (NIST FRAMEWORK)")
    print("="*50)
    print(f"\nANÁLISIS TÉCNICO:\n{final_output['analysis']}")
    print(f"\nPLAN DE MITIGACIÓN:\n{final_output['mitigation_plan']}")

if __name__ == "__main__":
    run_incident_response()
