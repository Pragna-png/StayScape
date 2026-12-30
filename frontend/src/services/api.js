const API_BASE_URL = "http://127.0.0.1:8000";

export async function getResorts() {
  const response = await fetch(`${API_BASE_URL}/resorts/`);

  if (!response.ok) {
    throw new Error("Failed to fetch resorts");
  }

  return response.json();
}

export async function loginUser(email, password) {
  const response = await fetch("http://127.0.0.1:8000/auth/login", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      email: email,
      password: password,
    }),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Login failed");
  }

  return data;
}

export async function registerUser(userData) {
  const response = await fetch("http://127.0.0.1:8000/auth/register", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(userData),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Registration failed");
  }

  return data;
}
export async function getCurrentUser() {
  const token = localStorage.getItem("access_token");

  const response = await fetch("http://127.0.0.1:8000/auth/me", {
    method: "GET",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch user details");
  }

  return data;
}
export async function getResortById(resortId) {
  const response = await fetch(
    `http://127.0.0.1:8000/resorts/${resortId}`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch resort details");
  }

  return data;
}
export async function getRoomsByResort(resortId) {
  const response = await fetch(
    `http://127.0.0.1:8000/rooms/?resort_id=${resortId}`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch rooms");
  }

  return data;
}

export async function createBooking(bookingData) {
  const token = localStorage.getItem("access_token");

  const response = await fetch("http://127.0.0.1:8000/bookings/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(bookingData),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Booking failed. Please check your booking details."
    );
  }

  return data;
}

export const getMyBookings = async () => {
  const token = localStorage.getItem("access_token");

  const response = await fetch("http://127.0.0.1:8000/bookings/my-bookings/", {
    method: "GET",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  const data = await response.json();

 console.log("My Bookings API Response:", JSON.stringify(data, null, 2));

  if (!response.ok) {
    const errorMessage =
      typeof data.detail === "string"
        ? data.detail
        : JSON.stringify(data.detail || "Failed to fetch bookings");

    throw new Error(errorMessage);
  }

  return Array.isArray(data) ? data : [];

};
export async function cancelBooking(bookingId, cancellationReason) {
    const token = localStorage.getItem("access_token");

    const response = await fetch(
        `http://127.0.0.1:8000/bookings/${bookingId}/cancel?cancellation_reason=${encodeURIComponent(cancellationReason)}`,
        {
            method: "PUT",
            headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${token}`,
            },
        }
    );

    const data = await response.json();

    if (!response.ok) {
        const errorMessage =
            typeof data.detail === "string"
                ? data.detail
                : JSON.stringify(data.detail || data);

        throw new Error(errorMessage || "Booking cancellation failed");
    }

    return data;
}
export async function getBookingActivity(bookingId) {
  const token = localStorage.getItem("access_token");

  const response = await fetch(
    `${API_BASE_URL}/bookings/${bookingId}/activity`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch booking activity");
  }

  return data;
}
// Submit Resort Review
export async function submitReview(reviewData) {
  const token = localStorage.getItem("access_token");

  const response = await fetch(`${API_BASE_URL}/reviews/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(reviewData),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Failed to submit review"
    );
  }

  return data;
}

// Get Resort Reviews
export async function getResortReviews(resortId) {
  const response = await fetch(
    `${API_BASE_URL}/reviews/resort/${resortId}`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error("Failed to fetch resort reviews");
  }

  return data;
}
// Add Resort to Favorites
export async function addFavorite(resortId) {
  const token = localStorage.getItem("access_token");

  const response = await fetch(`${API_BASE_URL}/favorites/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ resort_id: Number(resortId) }),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Failed to add favorite"
    );
  }

  return data;
}

// Get My Favorites
export async function getFavorites() {
  const token = localStorage.getItem("access_token");

  const response = await fetch(`${API_BASE_URL}/favorites/`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error("Failed to fetch favorites");
  }

  return data;
}
// Remove Resort from Favorites
export async function removeFavorite(favoriteId) {
  const token = localStorage.getItem("access_token");

  const response = await fetch(
    `${API_BASE_URL}/favorites/${favoriteId}`,
    {
      method: "DELETE",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  if (!response.ok) {
    const data = await response.json();

    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Failed to remove favorite"
    );
  }

  return true;
}
// Get Resort Gallery Images
export async function getResortImages(resortId) {
  const response = await fetch(
    `${API_BASE_URL}/resort-images/resort/${resortId}`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch resort images");
  }

  return data;
}

// Get Resort Amenities
export async function getResortAmenities(resortId) {
  const response = await fetch(
    `${API_BASE_URL}/amenities/resort/${resortId}`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch resort amenities");
  }

  return data;
}
// Get Room Details by ID
export async function getRoomById(roomId) {
  const response = await fetch(`${API_BASE_URL}/rooms/${roomId}`);

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch room details");
  }

  return data;
}
// Get Customer Notifications
export async function getNotifications() {
  const token = localStorage.getItem("access_token");

  const response = await fetch(`${API_BASE_URL}/notifications/`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch notifications");
  }

  return data;
}

// Get Unread Notification Count
export async function getUnreadNotificationCount() {
  const token = localStorage.getItem("access_token");

  const response = await fetch(
    `${API_BASE_URL}/notifications/unread-count`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to fetch unread count");
  }

  return data;
}

// Mark Notification as Read
export async function markNotificationAsRead(notificationId) {
  const token = localStorage.getItem("access_token");

  const response = await fetch(
    `${API_BASE_URL}/notifications/${notificationId}/read`,
    {
      method: "PUT",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Failed to mark notification as read");
  }

  return data;
}