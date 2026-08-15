from __future__ import annotations

from app.agents.supervisor.prompts import SUPERVISOR_SYSTEM_PROMPT
from app.agents.supervisor.schemas import RoutingDecision
from app.config import get_settings
from app.graph.state import TravelState
from app.travel.requirements import (
    normalize_travel_requirements,
)
from app.utils.api_mode import is_api_only_request
from langchain_openai import ChatOpenAI


def create_supervisor_llm() -> ChatOpenAI:
    """
    Create the Groq-backed LLM used by the Supervisor.

    Groq exposes an OpenAI-compatible API, so we use
    LangChain's ChatOpenAI wrapper with Groq's base URL.
    """

    settings = get_settings()

    return ChatOpenAI(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        base_url=settings.groq_base_url,
        temperature=0.0,
    )


async def supervisor_node(
    state: TravelState,
) -> TravelState:
    """
    Analyze the user request and determine which
    specialized agents are required.
    """

    llm = create_supervisor_llm()

    # --------------------------------------------------------------
    # Force structured output
    # --------------------------------------------------------------

    structured_llm = llm.with_structured_output(
        RoutingDecision
    )

    # --------------------------------------------------------------
    # Ask Supervisor to plan
    # --------------------------------------------------------------

    decision: RoutingDecision = (
        await structured_llm.ainvoke(
            [
                (
                    "system",
                    SUPERVISOR_SYSTEM_PROMPT,
                ),
                (
                    "human",
                    state["user_query"],
                ),
            ]
        )
    )

    # --------------------------------------------------------------
    # Remove duplicate agents while preserving order
    # --------------------------------------------------------------

    required_agents = list(
        dict.fromkeys(
            decision.required_agents
        )
    )

    requirements = normalize_travel_requirements(
        user_query=state["user_query"],
        required_agents=required_agents,
        existing=state.get(
            "trip_requirements",
            {},
        ),
    )

    requirements_dict = (
        requirements.model_dump(
            exclude_none=True
        )
    )

    # --------------------------------------------------------------
    # Update graph state
    # --------------------------------------------------------------

    return {
        **state,

        "required_agents": required_agents,

        "routing_reason": (
            decision.reasoning_summary
        ),

        "missing_information": (
            decision.missing_information
        ),

        "trip_requirements": requirements_dict,

        "api_only": is_api_only_request(
            state["user_query"]
        ),

        "origin": requirements.origin,

        "destination": requirements.destination,

        "departure_date": (
            requirements.departure_date
        ),

        "return_date": requirements.return_date,

        "travelers": requirements.travelers,

        "current_agent": "supervisor",

        "next_step": (
            required_agents[0]
            if required_agents
            else "response"
        ),
    }
