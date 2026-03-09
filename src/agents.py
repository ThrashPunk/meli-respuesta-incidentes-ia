import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing import TypedDict, List

load_dotenv()

class AgentState(TypedDict):
    evidence: List[dict]
    analysis: str
    risk_level: str
    mitigation_plan: str

# Configuración para GitHub Models (Usando GPT-4o)
llm = ChatOpenAI(
    model="gpt-4o",
    openai_api_key=os.getenv("GITHUB_TOKEN"),
    base_url="https://models.inference.ai.azure.com"
)

def triage_analyst(state: AgentState):
    data = state['evidence']
    prompt = f"Analiza estos hallazgos de logs sospechosos de IDOR: {data}. Identifica la IP atacante y el nivel de riesgo."
    response = llm.invoke(prompt)
    return {"analysis": response.content, "risk_level": "CRÍTICO"}

def remediation_strategist(state: AgentState):
    analysis = state['analysis']
    prompt = f"Basado en el análisis: {analysis}, genera un plan de mitigación siguiendo el framework NIST para Mercado Libre."
    response = llm.invoke(prompt)
    return {"mitigation_plan": response.content}

workflow = StateGraph(AgentState)
workflow.add_node("analista", triage_analyst)
workflow.add_node("estratega", remediation_strategist)
workflow.set_entry_point("analista")
workflow.add_edge("analista", "estratega")
workflow.add_edge("estratega", END)

orchestrator = workflow.compile()
