from app.graph.graph import build_graph


async def test_supervisor_routing():

    graph = build_graph()

    result = await graph.ainvoke(
        {
            "user_query": (
                "Plan a trip from Delhi to Tokyo. "
                "I need flights, a hotel and sightseeing."
            )
        }
    )

    print("\nRequired agents:")

    for agent in result["required_agents"]:
        print(f"  - {agent}")

    assert "flight" in result["required_agents"]
    assert "hotel" in result["required_agents"]
    assert "itinerary" in result["required_agents"]