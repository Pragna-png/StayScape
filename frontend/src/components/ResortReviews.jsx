import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import {
  getResortReviews,
  submitReview,
} from "../services/api";

function ResortReviews() {
  const { resortId } = useParams();

  const [reviews, setReviews] = useState([]);
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function fetchReviews() {
    try {
      const data = await getResortReviews(resortId);
      setReviews(data);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    fetchReviews();
  }, [resortId]);

  async function handleSubmit(e) {
    e.preventDefault();

    try {
      await submitReview({
        resort_id: Number(resortId),
        rating: Number(rating),
        comment,
      });

      setMessage("Review submitted successfully!");
      setComment("");
      setRating(5);

      fetchReviews();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="reviews-container">
      <h2>Resort Reviews & Ratings</h2>

      <form onSubmit={handleSubmit}>
        <label>Rating (1–5 Stars)</label>

        <select
          value={rating}
          onChange={(e) => setRating(e.target.value)}
        >
          <option value="5">⭐⭐⭐⭐⭐ Excellent</option>
          <option value="4">⭐⭐⭐⭐ Very Good</option>
          <option value="3">⭐⭐⭐ Good</option>
          <option value="2">⭐⭐ Fair</option>
          <option value="1">⭐ Poor</option>
        </select>

        <label>Your Review</label>

        <textarea
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          placeholder="Share your resort experience..."
          required
        />

        <button type="submit">Submit Review</button>
      </form>

      {message && <p>{message}</p>}
      {error && <p>{error}</p>}
<div className="rating-summary">
  <h3>
    ⭐ Average Rating:{" "}
    {reviews.length > 0
      ? (
          reviews.reduce((sum, review) => sum + review.rating, 0) /
          reviews.length
        ).toFixed(1)
      : "0.0"}{" "}
    / 5
  </h3>

  <p>📝 Total Customer Reviews: {reviews.length}</p>
</div>
      <h3>Customer Reviews</h3>

      {reviews.length === 0 ? (
        <p>No reviews yet. Be the first to review!</p>
      ) : (
        reviews.map((review) => (
  <div className="review-card" key={review.id}>
    <p className="review-stars">
      {"★".repeat(review.rating)}
      {"☆".repeat(5 - review.rating)}
    </p>

    <p>{review.comment}</p>

    <p className="review-date">
      Posted on: {new Date(review.created_at).toLocaleDateString()}
    </p>
  </div>
))
      )}
    </div>
  );
}

export default ResortReviews;