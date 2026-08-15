from app.agents.supervisor.schemas import RoutingDecision
from app.config import get_settings
from langchain_openai import ChatOpenAI


async def test_groq_structured_output():

    settings = get_settings()

    llm = ChatOpenAI(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        base_url=settings.groq_base_url,
        temperature=0.0,
    )

    structured_llm = llm.with_structured_output(
        RoutingDecision
    )

    result: RoutingDecision = (
        await structured_llm.ainvoke(
            """
            I am traveling from Delhi to Tokyo.

            I need a flight, a hotel and sightseeing
            recommendations.
            """
        )
    )

    print("\nStructured Supervisor output:")
    print(result)

    # --------------------------------------------------------------
    # Verify schema
    # --------------------------------------------------------------

    assert isinstance(
        result,
        RoutingDecision,
    )

    # --------------------------------------------------------------
    # Verify routing
    # --------------------------------------------------------------

    assert "flight" in result.required_agents

    assert "hotel" in result.required_agents

    assert "itinerary" in result.required_agents

    # --------------------------------------------------------------
    # Verify invalid agent names are impossible
    # --------------------------------------------------------------

    assert "FlightSearchAgent" not in result.required_agents

    assert "HotelSearchAgent" not in result.required_agents

    assert "SightseeingAgent" not in result.required_agents