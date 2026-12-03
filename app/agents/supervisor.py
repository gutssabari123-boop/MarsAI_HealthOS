from typing import Literal

from langgraph.graph import StateGraph, START, END

from app.agents.state import AgentState
from app.agents.patient_agent import patient_retrieval_agent
from app.agents.clinical_agent import clinical_summary_agent
from app.agents.knowledge_agent import medical_knowledge_agent
from app.agents.care_agent import care_coordination_agent


async def supervisor_agent(state: AgentState):
    return {}


def route_request(
    state: AgentState
) -> Literal["patient_agent", "knowledge_agent"]:

    if state.get("task_type") == "knowledge_qa":
        return "knowledge_agent"

    return "patient_agent"


def route_after_patient(state: AgentState):

    if state.get("task_type") == "patient_lookup":
        return END

    return "clinical_agent"


def route_after_clinical(state: AgentState):

    task = state.get("task_type")

    if task == "clinical_summary":
        return END

    if task == "care_coordination":
        return "care_agent"

    if task == "full_workflow":
        return "knowledge_agent" if state.get("question") else "care_agent"

    return END


def route_after_knowledge(state: AgentState):

    if state.get("task_type") == "full_workflow":
        return "care_agent"

    return END


workflow = StateGraph(AgentState)

workflow.add_node("supervisor", supervisor_agent)
workflow.add_node("patient_agent", patient_retrieval_agent)
workflow.add_node("clinical_agent", clinical_summary_agent)
workflow.add_node("knowledge_agent", medical_knowledge_agent)
workflow.add_node("care_agent", care_coordination_agent)

workflow.add_edge(START, "supervisor")

workflow.add_conditional_edges(
    "supervisor",
    route_request,
    {
        "patient_agent": "patient_agent",
        "knowledge_agent": "knowledge_agent"
    }
)

workflow.add_conditional_edges(
    "patient_agent",
    route_after_patient,
    {
        END: END,
        "clinical_agent": "clinical_agent"
    }
)

workflow.add_conditional_edges(
    "clinical_agent",
    route_after_clinical,
    {
        END: END,
        "knowledge_agent": "knowledge_agent",
        "care_agent": "care_agent"
    }
)

workflow.add_conditional_edges(
    "knowledge_agent",
    route_after_knowledge,
    {
        END: END,
        "care_agent": "care_agent"
    }
)

workflow.add_edge("care_agent", END)

healthos_graph = workflow.compile()


async def execute_healthos_workflow(
    task_type: str,
    patient_id: int | None = None,
    question: str | None = None,
    doctor_id: int | None = None
):

    initial_state = {
        "task_type": task_type,
        "patient_id": patient_id,
        "question": question,
        "doctor_id": doctor_id
    }

    return await healthos_graph.ainvoke(initial_state)
