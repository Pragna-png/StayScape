import { useEffect, useState } from "react";
import {
  getFavorites,
  getResorts,
  removeFavorite,
} from "../services/api";
import { Link } from "react-router-dom";

function MyWishlist() {
  const [favorites, setFavorites] = useState([]);
  const [resorts, setResorts] = useState([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function fetchWishlist() {
    try {
      const favoriteData = await getFavorites();
      const resortData = await getResorts();

      setFavorites(favoriteData);
      setResorts(resortData);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    fetchWishlist();
  }, []);

  async function handleRemoveFavorite(favoriteId) {
    const confirmRemove = window.confirm(
      "Are you sure you want to remove this resort from your wishlist?"
    );

    if (!confirmRemove) return;

    try {
      setError("");
      setMessage("");

      await removeFavorite(favoriteId);

      setMessage("Resort removed from your wishlist successfully!");

      await fetchWishlist();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="wishlist-page">
      <div className="wishlist-overlay">
        <div className="wishlist-container">

          <div className="wishlist-header">
            <span className="wishlist-eyebrow">
              YOUR DREAM DESTINATIONS
            </span>

            <h1>My Resort Wishlist ❤️</h1>

            <p>
              Your favorite escapes, all in one beautiful place.
            </p>
          </div>

          {message && (
            <div className="wishlist-message wishlist-success">
              {message}
            </div>
          )}

          {error && (
            <div className="wishlist-message wishlist-error">
              {error}
            </div>
          )}

          {favorites.length === 0 ? (
            <div className="wishlist-empty">
              <h2>Your Wishlist Is Waiting ✨</h2>

              <p>
                You haven't saved any favorite resorts yet.
                Discover your next peaceful getaway.
              </p>

              <Link
                to="/resorts"
                className="wishlist-explore-btn"
              >
                Explore Resorts
              </Link>
            </div>
          ) : (
            <div className="wishlist-grid">
              {favorites.map((favorite) => {
                const resort = resorts.find(
                  (item) => item.id === favorite.resort_id
                );

                return (
                  <div
                    className="wishlist-card"
                    key={favorite.id}
                  >
                    <div className="wishlist-card-top">
                      <span className="wishlist-heart">
                        ❤️ SAVED RESORT
                      </span>

                      <h2>
                        {resort
                          ? resort.name
                          : `Resort ID: ${favorite.resort_id}`}
                      </h2>
                    </div>

                    {resort && (
                      <div className="wishlist-details">
                        <p>
                          <span>📍 Location</span>
                          <strong>{resort.location}</strong>
                        </p>

                        <p>
                          <span>💰 Price per Night</span>
                          <strong>
                            ₹{Number(resort.price_per_night).toLocaleString("en-IN")}
                          </strong>
                        </p>

                        <p>
                          <span>⭐ Guest Rating</span>
                          <strong>{resort.rating} / 5</strong>
                        </p>
                      </div>
                    )}

                    <div className="wishlist-actions">
                      <Link
                        to={`/resorts/${favorite.resort_id}`}
                        className="wishlist-view-btn"
                      >
                        View Resort
                      </Link>

                      <Link
                        to={`/resorts/${favorite.resort_id}`}
                        className="wishlist-book-btn"
                      >
                        Book This Resort
                      </Link>

                      <button
                        className="wishlist-remove-btn"
                        onClick={() =>
                          handleRemoveFavorite(favorite.id)
                        }
                      >
                        Remove ❤️
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

        </div>
      </div>
    </div>
  );
}

export default MyWishlist;