import { Link, useLocation } from "react-router-dom";
import { useState, useEffect, useRef } from "react";
import { getMyBookings } from "../services/api";

function BookingConfirmation() {
  const location = useLocation();

   const [booking, setBooking] = useState(location.state?.booking);

   const resort = location.state?.resort;
  const room = location.state?.room;

  const [statusAlert, setStatusAlert] = useState(null);

const previousStatus = useRef(
  location.state?.booking?.status?.toLowerCase()
);

  // Live Booking Status Tracking
  
useEffect(() => {
  if (!booking?.id) return;

  const refreshBookingStatus = async () => {
    try {
      const bookings = await getMyBookings();

      const latestBooking = bookings.find(
        (item) => Number(item.id) === Number(booking.id)
      );

      if (latestBooking) {
        const newStatus = latestBooking.status?.toLowerCase();

        if (
          previousStatus.current &&
          previousStatus.current !== newStatus
        ) {
          if (newStatus === "confirmed") {
            setStatusAlert({
              title: "🎉 Booking Confirmed!",
              message: "Your resort reservation has been approved.",
            });
          } else if (newStatus === "rejected") {
            setStatusAlert({
              title: "❌ Booking Rejected",
              message: "Your reservation was rejected by the admin.",
            });
          } else if (newStatus === "cancelled") {
            setStatusAlert({
              title: "⚠️ Booking Cancelled",
              message: "Your resort reservation has been cancelled.",
            });
          }
        }

        previousStatus.current = newStatus;
        setBooking(latestBooking);
      }
    } catch (error) {
      console.error("Failed to refresh booking status:", error);
    }
  };

  refreshBookingStatus();

  const interval = setInterval(refreshBookingStatus, 10000);

  return () => clearInterval(interval);
}, [booking?.id]);

  if (!booking) {
    return (
      <div className="booking-confirmation-page">
        {statusAlert && (
  <div className="booking-status-popup">
    <div className="booking-status-popup-content">
      <h2>{statusAlert.title}</h2>
      <p>{statusAlert.message}</p>

      <button
        onClick={() => setStatusAlert(null)}
        className="booking-status-popup-btn"
      >
        Got it
      </button>
    </div>
  </div>
)}
        <div className="confirmation-card">
          <h2>Reservation Details Unavailable</h2>
          <p>Please check your bookings to view your reservation details.</p>
          <Link to="/my-bookings" className="confirmation-primary-btn">
            View My Bookings
          </Link>
        </div>
      </div>
    );
  }

  const formatDate = (date) => {
    if (!date) return "Not available";

    return new Date(`${date}T00:00:00`).toLocaleDateString("en-IN", {
      day: "numeric",
      month: "long",
      year: "numeric",
    });
  };

  const nights =
    booking.check_in && booking.check_out
      ? Math.round(
          (new Date(`${booking.check_out}T00:00:00`) -
            new Date(`${booking.check_in}T00:00:00`)) /
            (1000 * 60 * 60 * 24)
        )
      : 0;

  const status = (booking.status || "pending").toLowerCase();

  const timelineSteps = [
    {
      title: "Booking Submitted",
      description: "Your reservation has been received.",
      icon: "📝",
      completed: true,
    },
    {
      title: "Awaiting Admin Approval",
      description: "Your reservation is waiting for review.",
      icon: "⏳",
      completed: status === "pending",
    },
    {
      title: "Booking Confirmed",
      description: "Your resort stay has been approved.",
      icon: "✅",
      completed: status === "confirmed",
    },
    {
      title: "Enjoy Your Stay",
      description: "Get ready for your unforgettable getaway!",
      icon: "🏝️",
      completed: status === "confirmed",
    },
  ];

  const isCancelled = status === "cancelled";
  const isRejected = status === "rejected";

  return (
    <div className="booking-confirmation-page">
      <div className="confirmation-card">
        <div className="confirmation-success-icon">
          {isCancelled || isRejected ? "!" : "✓"}
        </div>

        <span className="booking-eyebrow">STAYSCAPE RESERVATION</span>

        <h1>
          {isCancelled
            ? "Reservation Cancelled"
            : isRejected
            ? "Reservation Rejected"
            : status === "confirmed"
            ? "Reservation Confirmed!"
            : "Reservation Successful!"}
        </h1>

        <p className="confirmation-subtitle">
          Thank you for choosing StayScape. Your reservation details are below.
        </p>

        <div className="confirmation-booking-id">
          <span>Booking Reference</span>
          <strong>#{booking.id}</strong>
        </div>

        <div className="confirmation-status">
          <span>Current Status</span>
          <strong className={`status-${status}`}>
            {status.replace("_", " ").toUpperCase()}
          </strong>
        </div>

        <div className="live-status-indicator">
          <span className="live-status-dot"></span>
          Live booking status · Refreshes every 10 seconds
        </div>

        {!isCancelled && !isRejected && (
          <div className="booking-timeline">
            <span className="booking-eyebrow">RESERVATION JOURNEY</span>
            <h2>Track Your Booking</h2>

            {timelineSteps.map((step, index) => {
              const active = status === "pending" && index === 1;

              return (
                <div
                  className={`timeline-step ${
                    step.completed ? "timeline-completed" : ""
                  } ${active ? "timeline-active" : ""}`}
                  key={index}
                >
                  <div className="timeline-icon">
                    {step.completed ? "✓" : step.icon}
                  </div>

                  <div className="timeline-content">
                    <h3>{step.title}</h3>
                    <p>{step.description}</p>

                    {active && (
                      <span className="timeline-waiting-label">
                        Waiting for approval
                      </span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}

        <div className="confirmation-details">
          <h2>Your Stay Details</h2>

          <div className="confirmation-detail-row">
            <span>🏨 Resort</span>
            <strong>{resort?.name || "StayScape Resort"}</strong>
          </div>

          <div className="confirmation-detail-row">
            <span>📍 Location</span>
            <strong>{resort?.location || "Resort Destination"}</strong>
          </div>

          <div className="confirmation-detail-row">
            <span>🛏️ Room Type</span>
            <strong>{room?.room_type || "Reserved Room"}</strong>
          </div>

          <div className="confirmation-detail-row">
            <span>Room Number</span>
            <strong>#{room?.room_number || booking.room_id}</strong>
          </div>

          <div className="confirmation-detail-row">
            <span>📅 Check-in</span>
            <strong>{formatDate(booking.check_in)}</strong>
          </div>

          <div className="confirmation-detail-row">
            <span>📅 Check-out</span>
            <strong>{formatDate(booking.check_out)}</strong>
          </div>

          <div className="confirmation-detail-row">
            <span>🌙 Length of Stay</span>
            <strong>
              {nights} {nights === 1 ? "Night" : "Nights"}
            </strong>
          </div>

          <div className="confirmation-detail-row">
            <span>👥 Guests</span>
            <strong>{booking.guests}</strong>
          </div>

          <div className="confirmation-total">
            <span>Total Booking Price</span>
            <strong>
              ₹{Number(booking.total_price || 0).toLocaleString("en-IN")}
            </strong>
          </div>
        </div>

        <div className="confirmation-note">
          <p>
            {status === "pending"
              ? "✨ Your reservation is saved and waiting for admin approval. You can track its status in My Bookings."
              : status === "confirmed"
              ? "🎉 Your reservation is confirmed! Get ready for a wonderful StayScape experience."
              : status === "cancelled"
              ? "Your reservation has been cancelled."
              : status === "rejected"
              ? "Your reservation was rejected by the administrator."
              : "Please check My Bookings for the latest reservation information."}
          </p>
        </div>

        <div className="confirmation-actions">
          <Link to="/my-bookings" className="confirmation-primary-btn">
            View My Bookings →
          </Link>

          <Link to="/resorts" className="confirmation-secondary-btn">
            Explore More Resorts
          </Link>
        </div>
      </div>
    </div>
  );
}

export default BookingConfirmation;
