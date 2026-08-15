from __future__ import annotations

import os

import requests
import streamlit as st


# ==================================================================
# CONFIG
# ==================================================================

API_URL = os.getenv(
    "TRIPAI_API_URL",
    "http://127.0.0.1:8000",
)

TRIP_ENDPOINT = (
    f"{API_URL}/api/v1/trips"
)

HEALTH_ENDPOINT = (
    f"{API_URL}/health"
)

READY_ENDPOINT = (
    f"{API_URL}/ready"
)


# ==================================================================
# PAGE CONFIG
# ==================================================================

st.set_page_config(
    page_title="TripAI",
    page_icon="✈️",
    layout="wide",
)


# ==================================================================
# STYLING
# ==================================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 2.8rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }

    .subtitle {
        color: #6b7280;
        font-size: 1.1rem;
        margin-bottom: 1.5rem;
    }

    .status-box {
        padding: 0.8rem;
        border-radius: 0.7rem;
        margin-bottom: 0.5rem;
    }

    .result-card {
        padding: 1rem;
        border-radius: 0.7rem;
        border: 1px solid #e5e7eb;
        margin-bottom: 1rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ==================================================================
# HEADER
# ==================================================================

st.markdown(
    '<div class="main-title">✈️ TripAI</div>',
    unsafe_allow_html=True,
)

st.markdown(
    (
        '<div class="subtitle">'
        "Multi-agent AI travel planning system"
        "</div>"
    ),
    unsafe_allow_html=True,
)


# ==================================================================
# SIDEBAR
# ==================================================================

with st.sidebar:

    st.header("TripAI")

    st.caption(
        f"API: {API_URL}"
    )

    st.divider()

    st.subheader("System Status")

    # --------------------------------------------------------------
    # Health
    # --------------------------------------------------------------

    try:

        health_response = requests.get(
            HEALTH_ENDPOINT,
            timeout=5,
        )

        if health_response.ok:

            health_data = (
                health_response.json()
            )

            st.success(
                "API: Healthy"
            )

            st.caption(
                f"Service: "
                f"{health_data.get('service', 'TripAI')}"
            )

        else:

            st.error(
                f"API health check failed "
                f"({health_response.status_code})"
            )

    except requests.RequestException:

        st.error(
            "API is unavailable"
        )

    # --------------------------------------------------------------
    # Readiness
    # --------------------------------------------------------------

    try:

        ready_response = requests.get(
            READY_ENDPOINT,
            timeout=5,
        )

        if ready_response.ok:

            ready_data = (
                ready_response.json()
            )

            dependencies = (
                ready_data.get(
                    "dependencies",
                    {},
                )
            )

            database_ok = dependencies.get(
                "database",
                False,
            )

            redis_ok = dependencies.get(
                "redis",
                False,
            )

            if (
                ready_data.get("status")
                == "ready"
            ):

                st.success(
                    "System: Ready"
                )

            else:

                st.warning(
                    "System: Not Ready"
                )

            st.caption(
                "Database: "
                + (
                    "✅"
                    if database_ok
                    else "❌"
                )
            )

            st.caption(
                "Redis: "
                + (
                    "✅"
                    if redis_ok
                    else "❌"
                )
            )

        else:

            st.warning(
                "Readiness check failed"
            )

    except requests.RequestException:

        st.warning(
            "Could not check dependencies"
        )


# ==================================================================
# EXAMPLE QUERY
# ==================================================================

EXAMPLE_QUERY = (
    "I want to travel from Delhi to Tokyo "
    "from 2026-09-15 to 2026-09-20. "
    "Find flights, hotels and create an itinerary."
)


# ==================================================================
# INPUT
# ==================================================================

st.subheader(
    "Plan Your Trip"
)

query = st.text_area(
    "What would you like to plan?",
    value=EXAMPLE_QUERY,
    height=150,
    placeholder=(
        "Example: "
        "I want to travel from Delhi to Tokyo..."
    ),
)


# ==================================================================
# PLAN BUTTON
# ==================================================================

plan_trip = st.button(
    "🧭 Plan Trip",
    type="primary",
    use_container_width=True,
)


# ==================================================================
# EXECUTION
# ==================================================================

if plan_trip:

    if not query.strip():

        st.warning(
            "Please enter a travel request."
        )

    else:

        payload = {
            "query": query.strip()
        }

        with st.spinner(
            "TripAI is planning your trip..."
        ):

            try:

                response = requests.post(
                    TRIP_ENDPOINT,
                    json=payload,
                    timeout=180,
                )

            except requests.Timeout:

                st.error(
                    "The TripAI API timed out."
                )

                st.stop()

            except requests.RequestException as exc:

                st.error(
                    f"Could not reach TripAI API: {exc}"
                )

                st.stop()

        # ----------------------------------------------------------
        # HTTP failure
        # ----------------------------------------------------------

        if not response.ok:

            try:

                error_data = (
                    response.json()
                )

                error_message = (
                    error_data.get(
                        "detail",
                        "Trip planning failed.",
                    )
                )

            except ValueError:

                error_message = (
                    response.text
                    or "Trip planning failed."
                )

            st.error(
                f"API Error "
                f"({response.status_code}): "
                f"{error_message}"
            )

            st.stop()

        # ----------------------------------------------------------
        # Parse result
        # ----------------------------------------------------------

        try:

            result = response.json()

        except ValueError:

            st.error(
                "The API returned invalid JSON."
            )

            st.stop()

        # ----------------------------------------------------------
        # Store in session
        # ----------------------------------------------------------

        st.session_state[
            "trip_result"
        ] = result


# ==================================================================
# RESULT DISPLAY
# ==================================================================

if (
    "trip_result"
    in st.session_state
):

    result = st.session_state[
        "trip_result"
    ]

    st.divider()

    st.subheader(
        "Your Trip Plan"
    )

    # --------------------------------------------------------------
    # Verification status
    # --------------------------------------------------------------

    st.markdown(
        "### Verification Status"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        if result.get(
            "flight_verification_passed",
            False,
        ):

            st.success(
                "✈️ Flights Verified"
            )

        else:

            st.error(
                "✈️ Flights Not Verified"
            )

    with col2:

        if result.get(
            "hotel_verification_passed",
            False,
        ):

            st.success(
                "🏨 Hotels Verified"
            )

        else:

            st.error(
                "🏨 Hotels Not Verified"
            )

    with col3:

        if result.get(
            "itinerary_verification_passed",
            False,
        ):

            st.success(
                "🗺️ Itinerary Verified"
            )

        else:

            st.error(
                "🗺️ Itinerary Not Verified"
            )

    # --------------------------------------------------------------
    # Required agents
    # --------------------------------------------------------------

    required_agents = result.get(
        "required_agents",
        [],
    )

    if required_agents:

        st.caption(
            "Agents used: "
            + ", ".join(
                required_agents
            )
        )

    # --------------------------------------------------------------
    # Final response
    # --------------------------------------------------------------

    st.markdown(
        "### Travel Plan"
    )

    final_response = result.get(
        "final_response",
        "",
    )

    if final_response:

        st.markdown(
            final_response
        )

    else:

        st.warning(
            "No final response was returned."
        )