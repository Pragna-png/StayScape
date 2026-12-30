import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { getResorts } from "../services/api";

function Resorts() {
  const [resorts, setResorts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [searchLocation, setSearchLocation] = useState("");

  useEffect(() => {
    getResorts()
      .then((data) => {
        setResorts(data);
      })
      .catch((err) => {
        setError(err.message);
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const filteredResorts = resorts.filter((resort) =>
    `${resort.name} ${resort.location}`
      .toLowerCase()
      .includes(searchLocation.toLowerCase())
  );

  const resortImages = [
    "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=1200&q=85",
    "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1200&q=85",
    "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=1200&q=85",
    "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1200&q=85",
  ];

  return (
    <div className="resorts-page">

      {/* Luxury Hero */}
      <section className="luxury-resort-hero">
        <div className="luxury-hero-overlay"></div>

        <div className="luxury-hero-content">
          <span className="luxury-hero-tag">
            STAYSCAPE PRIVATE COLLECTION
          </span>

          <h1>
            Discover Your
            <br />
            <span>Own Paradise.</span>
          </h1>

          <p>
            From peaceful forest retreats to breathtaking luxury escapes,
            discover destinations where extraordinary memories begin.
          </p>

          <div className="luxury-hero-buttons">
            <a
              href="#resort-collection"
              className="luxury-primary-btn"
            >
              Discover Resorts <span>→</span>
            </a>

            <span className="luxury-hero-note">
              Extraordinary stays. Unforgettable moments.
            </span>
          </div>
        </div>

        <div className="luxury-hero-bottom">
          <span>ESCAPE · EXPLORE · EXPERIENCE</span>
          <span>Scroll to discover ↓</span>
        </div>
      </section>

      {/* Search Section */}
      <section className="luxury-search-section">
        <div className="luxury-search-panel">

          <div className="luxury-search-heading">
            <span>FIND YOUR SANCTUARY</span>
            <h2>Your next escape awaits.</h2>
          </div>

          <div className="luxury-search-input-wrapper">
            <span className="luxury-search-icon">⌕</span>

            <div className="luxury-search-input">
              <label>DESTINATION</label>

              <input
                type="text"
                placeholder="Where would you love to stay?"
                value={searchLocation}
                onChange={(e) => setSearchLocation(e.target.value)}
              />
            </div>
          </div>

          <button
            className="luxury-search-button"
            onClick={() =>
              document
                .getElementById("resort-collection")
                ?.scrollIntoView({ behavior: "smooth" })
            }
          >
            Find My Escape <span>→</span>
          </button>

        </div>
      </section>

      {/* Resort Collection */}
      <section
        className="resorts-list-section"
        id="resort-collection"
      >
        <div className="resorts-section-heading">
          <div>
            <span className="section-eyebrow">
              CURATED DESTINATIONS
            </span>

            <h2>Exceptional Places. Beautiful Experiences.</h2>

            <p>
              Explore remarkable destinations designed for relaxation,
              adventure, and unforgettable memories.
            </p>
          </div>

          <span className="resort-count">
            {filteredResorts.length.toString().padStart(2, "0")}{" "}
            DESTINATIONS
          </span>
        </div>

        {loading && (
          <div className="resorts-message">
            <div className="loading-spinner"></div>
            <p>Discovering your perfect escape...</p>
          </div>
        )}

        {error && (
          <div className="resorts-error">
            Unable to load resorts: {error}
          </div>
        )}

        {!loading && !error && filteredResorts.length === 0 && (
          <div className="resorts-message">
            <h3>No destinations found</h3>
            <p>Try another resort name or location.</p>

            <button
              className="luxury-search-button"
              onClick={() => setSearchLocation("")}
            >
              Clear Search
            </button>
          </div>
        )}

        <div className="resorts-grid">
          {filteredResorts.map((resort) => {
            const originalIndex = resorts.findIndex(
              (item) => item.id === resort.id
            );

            return (
              <article className="resort-card" key={resort.id}>
                <div className="resort-image-wrapper">

                  <img
                    className="resort-image"
                    src={
                      resortImages[
                        originalIndex % resortImages.length
                      ]
                    }
                    alt={resort.name}
                    loading="lazy"
                  />

                  <span className="resort-image-badge">
                    STAYSCAPE SIGNATURE
                  </span>

                  <div className="resort-rating">
                    ★ {resort.rating ?? "New"}
                  </div>
                </div>

                <div className="resort-card-content">

                  <div className="resort-location">
                    <span>⌖</span> {resort.location}
                  </div>

                  <h3>{resort.name}</h3>

                  <p className="resort-description">
                    {resort.description ||
                      "Discover a peaceful retreat surrounded by comfort, nature, and unforgettable experiences."}
                  </p>

                  <div className="resort-card-footer">

                    <div className="resort-price">
                      <strong>
                        ₹
                        {Number(
                          resort.price_per_night
                        ).toLocaleString("en-IN")}
                      </strong>

                      <span>per night</span>
                    </div>

                    <Link
                      to={`/resorts/${resort.id}`}
                      className="resort-details-btn"
                    >
                      Explore Stay <span>↗</span>
                    </Link>

                  </div>
                </div>
              </article>
            );
          })}
        </div>

      </section>

    </div>
  );
}

export default Resorts;
