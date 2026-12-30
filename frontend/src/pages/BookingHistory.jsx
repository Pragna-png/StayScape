import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getBookingActivity } from "../services/api";

function BookingHistory() {
  const { bookingId } = useParams();

  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchActivity() {
      try {
        const data = await getBookingActivity(bookingId);
        console.log("Booking Activity Details:", data);
        setActivities(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    fetchActivity();
  }, [bookingId]);

  if (loading) return <p>Loading booking history...</p>;

  if (error) return <p>{error}</p>;

  return (
  <div className="history-container">
    <h2>Booking Activity History</h2>

    {activities.length === 0 ? (
      <p>No activity history available.</p>
    ) : (
      <div className="timeline">
        {activities.map((activity) => (
          <div
  className={`timeline-item timeline-${activity.action}`}
  key={activity.id}
>
  <h3>
    {activity.action === "created"
      ? "Booking Created"
      : activity.action === "cancelled"
      ? "Booking Cancelled"
      : activity.action}
  </h3>

  <p>
    <strong>Booking ID:</strong> {activity.booking_id}
  </p>

  <p>
    <strong>Details:</strong> {activity.details}
  </p>

  <p>
    <strong>Activity Time:</strong>{" "}
    {new Date(activity.created_at).toLocaleString()}
  </p>
</div>
 
        ))}
      </div>
    )}
  </div>
);

}
export default BookingHistory;