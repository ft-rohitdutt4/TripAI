from __future__ import annotations

from langgraph.graph import (
    END,
    START,
    StateGraph,
)

from app.graph.state import TravelState

from app.agents.supervisor.agent import (
    supervisor_node,
)

from app.graph.nodes import (
    run_flight_branch,
    run_hotel_branch,
    run_itinerary_branch,
    aggregate_agent_results,
)

from app.graph.synthesizer import (
    synthesis_node,
)


# ==================================================================
# ROUTING
# ==================================================================

def route_from_supervisor(
    state: TravelState,
):
    """
    Determine which specialist branches should execute.

    Multiple destinations are returned so that
    Flight, Hotel and Itinerary branches can execute
    in parallel.
    """

    required_agents = state.get(
        "required_agents",
        [],
    )

    routes = []

    if "flight" in required_agents:
        routes.append(
            "flight_branch"
        )

    if "hotel" in required_agents:
        routes.append(
            "hotel_branch"
        )

    if "itinerary" in required_agents:
        routes.append(
            "itinerary_branch"
        )

    if not routes:
        return END

    return routes


# ==================================================================
# GRAPH
# ==================================================================

def build_graph():
    """
    Build the complete TripAI LangGraph workflow.

    Flow:

        START
          ↓
      Supervisor
          ↓
    ┌─────┼──────────┐
    ↓     ↓          ↓
 Flight Hotel   Itinerary
    ↓     ↓          ↓
    └─────┼──────────┘
          ↓
      Aggregate
          ↓
      Synthesis
          ↓
         END
    """

    graph = StateGraph(
        TravelState
    )

    # --------------------------------------------------------------
    # Supervisor
    # --------------------------------------------------------------

    graph.add_node(
        "supervisor",
        supervisor_node,
    )

    # --------------------------------------------------------------
    # Specialist branches
    # --------------------------------------------------------------

    graph.add_node(
        "flight_branch",
        run_flight_branch,
    )

    graph.add_node(
        "hotel_branch",
        run_hotel_branch,
    )

    graph.add_node(
        "itinerary_branch",
        run_itinerary_branch,
    )

    # --------------------------------------------------------------
    # Aggregator
    # --------------------------------------------------------------

    graph.add_node(
        "aggregate",
        aggregate_agent_results,
    )

    # --------------------------------------------------------------
    # Synthesis
    # --------------------------------------------------------------

    graph.add_node(
        "synthesize",
        synthesis_node,
    )

    # --------------------------------------------------------------
    # START → Supervisor
    # --------------------------------------------------------------

    graph.add_edge(
        START,
        "supervisor",
    )

    # --------------------------------------------------------------
    # Supervisor → Parallel Specialist Branches
    # --------------------------------------------------------------

    graph.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        [
            "flight_branch",
            "hotel_branch",
            "itinerary_branch",
        ],
    )

    # --------------------------------------------------------------
    # Specialist Branches → Aggregator
    # --------------------------------------------------------------

    graph.add_edge(
        "flight_branch",
        "aggregate",
    )

    graph.add_edge(
        "hotel_branch",
        "aggregate",
    )

    graph.add_edge(
        "itinerary_branch",
        "aggregate",
    )

    # --------------------------------------------------------------
    # Aggregator → Synthesis
    # --------------------------------------------------------------

    graph.add_edge(
        "aggregate",
        "synthesize",
    )

    # --------------------------------------------------------------
    # Synthesis → END
    # --------------------------------------------------------------

    graph.add_edge(
        "synthesize",
        END,
    )

    # --------------------------------------------------------------
    # Compile
    # --------------------------------------------------------------

    return graph.compile()

# ==================================================================
# COMPILED GRAPH
# ==================================================================

graph = build_graph()   