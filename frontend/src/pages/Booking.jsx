import { useState, useEffect } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import {
  createBooking,
  getRoomById,
  getResortById,
} from "../services/api";

function Booking() {
  const { roomId } = useParams();

  const [checkIn, setCheckIn] = useState("");
  const [checkOut, setCheckOut] = useState("");
  const [guests, setGuests] = useState(1);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const [room, setRoom] = useState(null);
  const [resort, setResort] = useState(null);
  const [fetchingDetails, setFetchingDetails] = useState(true);
  const [detailsError, setDetailsError] = useState("");

  const today = new Date().toISOString().split("T")[0];
  const navigate = useNavigate();

  // Fetch room and resort information
  useEffect(() => {
    const fetchBookingDetails = async () => {
      try {
        setFetchingDetails(true);
        setDetailsError("");

        const roomData = await getRoomById(roomId);
        setRoom(roomData);

        const resortData = await getResortById(roomData.resort_id);
        setResort(resortData);
      } catch (err) {
        setDetailsError(err.message || "Unable to load room details.");
      } finally {
        setFetchingDetails(false);
      }
    };

    fetchBookingDetails();
  }, [roomId]);

  // Calculate number of nights
  const calculateNights = () => {
    if (!checkIn || !checkOut || checkOut <= checkIn) {
      return 0;
    }

    const start = new Date(`${checkIn}T00:00:00`);
    const end = new Date(`${checkOut}T00:00:00`);

    return Math.round((end - start) / (1000 * 60 * 60 * 24));
  };

  const nights = calculateNights();

  // Calculate estimated booking amount
  const pricePerNight = Number(room?.price_per_night || 0);
  const estimatedTotal = pricePerNight * nights;

  // Submit booking
  const handleBooking = async (e) => {
    e.preventDefault();
    setMessage("");
    setSuccess(false);

    if (!room) {
      setMessage("Room details are not available.");
      return;
    }

    if (checkIn < today) {
      setMessage("Check-in date cannot be in the past.");
      return;
    }

    if (checkOut <= checkIn) {
      setMessage("Check-out date must be after check-in date.");
      return;
    }

    if (room.capacity && guests > room.capacity) {
      setMessage(`This room can accommodate a maximum of ${room.capacity} guests.`);
      return;
    }

    setLoading(true);

    try {
      const data = await createBooking({
        room_id: Number(roomId),
        check_in: checkIn,
        check_out: checkOut,
        guests: Number(guests),
      });

     navigate("/booking-confirmation", {
  state: {
    booking: data,
    resort: resort,
    room: room,
  },
});
    } catch (err) {
      setMessage(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (fetchingDetails) {
    return (
      <div className="premium-booking-page">
        <div className="premium-booking-card">
          <h2>Preparing Your Reservation...</h2>
          <p>Loading resort and room information.</p>
        </div>
      </div>
    );
  }

  if (detailsError) {
    return (
      <div className="premium-booking-page">
        <div className="premium-booking-card">
          <h2>Unable to Load Booking Details</h2>
          <p>{detailsError}</p>
          <Link to="/resorts" className="booking-view-link">
            Explore Resorts
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="premium-booking-page">
      <div className="booking-breadcrumb">
        <Link to="/">Home</Link>
        <span> / </span>
        <Link to="/resorts">Resorts</Link>
        <span> / Reservation</span>
      </div>

      <section className="booking-hero">
        <span className="booking-eyebrow">
          STAYSCAPE EXCLUSIVE COLLECTION
        </span>
        <h1>Your Perfect Escape Awaits</h1>
        <p>
          Reserve your stay and prepare for an unforgettable resort experience.
        </p>
      </section>

      <div className="premium-booking-layout">
        <div className="premium-booking-card">
          <div className="booking-card-heading">
            <div>
              <span className="booking-eyebrow">YOUR RESERVATION</span>
              <h2>Book Your Stay</h2>
              <p>Complete your details to reserve your room.</p>
            </div>

            <div className="booking-room-badge">
              🏨 Room #{room.room_number || room.id}
            </div>
          </div>

          <div className="booking-form-section">
            <span className="booking-eyebrow">YOUR DESTINATION</span>
            <h3>{resort.name}</h3>
            <p>📍 {resort.location}</p>
            <p>
              🛏️ {room.room_type} | Room #{room.room_number || room.id}
            </p>
            <p>👥 Maximum Capacity: {room.capacity} Guests</p>
          </div>

          <form onSubmit={handleBooking} className="premium-booking-form">
            <div className="booking-form-section">
              <h3>📅 Your Stay</h3>

              <div className="booking-date-grid">
                <div className="booking-field">
                  <label>Check-in Date</label>
                  <input
                    type="date"
                    min={today}
                    value={checkIn}
                    onChange={(e) => {
                      setCheckIn(e.target.value);

                      if (checkOut && e.target.value >= checkOut) {
                        setCheckOut("");
                      }
                    }}
                    required
                  />
                  <small>Arrival date</small>
                </div>

                <div className="booking-field">
                  <label>Check-out Date</label>
                  <input
                    type="date"
                    min={checkIn || today}
                    value={checkOut}
                    onChange={(e) => setCheckOut(e.target.value)}
                    required
                  />
                  <small>Departure date</small>
                </div>
              </div>
            </div>

            <div className="booking-form-section">
              <h3>👥 Guests</h3>

              <div className="booking-field">
                <label>Number of Guests</label>

                <select
                  value={guests}
                  onChange={(e) => setGuests(Number(e.target.value))}
                  required
                >
                  {Array.from(
                    { length: Math.min(room.capacity || 6, 6) },
                    (_, i) => i + 1
                  ).map((count) => (
                    <option key={count} value={count}>
                      {count} {count === 1 ? "Guest" : "Guests"}
                    </option>
                  ))}
                </select>

                <small>Choose the number of guests staying in your room.</small>
              </div>
            </div>

            <div className="booking-form-section booking-summary">
              <h3>✨ Reservation Summary</h3>

              <div className="booking-summary-row">
                <span>Resort</span>
                <strong>{resort.name}</strong>
              </div>

              <div className="booking-summary-row">
                <span>Room Type</span>
                <strong>{room.room_type}</strong>
              </div>

              <div className="booking-summary-row">
                <span>Room Number</span>
                <strong>#{room.room_number || room.id}</strong>
              </div>

              <div className="booking-summary-row">
                <span>Guests</span>
                <strong>{guests}</strong>
              </div>

              <div className="booking-summary-row">
                <span>Length of Stay</span>
                <strong>
                  {nights} {nights === 1 ? "Night" : "Nights"}
                </strong>
              </div>

              <div className="booking-summary-row">
                <span>Price Per Night</span>
                <strong>₹{pricePerNight.toLocaleString("en-IN")}</strong>
              </div>

              <div className="booking-summary-row booking-total-row">
                <span>Estimated Total</span>
                <strong>₹{estimatedTotal.toLocaleString("en-IN")}</strong>
              </div>

              <div className="booking-summary-note">
                This is an estimated price. The final booking amount is
                calculated and confirmed by the StayScape backend.
              </div>
            </div>

            <button
              type="submit"
              className="premium-booking-submit"
              disabled={loading || nights <= 0 || !room.is_available}
            >
              {loading
                ? "Processing Reservation..."
                : !room.is_available
                ? "Room Currently Unavailable"
                : "Confirm My Reservation →"}
            </button>
          </form>

          {message && (
            <div
              className={`booking-feedback ${
                success ? "booking-success" : "booking-error"
              }`}
            >
              {success && <span className="booking-success-icon">✓</span>}
              <p>{message}</p>

              {success && (
                <Link to="/my-bookings" className="booking-view-link">
                  View My Bookings →
                </Link>
              )}
            </div>
          )}
        </div>

        <aside className="premium-booking-sidebar">
          <div className="booking-sidebar-image">
            <img
              src="https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=900&q=85"
              alt="Luxury resort swimming pool"
            />

            <div className="booking-sidebar-image-overlay">
              <span>STAYSCAPE</span>
              <h3>Escape the Ordinary</h3>
            </div>
          </div>

          <div className="booking-sidebar-content">
            <span className="booking-eyebrow">YOUR EXPERIENCE</span>
            <h3>A Stay to Remember</h3>

            <div className="booking-benefit">
              <span>✓</span>
              <p>Beautiful resort destinations</p>
            </div>

            <div className="booking-benefit">
              <span>✓</span>
              <p>Simple and convenient reservations</p>
            </div>

            <div className="booking-benefit">
              <span>✓</span>
              <p>Comfort designed around your stay</p>
            </div>

            <div className="booking-security-note">
              🔒 Your reservation details are securely processed.
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}

export default Booking;
