import re
import calendar

from datetime import date, datetime, timedelta

from sqlalchemy.orm import Session

from app.models.room import Room
from app.models.resort import Resort
from app.models.booking import Booking


# -----------------------------------
# NATURAL DATE PARSER
# -----------------------------------

def get_next_weekday(start_date, weekday):
    """
    Find the next occurrence of a weekday.
    Monday = 0, Sunday = 6
    """

    days_ahead = (weekday - start_date.weekday()) % 7

    if days_ahead == 0:
        days_ahead = 7

    return start_date + timedelta(days=days_ahead)


def parse_natural_dates(message):
    """
    Supports:
    - 2027-01-10 to 2027-01-13
    - January 10 to January 13
    - January 10 to 13
    - January 10
    - tomorrow
    - today
    - this weekend
    - next weekend
    - next Friday to Sunday
    """

    message_lower = message.lower()

    today = date.today()

    check_in = None
    check_out = None

    # -----------------------------------
    # ISO DATE FORMAT
    # -----------------------------------

    iso_match = re.search(
        r"from\s+(\d{4}-\d{2}-\d{2})\s+to\s+(\d{4}-\d{2}-\d{2})",
        message_lower
    )

    if not iso_match:

        iso_match = re.search(
            r"(\d{4}-\d{2}-\d{2})\s+to\s+(\d{4}-\d{2}-\d{2})",
            message_lower
        )

    if iso_match:

        try:

            check_in = date.fromisoformat(
                iso_match.group(1)
            )

            check_out = date.fromisoformat(
                iso_match.group(2)
            )

            if check_out > check_in:
                return check_in, check_out

        except ValueError:
            pass

    # -----------------------------------
    # THIS WEEKEND
    # -----------------------------------

    if "this weekend" in message_lower:

        saturday = today + timedelta(
            days=(5 - today.weekday()) % 7
        )

        if today.weekday() == 5:
            saturday = today

        check_in = saturday
        check_out = saturday + timedelta(days=2)

        return check_in, check_out

    # -----------------------------------
    # NEXT WEEKEND
    # -----------------------------------

    if "next weekend" in message_lower:

        saturday = today + timedelta(
            days=(5 - today.weekday()) % 7
        )

        if saturday == today:
            saturday += timedelta(days=7)

        saturday += timedelta(days=7)

        check_in = saturday
        check_out = saturday + timedelta(days=2)

        return check_in, check_out

    # -----------------------------------
    # TODAY / TOMORROW
    # -----------------------------------

    if "tomorrow" in message_lower:

        check_in = today + timedelta(days=1)
        check_out = check_in + timedelta(days=1)

        return check_in, check_out

    if re.search(r"\btoday\b", message_lower):

        check_in = today
        check_out = today + timedelta(days=1)

        return check_in, check_out

    # -----------------------------------
    # NEXT WEEKDAY TO WEEKDAY
    # Example: next Friday to Sunday
    # -----------------------------------

    weekdays = {
        "monday": 0,
        "tuesday": 1,
        "wednesday": 2,
        "thursday": 3,
        "friday": 4,
        "saturday": 5,
        "sunday": 6
    }

    weekday_match = re.search(
        r"next\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\s+to\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)",
        message_lower
    )

    if weekday_match:

        check_in = get_next_weekday(
            today,
            weekdays[weekday_match.group(1)]
        )

        check_out = check_in + timedelta(
            days=(
                weekdays[weekday_match.group(2)]
                - weekdays[weekday_match.group(1)]
            ) % 7
        )

        if check_out == check_in:
            check_out += timedelta(days=7)

        return check_in, check_out

    # -----------------------------------
    # MONTH NAME DATE RANGE
    # Example: January 10 to January 13
    # Example: January 10 to 13
    # -----------------------------------

    months = {
        month.lower(): index
        for index, month in enumerate(calendar.month_name)
        if month
    }

    months.update({
        month.lower(): index
        for index, month in enumerate(calendar.month_abbr)
        if month
    })

    month_pattern = (
        r"(january|february|march|april|may|june|july|august|"
        r"september|october|november|december|jan|feb|mar|apr|"
        r"jun|jul|aug|sep|sept|oct|nov|dec)"
    )

    month_match = re.search(
        rf"{month_pattern}\s+(\d{{1,2}})"
        rf"(?:st|nd|rd|th)?"
        rf"(?:\s*,?\s*(\d{{4}}))?"
        rf"\s+to\s+"
        rf"(?:{month_pattern}\s+)?"
        rf"(\d{{1,2}})"
        rf"(?:st|nd|rd|th)?"
        rf"(?:\s*,?\s*(\d{{4}}))?",
        message_lower
    )

    if month_match:

        start_month = months[month_match.group(1)]
        start_day = int(month_match.group(2))

        start_year = int(
            month_match.group(3)
        ) if month_match.group(3) else today.year

        end_month_text = month_match.group(4)

        end_month = (
            months[end_month_text]
            if end_month_text
            else start_month
        )

        end_day = int(month_match.group(5))

        end_year = (
            int(month_match.group(6))
            if month_match.group(6)
            else start_year
        )

        try:

            check_in = date(
                start_year,
                start_month,
                start_day
            )

            check_out = date(
                end_year,
                end_month,
                end_day
            )

            # If no year was specified and dates are already past,
            # assume the user means the upcoming year.

            if (
                not month_match.group(3)
                and not month_match.group(6)
                and check_in < today
            ):

                check_in = date(
                    today.year + 1,
                    start_month,
                    start_day
                )

                check_out = date(
                    check_in.year,
                    end_month,
                    end_day
                )

                if check_out < check_in:

                    check_out = date(
                        check_in.year + 1,
                        end_month,
                        end_day
                    )

            if check_out > check_in:

                return check_in, check_out

        except ValueError:
            pass

    # -----------------------------------
    # SINGLE MONTH DATE
    # Example: January 10
    # -----------------------------------

    single_date_match = re.search(
        rf"{month_pattern}\s+(\d{{1,2}})"
        rf"(?:st|nd|rd|th)?"
        rf"(?:\s*,?\s*(\d{{4}}))?",
        message_lower
    )

    if single_date_match:

        month = months[
            single_date_match.group(1)
        ]

        day = int(
            single_date_match.group(2)
        )

        year = (
            int(single_date_match.group(3))
            if single_date_match.group(3)
            else today.year
        )

        try:

            check_in = date(
                year,
                month,
                day
            )

            if (
                not single_date_match.group(3)
                and check_in < today
            ):

                check_in = date(
                    today.year + 1,
                    month,
                    day
                )

            check_out = check_in + timedelta(days=1)

            return check_in, check_out

        except ValueError:
            pass

    return None, None


# -----------------------------------
# ROOM SEARCH
# -----------------------------------

def search_available_rooms(
    db: Session,
    message: str
):

    message_lower = message.lower()

    # Fetch active rooms and active resorts

    query = (
        db.query(Room, Resort)
        .join(Resort, Room.resort_id == Resort.id)
        .filter(
            Room.is_active == True,
            Room.is_available == True,
            Resort.is_active == True
        )
    )

    results = query.all()

    room_data = []

    # -----------------------------------
    # LOCATION FILTER
    # -----------------------------------

    locations = list(set(
        resort.location.lower()
        for room, resort in results
    ))

    selected_location = None

    for location in locations:

        if location in message_lower:

            selected_location = location

            break

    # -----------------------------------
    # GUEST CAPACITY FILTER
    # -----------------------------------

    guests_match = re.search(
        r"(\d+)\s*(?:guests|people|persons|person|members)",
        message_lower
    )

    required_guests = None

    if guests_match:

        required_guests = int(
            guests_match.group(1)
        )

       
    # -----------------------------------
    # PRICE FILTER
    # -----------------------------------

    budget_match = re.search(
        r"(?:below|under|less than|within|maximum|max|budget(?: of)?)\s*₹?\s*([\d,]+)",
        message_lower
    )

    max_budget = None

    if budget_match:

        max_budget = int(
            budget_match.group(1).replace(",", "")
        )
    # -----------------------------------
    # SMART RECOMMENDATION FILTERS
    # -----------------------------------

    cheapest_request = any(word in message_lower for word in [
        "cheapest",
        "cheaper",
        "lowest price",
        "most affordable",
        "budget friendly"
    ])

    best_rated_request = any(word in message_lower for word in [
        "best rated",
        "highest rated",
        "best rating",
        "top rated"
    ])

    luxury_request = any(word in message_lower for word in [
        "luxury",
        "luxurious",
        "premium room"
    ])

    family_request = any(word in message_lower for word in [
        "family room",
        "room for family",
        "family friendly"
    ])
        # -----------------------------------
    # VIEW PREFERENCE FILTER
    # -----------------------------------

    view_keywords = [
        "mountain view",
        "mountain-facing",
        "valley view",
        "garden view",
        "lake view",
        "sea view",
        "ocean view",
        "forest view"
    ]

    selected_view = None

    for view in view_keywords:

        if view in message_lower:

            selected_view = view.replace("-facing", "")

            break
    # -----------------------------------
    # ROOM TYPE FILTER
    # -----------------------------------

    room_types = [
        "deluxe",
        "suite",
        "standard",
        "premium",
        "family",
        "luxury",
        "single",
        "double"
    ]

    selected_room_type = None

    for room_type in room_types:

        if room_type in message_lower:

            selected_room_type = room_type

            break

    # -----------------------------------
    # NATURAL DATE FILTER
    # -----------------------------------

    check_in, check_out = parse_natural_dates(
        message
    )

    # -----------------------------------
    # FILTER ROOMS
    # -----------------------------------

    for room, resort in results:

        # Location

        if selected_location:

            if selected_location not in resort.location.lower():

                continue

        # Capacity

        if required_guests:

            if room.capacity < required_guests:

                continue

        # Budget

        if max_budget:

            if room.price_per_night > max_budget:

                continue

        # Room type

        if selected_room_type:

            if selected_room_type not in room.room_type.lower():

                continue
        # -----------------------------------
        # VIEW PREFERENCE
        # -----------------------------------

        if selected_view:

            room_description = (
                room.description or ""
            ).lower()

            if selected_view not in room_description:

                 continue
 
        # -----------------------------------
        # BOOKING DATE AVAILABILITY
        # -----------------------------------

        if check_in and check_out:

            if check_out <= check_in:

                continue

            overlapping_booking = db.query(Booking).filter(
                Booking.room_id == room.id,
                Booking.status.notin_(["cancelled", "rejected"]),
                Booking.check_in < check_out,
                Booking.check_out > check_in
            ).first()

            if overlapping_booking:

                continue

        # -----------------------------------
        # ROOM DATA
        # -----------------------------------

        room_data.append(
            {
                "room_id": room.id,
                "resort_id": resort.id,
                "resort_name": resort.name,
                "location": resort.location,
                "room_number": room.room_number,
                "room_type": room.room_type,
                "description": room.description or "No description available",
                "capacity": room.capacity,
                "price_per_night": room.price_per_night,
                "rating": resort.rating or 0,
                "available": True
            }
        )

    
    # -----------------------------------
    # SMART ROOM SORTING
    # -----------------------------------

    if cheapest_request:

        room_data.sort(
            key=lambda room: room["price_per_night"]
        )

    elif best_rated_request:

        room_data.sort(
            key=lambda room: (
                room["rating"],
                -room["price_per_night"]
            ),
            reverse=True
        )

    elif luxury_request:

        room_data.sort(
            key=lambda room: (
                room["rating"],
                room["price_per_night"]
            ),
            reverse=True
        )

    elif family_request:

        room_data.sort(
            key=lambda room: (
                room["capacity"],
                -room["price_per_night"]
            ),
            reverse=True
        )

    elif max_budget is not None:

        room_data.sort(
            key=lambda room: (
                room["rating"],
                -room["price_per_night"]
            ),
            reverse=True
        )

    else:

        room_data.sort(
            key=lambda room: room["price_per_night"]
        )

    return room_data  