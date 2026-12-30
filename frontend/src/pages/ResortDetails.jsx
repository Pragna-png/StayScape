import { useParams, Link } from "react-router-dom";
import { useState, useEffect } from "react";
import {
  getResortById,
  getRoomsByResort,
  addFavorite,
  getResortImages,
  getResortAmenities,
} from "../services/api";
import ResortReviews from "../components/ResortReviews";

function ResortDetails() {
  const { resortId } = useParams();

  const [resort, setResort] = useState(null);
  const [rooms, setRooms] = useState([]);
  const [galleryImages, setGalleryImages] = useState([]);
  const [amenities, setAmenities] = useState([]);

  const [loadingRooms, setLoadingRooms] = useState(true);
  const [loadingGallery, setLoadingGallery] = useState(true);
  const [loadingAmenities, setLoadingAmenities] = useState(true);

  const [error, setError] = useState("");
  const [favoriteMessage, setFavoriteMessage] = useState("");

  const fallbackImages = [
    "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=1400&q=90",
    "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1000&q=85",
    "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=1000&q=85",
    "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1000&q=85",
  ];

  useEffect(() => {
    setError("");
    setResort(null);
    setLoadingRooms(true);
    setLoadingGallery(true);
    setLoadingAmenities(true);

    getResortById(resortId)
      .then((data) => setResort(data))
      .catch((err) => setError(err.message));

    getRoomsByResort(resortId)
      .then((data) => setRooms(Array.isArray(data) ? data : []))
      .catch((err) => setError(err.message))
      .finally(() => setLoadingRooms(false));

    getResortImages(resortId)
      .then((data) => {
        const activeImages = Array.isArray(data)
          ? data.filter((image) => image.is_active !== false)
          : [];

        setGalleryImages(activeImages);
      })
      .catch(() => setGalleryImages([]))
      .finally(() => setLoadingGallery(false));

    getResortAmenities(resortId)
      .then((data) => {
        const activeAmenities = Array.isArray(data)
          ? data.filter(
              (amenity) =>
                amenity.is_active !== false &&
                amenity.is_available !== false
            )
          : [];

        setAmenities(activeAmenities);
      })
      .catch(() => setAmenities([]))
      .finally(() => setLoadingAmenities(false));
  }, [resortId]);

  async function handleAddFavorite() {
    try {
      await addFavorite(resortId);
      setFavoriteMessage("❤️ Resort added to your wishlist!");
    } catch (err) {
      setFavoriteMessage(err.message);
    }
  }

  function getGalleryImage(index) {
    if (galleryImages.length > 0) {
      return galleryImages[index % galleryImages.length].image_url;
    }

    return fallbackImages[index % fallbackImages.length];
  }

  function handleImageError(event) {
    event.currentTarget.onerror = null;
    event.currentTarget.src = fallbackImages[0];
  }

  if (error) {
    return (
      <div className="resort-details-message">
        <h2>Unable to load resort</h2>
        <p>{error}</p>
        <Link to="/resorts">← Back to Resorts</Link>
      </div>
    );
  }

  if (!resort) {
    return (
      <div className="resort-details-message">
        <div className="loading-spinner"></div>
        <p>Loading your resort experience...</p>
      </div>
    );
  }

  const availableRooms = rooms.filter(
    (room) => room.is_available && room.is_active !== false
  );

  return (
    <div className="luxury-resort-details">

      {/* BREADCRUMB */}

      <div className="resort-details-breadcrumb">
        <Link to="/">Home</Link>
        <span>/</span>
        <Link to="/resorts">Resorts</Link>
        <span>/</span>
        <span>{resort.name}</span>
      </div>

      {/* RESORT HEADER */}

      <section className="resort-details-intro">
        <div className="resort-intro-text">
          <span className="resort-details-eyebrow">
            STAYSCAPE EXCLUSIVE COLLECTION
          </span>

          <h1>{resort.name}</h1>

          <p className="resort-details-location">
            📍 {resort.location}
          </p>
        </div>

        <div className="resort-details-rating">
          <span>⭐</span>
          <strong>{resort.rating ?? "New"}</strong>
          <small>Resort Rating</small>
        </div>
      </section>

      {/* RESORT IMAGE GALLERY */}

      <section className="resort-gallery">
        {loadingGallery ? (
          <div className="resort-gallery-main">
            <img src={fallbackImages[0]} alt="Loading resort gallery" />
            <span className="resort-gallery-caption">
              Loading resort gallery...
            </span>
          </div>
        ) : (
          <>
            <div className="resort-gallery-main">
              <img
                src={getGalleryImage(0)}
                alt={galleryImages[0]?.caption || resort.name}
                onError={handleImageError}
              />

              <span className="resort-gallery-caption">
                {galleryImages[0]?.caption || "Discover your perfect escape"}
              </span>
            </div>

            <div className="resort-gallery-side">
              <img
                src={getGalleryImage(1)}
                alt={galleryImages[1]?.caption || "Resort experience"}
                onError={handleImageError}
              />

              <img
                src={getGalleryImage(2)}
                alt={galleryImages[2]?.caption || "Luxury resort stay"}
                onError={handleImageError}
              />
            </div>
          </>
        )}
      </section>

      {/* RESORT OVERVIEW AND PRICE */}

      <section className="resort-overview">

        <div className="resort-overview-content">
          <span className="resort-details-eyebrow">
            YOUR DESTINATION
          </span>

          <h2>A Stay to Remember</h2>

          <p>
            {resort.description ||
              "Experience an unforgettable getaway with beautiful surroundings, relaxing comfort, and exceptional resort hospitality."}
          </p>

          <div className="resort-overview-features">
            <div>
              <span>✦</span>
              <strong>Exceptional Comfort</strong>
            </div>

            <div>
              <span>✦</span>
              <strong>Beautiful Surroundings</strong>
            </div>

            <div>
              <span>✦</span>
              <strong>Memorable Experiences</strong>
            </div>
          </div>
        </div>

        <div className="resort-overview-price">
          <span>STARTING FROM</span>

          <h3>
            ₹{Number(resort.price_per_night).toLocaleString("en-IN")}
          </h3>

          <p>per night</p>

          <button
            className="resort-wishlist-btn"
            onClick={handleAddFavorite}
          >
            ♡ Add to Wishlist
          </button>

          {favoriteMessage && (
            <p className="resort-favorite-message">
              {favoriteMessage}
            </p>
          )}
        </div>

      </section>

      {/* RESORT AMENITIES — FULL WIDTH */}

      <section className="resort-experience-highlights">

        <div className="amenities-heading">
          <span className="resort-details-eyebrow">
            COMFORT & EXPERIENCE
          </span>

          <h3>Resort Amenities</h3>

          <p>
            Everything you need for a relaxing and memorable stay.
          </p>
        </div>

        {loadingAmenities ? (
          <p className="amenities-loading">
            Discovering resort facilities...
          </p>
        ) : amenities.length > 0 ? (
          <div className="resort-amenities-grid">
            {amenities.map((amenity) => {
              const name = amenity.name.toLowerCase();

              let icon = "✦";

              if (name.includes("pool") || name.includes("swim")) {
                icon = "🏊";
              } else if (name.includes("wifi") || name.includes("wi-fi")) {
                icon = "📶";
              } else if (name.includes("spa") || name.includes("wellness")) {
                icon = "🧖";
              } else if (
                name.includes("restaurant") ||
                name.includes("food")
              ) {
                icon = "🍽️";
              } else if (name.includes("parking")) {
                icon = "🚗";
              } else if (
                name.includes("gym") ||
                name.includes("fitness")
              ) {
                icon = "💪";
              } else if (name.includes("garden")) {
                icon = "🌿";
              } else if (name.includes("beach")) {
                icon = "🏖️";
              }

              return (
                <div className="resort-amenity-item" key={amenity.id}>
                  <div className="amenity-icon">{icon}</div>

                  <div className="amenity-content">
                    <strong>{amenity.name}</strong>

                    {amenity.description && (
                      <small>{amenity.description}</small>
                    )}
                  </div>

                  <span className="amenity-check">✓</span>
                </div>
              );
            })}
          </div>
        ) : (
          <p className="amenities-loading">
            Resort amenities will be announced soon.
          </p>
        )}

      </section>

      {/* AVAILABLE ROOMS */}

      <section className="luxury-rooms-section" id="available-rooms">

        <div className="luxury-section-heading">
          <span className="resort-details-eyebrow">
            FIND YOUR PERFECT STAY
          </span>

          <h2>Rooms & Accommodations</h2>

          <p>
            Choose a comfortable stay designed around your travel experience.
          </p>
        </div>

        {loadingRooms && (
          <div className="resorts-message">
            <div className="loading-spinner"></div>
            <p>Finding available rooms...</p>
          </div>
        )}

        {!loadingRooms && rooms.length === 0 && (
          <div className="resorts-message">
            <h3>No rooms listed yet</h3>
            <p>Please check back later for available accommodations.</p>
          </div>
        )}

        {!loadingRooms && rooms.length > 0 && availableRooms.length === 0 && (
          <div className="resorts-message">
            <h3>No rooms currently available</h3>
            <p>All listed rooms are currently unavailable.</p>
          </div>
        )}

        <div className="luxury-rooms-grid">
          {availableRooms.map((room, index) => (
            <article className="premium-room-card" key={room.id}>

              <div className="premium-room-image">
                <img
                  src={getGalleryImage(index + 1)}
                  alt={room.room_type}
                  loading="lazy"
                  onError={handleImageError}
                />

                <div className="premium-room-image-overlay"></div>

                <span className="premium-room-availability">
                  <span className="availability-dot"></span>
                  Available
                </span>

                <div className="premium-room-image-caption">
                  <span>STAYSCAPE EXCLUSIVE</span>
                  <h3>{room.room_type} Room</h3>
                </div>
              </div>

              <div className="premium-room-content">

                <div className="premium-room-description">
                  <p>
                    {room.description ||
                      "Relax in elegant surroundings with exceptional comfort and a memorable resort experience."}
                  </p>
                </div>

                <div className="premium-room-features">

                  <div className="premium-room-feature">
                    <span className="room-feature-icon">♙</span>
                    <div>
                      <strong>{room.capacity} Guests</strong>
                      <small>Room Capacity</small>
                    </div>
                  </div>

                  <div className="premium-room-feature">
                    <span className="room-feature-icon">⌂</span>
                    <div>
                      <strong>Room {room.room_number}</strong>
                      <small>Room Number</small>
                    </div>
                  </div>

                </div>

                <div className="premium-room-divider"></div>

                <div className="premium-room-footer">

                  <div className="premium-room-price">
                    <small>Starting from</small>

                    <div>
                      <strong>
                        ₹{Number(room.price_per_night).toLocaleString("en-IN")}
                      </strong>

                      <span>/ night</span>
                    </div>
                  </div>

                  <Link
                    to={`/book/${room.id}`}
                    className="premium-room-book-btn"
                  >
                    Reserve Room <span>→</span>
                  </Link>

                </div>

              </div>
            </article>
          ))}
        </div>

      </section>

      {/* GUEST REVIEWS */}

      <section className="luxury-rooms-section">

        <div className="luxury-section-heading">
          <span className="resort-details-eyebrow">
            GUEST EXPERIENCES
          </span>

          <h2>Guest Reviews</h2>

          <p>
            Share your experience and discover what guests think.
          </p>
        </div>

        <div className="luxury-reviews-container">
          <ResortReviews />
        </div>

      </section>

      {/* BOOKING CTA */}

      <section className="resort-booking-cta">

        <div>
          <span>YOUR NEXT ESCAPE AWAITS</span>

          <h2>Make Memories at {resort.name}</h2>

          <p>
            Find your perfect room and start planning your getaway.
          </p>
        </div>

        <a href="#available-rooms" className="resort-cta-button">
          Explore Rooms →
        </a>

      </section>

    </div>
  );
}

export default ResortDetails;