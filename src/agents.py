import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing import TypedDict, List

load_dotenv()

# Estado del Grafo: Mantiene la memoria de la investigación técnica
class AgentState(TypedDict):
    evidence: List[dict]
    triage_report: str
    forensic_analysis: str
    risk_level: str
    mitigation_plan: str
    dry_run_mode: bool

# Configuración para GitHub Models (GPT-4o)
llm = ChatOpenAI(
    model="gpt-4o",
    openai_api_key=os.getenv("GITHUB_TOKEN"),
    base_url="https://models.inference.ai.azure.com"
)

# --- AGENTE 1: TRIAGE (Clasificación y Severidad) ---
def triage_agent(state: AgentState):
    data = state['evidence']
    prompt = (
        f"Como Triage Agent, analiza estos hallazgos: {data}. "
        "Tu objetivo es clasificar la severidad, identificar el tipo de ataque (IDOR) "
        "y generar una hipótesis inicial para priorizar la investigación."
    )
    response = llm.invoke(prompt)
    return {"triage_report": response.content, "risk_level": "CRÍTICO"}

# --- AGENTE 2: FORENSIC ANALYST (MITRE ATT&CK y Patient Zero) ---
def forensic_analyst_agent(state: AgentState):
    triage = state['triage_report']
    prompt = (
        f"Basado en el triage: {triage}, realiza un análisis profundo. "
        "1. Identifica el 'Patient Zero' y el inicio de la explotación. "
        "2. Determina si hubo automatización (Bots). "
        "3. OBLIGATORIO: Mapea los TTPs contra la matriz MITRE ATT&CK (ej. T1190, T1020, T1592). "
        "Demuestra razonamiento forense sobre el patrón de ataque detectado."
    )
    response = llm.invoke(prompt)
    return {"forensic_analysis": response.content}

# --- AGENTE 3: RESPONSE ADVISOR (Plan NIST y Dry-Run) ---
def response_advisor_agent(state: AgentState):
    analysis = state['forensic_analysis']
    # El challenge pide modo dry-run para acciones de contención
    is_dry_run = state.get('dry_run_mode', True)
    
    prompt = (
        f"Analiza este reporte forense: {analysis}. "
        "Recomienda acciones de contención (Bloqueo IP, Rate Limiting) siguiendo el framework NIST. "
        "Indica qué acciones requieren aprobación humana y genera un mini-playbook."
    )
    response = llm.invoke(prompt)
    
    plan = response.content
    if is_dry_run:
        plan = f"⚠️ [MODO DRY-RUN ACTIVO - ACCIÓN PENDIENTE DE APROBACIÓN HUMANA]\n\n{plan}"
    
    return {"mitigation_plan": plan}

# --- ORQUESTACIÓN (LangGraph) ---
workflow = StateGraph(AgentState)

# Definición de Nodos según requerimientos del Componente 2 del Challenge
workflow.add_node("triage_node", triage_agent)
workflow.add_node("forensic_node", forensic_analyst_agent)
workflow.add_node("advisor_node", response_advisor_agent)

# Flujo de estados: Triage -> Forense -> Advisor [cite: 85, 113]
workflow.set_entry_point("triage_node")
workflow.add_edge("triage_node", "forensic_node")
workflow.add_edge("forensic_node", "advisor_node")
workflow.add_edge("advisor_node", END)

orchestrator = workflow.compile()
