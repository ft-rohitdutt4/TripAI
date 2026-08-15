from app.config import get_settings
from langchain_openai import ChatOpenAI


async def test_groq_connection():

    settings = get_settings()

    llm = ChatOpenAI(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        base_url=settings.groq_base_url,
        temperature=0.0,
    )

    response = await llm.ainvoke(
        "Respond with exactly: TripAI Groq connection successful."
    )

    print("\nGroq response:")
    print(response.content)

    assert response.content