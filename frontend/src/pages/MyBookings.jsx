import { useState, useEffect } from "react";
import { getMyBookings, cancelBooking } from "../services/api";
import { Link } from "react-router-dom";

function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [cancellingId, setCancellingId] = useState(null);

  const fetchBookings = async () => {
    try {
      const data = await getMyBookings();
      setBookings(data);
      setError("");
    } catch (err) {
      setError(err.message || "Failed to load bookings");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBookings();
  }, []);

  const handleCancelBooking = async (bookingId) => {
    const confirmCancel = window.confirm(
      `Are you sure you want to cancel Booking ID ${bookingId}?`
    );

    if (!confirmCancel) return;

    const reason = window.prompt(
      "Please enter your cancellation reason:",
      "Change of plans"
    );

    if (reason === null || reason.trim().length < 3) {
      alert("Cancellation reason must contain at least 3 characters.");
      return;
    }

    try {
      setCancellingId(bookingId);
      setMessage("");
      setError("");

      await cancelBooking(bookingId, reason.trim());

      setMessage(`Booking ID ${bookingId} cancelled successfully.`);

      await fetchBookings();
    } catch (err) {
      setError(err.message || "Booking cancellation failed");
    } finally {
      setCancellingId(null);
    }
  };

  if (loading) {
    return (
      <div className="my-bookings-page">
        <div className="my-bookings-overlay">
          <h2 className="bookings-loading">Loading your bookings...</h2>
        </div>
      </div>
    );
  }

  if (error && bookings.length === 0) {
    return (
      <div className="my-bookings-page">
        <div className="my-bookings-overlay">
          <h2 className="bookings-error">{String(error)}</h2>
        </div>
      </div>
    );
  }

  return (
    <div className="my-bookings-page">
      <div className="my-bookings-overlay">
        <div className="bookings-container">
          <div className="bookings-header">
            <span className="bookings-eyebrow">YOUR STAYSCAPE JOURNEY</span>
            <h1>My Bookings</h1>
            <p>Manage your reservations and explore your upcoming escapes.</p>
          </div>

          {message && (
            <div className="booking-alert booking-success">
              {message}
            </div>
          )}

          {error && (
            <div className="booking-alert booking-error">
              {error}
            </div>
          )}

          {bookings.length === 0 ? (
            <div className="empty-bookings-card">
              <h2>No Bookings Yet</h2>
              <p>Your next relaxing getaway is waiting for you.</p>
              <Link to="/resorts" className="explore-bookings-btn">
                Explore Resorts
              </Link>
            </div>
          ) : (
            <div className="bookings-list">
              {bookings.map((booking) => (
                <div className="booking-card" key={booking.id}>
                  <div className="booking-card-header">
                    <div>
                      <span className="booking-label">RESERVATION</span>
                      <h3>Booking ID: {booking.id}</h3>
                    </div>

                    <span
                      className={`booking-status status-${booking.status}`}
                    >
                      {booking.status}
                    </span>
                  </div>

                  <div className="booking-details-grid">
                    <div className="booking-detail">
                      <span>Room</span>
                      <strong>Room {booking.room_id}</strong>
                    </div>

                    <div className="booking-detail">
                      <span>Check-in</span>
                      <strong>{booking.check_in}</strong>
                    </div>

                    <div className="booking-detail">
                      <span>Check-out</span>
                      <strong>{booking.check_out}</strong>
                    </div>

                    <div className="booking-detail">
                      <span>Guests</span>
                      <strong>{booking.guests} Guests</strong>
                    </div>
                  </div>

                  <div className="booking-card-footer">
                    <div className="booking-total">
                      <span>Total Price</span>
                      <strong>₹{booking.total_price}</strong>
                    </div>

                    <Link
                      to={`/booking-history/${booking.id}`}
                      className="booking-history-btn"
                    >
                      View Booking History
                    </Link>
                  </div>

                  {booking.status === "cancelled" && (
                    <div className="cancellation-details">
                      <h4>Cancellation Details</h4>

                      <p>
                        <strong>Reason:</strong>{" "}
                        {booking.cancellation_reason || "Change of plans"}
                      </p>

                      <p>
                        <strong>Cancelled At:</strong>{" "}
                        {booking.cancelled_at
                          ? new Date(
                              booking.cancelled_at
                            ).toLocaleString()
                          : "Not available"}
                      </p>

                      <p>
                        <strong>Refund Eligible:</strong>{" "}
                        {booking.refund_eligible ? "Yes" : "No"}
                      </p>
                    </div>
                  )}

                  {["pending", "confirmed"].includes(booking.status) && (
                    <button
                      className="cancel-booking-btn"
                      onClick={() => handleCancelBooking(booking.id)}
                      disabled={cancellingId === booking.id}
                    >
                      {cancellingId === booking.id
                        ? "Cancelling..."
                        : "Cancel Booking"}
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default MyBookings;