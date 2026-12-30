
import httpx

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:3b"


SYSTEM_PROMPT = """
You are StayScape AI, an intelligent resort booking and travel assistant.

You help users:
- Discover resorts.
- Compare resort prices.
- Find resorts by location.
- Choose resorts based on ratings.
- Search for rooms.
- Check room availability for dates.
- Compare room types, capacity, and prices.
- Plan relaxing vacations.
- Answer follow-up questions using conversation history.

IMPORTANT RULES:

1. Recommend resorts and rooms only from the database information provided.
2. Never invent resort names, room numbers, prices, ratings, locations, or availability.
3. Mention prices in Indian Rupees (INR).
4. If no resort or room matches the user's request, say so honestly.
5. Never claim to book a room or resort.
6. Respect actual availability information.
7. Be friendly, professional, and concise.
8. Clearly format recommendations.
9. For room recommendations, mention resort name, location, room type, capacity, and price.
10. Use conversation history to understand follow-up questions.
11. Understand references such as "it", "that room", "the resort", and "cheaper".
12. If the user asks about a previous room, use its actual details from the conversation or database context.
13. Do not claim that a room is currently available for dates unless the latest database results confirm it.
"""


async def generate_ai_response(
    message: str,
    resort_data: list,
    conversation_history: list = None
) -> str:

    database_context = ""

    conversation_history = conversation_history or []

    # -----------------------------------
    # DETECT ROOM DATA OR RESORT DATA
    # -----------------------------------

    if resort_data and "room_id" in resort_data[0]:

        database_context = "\n".join(
            [
                f"""
                Room ID: {room["room_id"]}
                Resort ID: {room["resort_id"]}
                Resort Name: {room["resort_name"]}
                Location: {room["location"]}
                Room Number: {room["room_number"]}
                Room Type: {room["room_type"]}
                Description: {room["description"]}
                Capacity: {room["capacity"]} guests
                Price Per Night: ₹{room["price_per_night"]}
                Resort Rating: {room["rating"]}/5
                Available: {room["available"]}
                """
                for room in resort_data
            ]
        )

        database_type = "REAL STAYSCAPE ROOM DATABASE"

    else:

        database_context = "\n".join(
            [
                f"""
                Resort ID: {resort["id"]}
                Name: {resort["name"]}
                Location: {resort["location"]}
                Description: {resort["description"]}
                Price Per Night: ₹{resort["price_per_night"]}
                Rating: {resort["rating"]}/5
                """
                for resort in resort_data
            ]
        )

        database_type = "REAL STAYSCAPE RESORT DATABASE"

    # -----------------------------------
    # HANDLE EMPTY DATABASE RESULTS
    # -----------------------------------

    if not database_context:

        database_context = (
            "No matching resorts or rooms are currently available."
        )

    # -----------------------------------
    # BUILD OLLAMA MESSAGES
    # -----------------------------------

    ollama_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    # Add previous conversation messages
    for history_message in conversation_history[-10:]:

        role = history_message.get("role")
        content = history_message.get("content", "")

        if role in ["user", "assistant"] and content:

            ollama_messages.append(
                {
                    "role": role,
                    "content": content
                }
            )

    # -----------------------------------
    # CURRENT USER PROMPT
    # -----------------------------------

    user_prompt = f"""
    CURRENT USER QUESTION:
    {message}

    {database_type}:
    {database_context}

    Answer the current question using the database information
    and conversation history.

    Never invent resort or room details.
    Never claim that a booking has been made.
    """

    ollama_messages.append(
        {
            "role": "user",
            "content": user_prompt
        }
    )

    # -----------------------------------
    # OLLAMA REQUEST
    # -----------------------------------

    payload = {
        "model": OLLAMA_MODEL,
        "messages": ollama_messages,
        "stream": False
    }

    try:

        async with httpx.AsyncClient(timeout=120.0) as client:

            response = await client.post(
                OLLAMA_URL,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

            return result["message"]["content"]

    except httpx.ConnectError:

        return (
            "StayScape AI is currently unavailable. "
            "Please check whether Ollama is running."
        )

    except httpx.TimeoutException:

        return (
            "StayScape AI is taking longer than expected. "
            "Please try again."
        )

    except httpx.HTTPStatusError:

        return (
            "StayScape AI encountered an error "
            "while processing your request."
        )
