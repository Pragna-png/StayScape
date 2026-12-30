from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.resort import Resort
from app.services.ai_service import generate_ai_response
from app.services.ai_room_search import search_available_rooms


router = APIRouter(
    prefix="/ai",
    tags=["StayScape AI Assistant"]
)


class ChatRequest(BaseModel):

    message: str = Field(
        ...,
        min_length=1,
        max_length=1000
    )

    conversation_history: list[dict] = Field(
        default_factory=list
    )


class ResortCard(BaseModel):
    id: int
    name: str
    location: str
    description: str
    price_per_night: int
    rating: int


class RoomCard(BaseModel):
    room_id: int
    resort_id: int
    resort_name: str
    location: str
    room_number: str
    room_type: str
    description: str
    capacity: int
    price_per_night: int
    rating: int
    available: bool


class ChatResponse(BaseModel):
    reply: str
    resorts: list[ResortCard]
    rooms: list[RoomCard]


def filter_resorts(message: str, resorts: list[dict]):

    import re

    message_lower = message.lower()

    filtered_resorts = resorts.copy()

    # LOCATION FILTER

    locations = list(set(
        resort["location"].lower()
        for resort in resorts
    ))

    for location in locations:

        if location in message_lower:

            filtered_resorts = [
                resort for resort in filtered_resorts
                if location in resort["location"].lower()
            ]

            break

    # BUDGET FILTER

    budget_match = re.search(
        r"(?:below|under|less than|within|budget of|maximum|max)\s*₹?\s*(\d+)",
        message_lower
    )

    if budget_match:

        budget = int(budget_match.group(1))

        filtered_resorts = [
            resort for resort in filtered_resorts
            if resort["price_per_night"] <= budget
        ]

    # RATING FILTER

    rating_match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:star|stars|rating)",
        message_lower
    )

    if rating_match:

        minimum_rating = float(rating_match.group(1))

        filtered_resorts = [
            resort for resort in filtered_resorts
            if resort["rating"] >= minimum_rating
        ]

    # LUXURY FILTER

    if any(word in message_lower for word in [
        "luxury",
        "luxurious",
        "highly rated",
        "best rated"
    ]):

        filtered_resorts = [
            resort for resort in filtered_resorts
            if resort["rating"] >= 4
        ]

    # CHEAPEST FILTER

    if any(word in message_lower for word in [
        "cheapest",
        "lowest price",
        "most affordable"
    ]):

        filtered_resorts = sorted(
            filtered_resorts,
            key=lambda resort: resort["price_per_night"]
        )

    # PREMIUM FILTER

    elif any(word in message_lower for word in [
        "premium",
        "most expensive",
        "high budget"
    ]):

        filtered_resorts = sorted(
            filtered_resorts,
            key=lambda resort: resort["price_per_night"],
            reverse=True
        )

    return filtered_resorts
# ----------------------------------
# DETERMINISTIC ROOM SEARCH REPLY
# ----------------------------------

def create_room_reply(message: str, room_data: list):

    if not room_data:
        return (
            "Sorry, I couldn't find any rooms matching your requirements. "
            "Try changing your location, budget, guest count, or dates."
        )

    room_count = len(room_data)

    reply = (
        f"Great news! I found {room_count} available "
        f"{'room' if room_count == 1 else 'rooms'} matching your requirements:\n\n"
    )

    for room in room_data:

        reply += (
            f"🏨 {room['resort_name']} - {room['location']}\n"
            f"Room: {room['room_number']} ({room['room_type']})\n"
            f"Guests: Up to {room['capacity']}\n"
            f"Price: ₹{room['price_per_night']} per night\n"
            f"Rating: {room['rating']}/5\n\n"
        )

    return reply
# ----------------------------------
# ROOM CONVERSATION FOLLOW-UP
# ----------------------------------

def get_previous_rooms(conversation_history: list):

    for msg in reversed(conversation_history):

        if msg.get("role") == "assistant":

            rooms = msg.get("rooms", [])

            if rooms:
                return rooms

    return []


def create_room_followup_reply(message: str, rooms: list):

    message_lower = message.lower()

    if not rooms:
        return None

    # ----------------------------------
    # PRICE CALCULATION
    # ----------------------------------

    if any(word in message_lower for word in [
        "total price",
        "total cost",
        "how much",
        "cost for",
        "price for"
    ]):

        import re

        nights_match = re.search(
            r"(\d+)\s*nights?",
            message_lower
        )

        if nights_match:

            nights = int(nights_match.group(1))

            reply = "Here is the estimated cost for your stay:\n\n"

            for room in rooms:

                total = room["price_per_night"] * nights

                reply += (
                    f"🏨 {room['resort_name']}\n"
                    f"Room: {room['room_number']} ({room['room_type']})\n"
                    f"Price per night: ₹{room['price_per_night']}\n"
                    f"Duration: {nights} nights\n"
                    f"Estimated total: ₹{total}\n\n"
                )

            reply += (
                "This estimate is based on the listed nightly price. "
                "Additional charges, if any, may apply."
            )

            return reply

    # ----------------------------------
    # FAMILY SUITABILITY
    # ----------------------------------

    if any(word in message_lower for word in [
        "family",
        "suitable",
        "kids",
        "children",
        "child"
    ]):

        reply = "Here is the guest capacity information for your selected rooms:\n\n"

        for room in rooms:

            reply += (
                f"🏨 {room['resort_name']}\n"
                f"Room: {room['room_number']} ({room['room_type']})\n"
                f"Maximum capacity: {room['capacity']} guests\n"
                f"Description: {room['description']}\n\n"
            )

        reply += (
            "Room suitability depends on your family size. "
            "Tell me how many people are travelling if you'd like "
            "me to find a suitable room."
        )

        return reply

    return None
# ----------------------------------
# INTELLIGENT ROOM COMPARISON
# ----------------------------------

def create_room_recommendation_reply(message: str, rooms: list):

    message_lower = message.lower()

    if not rooms:
        return None

    # ----------------------------------
    # CHEAPER ROOM RECOMMENDATION
    # ----------------------------------

    if any(word in message_lower for word in [
        "cheaper",
        "cheapest room",
        "affordable room",
        "lower price",
        "budget room"
    ]):

        sorted_rooms = sorted(
            rooms,
            key=lambda room: room["price_per_night"]
        )

        reply = "Here are the most affordable rooms:\n\n"

        for room in sorted_rooms[:3]:

            reply += (
                f"🏨 {room['resort_name']} - {room['location']}\n"
                f"Room: {room['room_number']} ({room['room_type']})\n"
                f"Capacity: {room['capacity']} guests\n"
                f"Price: ₹{room['price_per_night']} per night\n"
                f"Rating: {room['rating']}/5\n\n"
            )

        return reply

    # ----------------------------------
    # BEST RATED ROOM RECOMMENDATION
    # ----------------------------------

    if any(word in message_lower for word in [
        "best rated",
        "highest rated",
        "best rating",
        "best room"
    ]):

        sorted_rooms = sorted(
            rooms,
            key=lambda room: room["rating"],
            reverse=True
        )

        reply = "Here are the highest-rated available rooms:\n\n"

        for room in sorted_rooms[:3]:

            reply += (
                f"🏨 {room['resort_name']} - {room['location']}\n"
                f"Room: {room['room_number']} ({room['room_type']})\n"
                f"Price: ₹{room['price_per_night']} per night\n"
                f"Rating: {room['rating']}/5\n\n"
            )

        return reply

    # ----------------------------------
    # ROOM COMPARISON
    # ----------------------------------

    if any(word in message_lower for word in [
        "compare",
        "comparison",
        "compare rooms",
        "difference between rooms"
    ]):

        reply = "Here is a comparison of the available rooms:\n\n"

        for room in rooms:

            reply += (
                f"🏨 {room['resort_name']} - {room['location']}\n"
                f"Room: {room['room_number']} ({room['room_type']})\n"
                f"Capacity: {room['capacity']} guests\n"
                f"Price: ₹{room['price_per_night']} per night\n"
                f"Rating: {room['rating']}/5\n"
                f"Description: {room['description']}\n\n"
            )

        return reply

    return None

# ----------------------------------
# PERSONALIZED ROOM RECOMMENDATIONS
# ----------------------------------

def create_personalized_recommendation(message: str, rooms: list):

    message_lower = message.lower()

    if not rooms:
        return None

    # Detect recommendation requests

    recommendation_keywords = [
        "recommend",
        "suggest",
        "best room for",
        "ideal room",
        "suitable room",
        "perfect room"
    ]

    is_recommendation = any(
        keyword in message_lower
        for keyword in recommendation_keywords
    )

    if not is_recommendation:
        return None

    # Rank matching rooms

    sorted_rooms = sorted(
        rooms,
        key=lambda room: (
            room["rating"],
            room["capacity"],
            -room["price_per_night"]
        ),
        reverse=True
    )

    best_room = sorted_rooms[0]

    reply = (
        "🌿 My Personalized StayScape Recommendation\n\n"
        f"I recommend {best_room['room_type']} "
        f"(Room {best_room['room_number']}) "
        f"at {best_room['resort_name']}, "
        f"{best_room['location']}!\n\n"
        "Why I recommend this room:\n\n"
        f"👨‍👩‍👧 Capacity: Up to {best_room['capacity']} guests\n"
        f"💰 Price: ₹{best_room['price_per_night']} per night\n"
        f"⭐ Resort Rating: {best_room['rating']}/5\n"
        f"🏨 Room Type: {best_room['room_type']}\n"
        f"📝 Description: {best_room['description']}\n\n"
        "This room is one of the best matches among the "
        "available options returned by your search. "
        "It balances guest capacity, price, and resort rating.\n\n"
        "Would you like to compare it with other available rooms?"
    )

    return reply

@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    message_lower = request.message.lower()

    # ----------------------------------
    # CONTEXT-AWARE ROOM FOLLOW-UP
    # ----------------------------------

    previous_rooms = get_previous_rooms(
        request.conversation_history
    )

    followup_reply = None

    if previous_rooms:
        followup_reply = create_room_followup_reply(
            request.message,
            previous_rooms
        )

    if followup_reply:
        return {
            "reply": followup_reply,
            "resorts": [],
            "rooms": previous_rooms
        }
    # ----------------------------------
    # ROOM RECOMMENDATIONS & COMPARISON
    # ----------------------------------

    recommendation_reply = None

    if previous_rooms:
        recommendation_reply = create_room_recommendation_reply(
            request.message,
            previous_rooms
        )

    if recommendation_reply:
        return {
            "reply": recommendation_reply,
            "resorts": [],
            "rooms": previous_rooms
        }
    # ----------------------------------
    # DETECT ROOM SEARCH REQUEST
    # ----------------------------------

    room_keywords = [
        "room",
        "rooms",
        "suite",
        "suites",
        "accommodation",
        "stay",
        "guest",
        "guests",
        "capacity",
        "available from",
        "available between",
        "check in",
        "check-in",
        "check out",
        "check-out",
        "book a room"
    ]

    is_room_search = any(
        keyword in message_lower
        for keyword in room_keywords
    )

 
    # ----------------------------------
    # ROOM SEARCH + PERSONALIZED AI
    # RECOMMENDATIONS
    # ----------------------------------

    if is_room_search:

        room_data = search_available_rooms(
            db,
            request.message
        )

        personalized_reply = create_personalized_recommendation(
            request.message,
            room_data
        )

        if personalized_reply:

            reply = personalized_reply

        else:

            reply = create_room_reply(
                request.message,
                room_data
            )

        return {
            "reply": reply,
            "resorts": [],
            "rooms": room_data
        }


    # ----------------------------------
    # FETCH ACTIVE RESORTS
    # ----------------------------------

    resorts = db.query(Resort).filter(
        Resort.is_active == True
    ).all()

    resort_data = [
        {
            "id": resort.id,
            "name": resort.name,
            "location": resort.location,
            "description": resort.description or "No description available",
            "price_per_night": resort.price_per_night,
            "rating": resort.rating or 0
        }
        for resort in resorts
    ]

    # ----------------------------------
    # RESORT FILTERING
    # ----------------------------------

    filtered_resorts = filter_resorts(
        request.message,
        resort_data
    )

    # ----------------------------------
    # AI RESPONSE
    # ----------------------------------

    reply = await generate_ai_response(
        request.message,
        filtered_resorts,
        request.conversation_history
    )

    if not filtered_resorts:

        reply = (
            "Sorry, I couldn't find any resorts matching your requirements. "
            "Try changing your location, budget, or rating preference."
        )

    return {
        "reply": reply,
        "resorts": filtered_resorts,
        "rooms": []
    }
