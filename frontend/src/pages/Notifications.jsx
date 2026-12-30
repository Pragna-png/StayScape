import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import {
  getNotifications,
  markNotificationAsRead,
} from "../services/api";

function Notifications() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("all");

  const loadNotifications = async () => {
    try {
      setLoading(true);
      const data = await getNotifications();
      setNotifications(data);
      setError("");
    } catch (err) {
      setError(err.message || "Failed to load notifications");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadNotifications();
  }, []);

  const handleMarkAsRead = async (notificationId) => {
    try {
      await markNotificationAsRead(notificationId);

      setNotifications((previous) =>
        previous.map((notification) =>
          notification.id === notificationId
            ? { ...notification, is_read: true }
            : notification
        )
      );
    } catch (err) {
      alert(err.message || "Unable to mark notification as read");
    }
  };

  const unreadCount = notifications.filter(
    (notification) => !notification.is_read
  ).length;

  const filteredNotifications = notifications.filter((notification) => {
    if (filter === "unread") return !notification.is_read;
    if (filter === "read") return notification.is_read;
    return true;
  });

  const formatDate = (date) => {
    return new Date(date).toLocaleString("en-IN", {
      day: "numeric",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const getNotificationIcon = (title) => {
    if (title.includes("Confirmed")) return "✅";
    if (title.includes("Rejected")) return "❌";
    if (title.includes("Cancelled")) return "⚠️";
    if (title.includes("Created")) return "🎉";
    if (title.includes("Updated")) return "📝";
    if (title.includes("Welcome")) return "🌴";
    return "🔔";
  };

  if (loading) {
    return (
      <div className="notification-page">
        <div className="notification-loading">
          <h2>Loading Notifications...</h2>
          <p>Please wait while we fetch your updates.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="notification-page">
      <div className="notification-hero">
        <span className="notification-eyebrow">
          STAYSCAPE UPDATES
        </span>

        <h1>Your Notification Center 🔔</h1>

        <p>
          Stay informed about your bookings, reservations,
          and resort experiences.
        </p>

        {/* SUMMARY CARDS WRAPPER - FIXED */}
        <div className="notification-summary">

          <div className="notification-summary-card">
            <div className="notification-stat-icon total-icon">
              <span>🔔</span>
            </div>

            <span>Total Notifications</span>

            <strong>{notifications.length}</strong>
          </div>

          <div className="notification-summary-card">
            <div className="notification-stat-icon unread-icon">
              <span>✉️</span>
            </div>

            <span>Unread Notifications</span>

            <strong>{unreadCount}</strong>
          </div>

        </div>
      </div>

      <div className="notification-container">
        <div className="notification-toolbar">
          <div className="notification-filters">
            <button
              className={filter === "all" ? "active" : ""}
              onClick={() => setFilter("all")}
            >
              All
            </button>

            <button
              className={filter === "unread" ? "active" : ""}
              onClick={() => setFilter("unread")}
            >
              Unread
            </button>

            <button
              className={filter === "read" ? "active" : ""}
              onClick={() => setFilter("read")}
            >
              Read
            </button>
          </div>

          <button
            className="notification-refresh-btn"
            onClick={loadNotifications}
          >
            ↻ Refresh
          </button>
        </div>

        {error && (
          <div className="notification-error">
            {error}
          </div>
        )}

        {filteredNotifications.length === 0 ? (
          <div className="notification-empty">
            <div className="notification-empty-icon">
              🔔
            </div>

            <h2>No Notifications Found</h2>

            <p>
              You're all caught up! New updates will appear here.
            </p>

            <Link to="/my-bookings">
              View My Bookings →
            </Link>
          </div>
        ) : (
          <div className="notification-list">
            {filteredNotifications.map((notification) => (
              <div
                className={`notification-card ${
                  notification.is_read ? "read" : "unread"
                }`}
                key={notification.id}
              >
                <div className="notification-icon">
                  {getNotificationIcon(notification.title)}
                </div>

                <div className="notification-content">
                  <div className="notification-card-header">
                    <h3>{notification.title}</h3>

                    {!notification.is_read && (
                      <span className="notification-new-badge">
                        NEW
                      </span>
                    )}
                  </div>

                  <p>{notification.message}</p>

                  <div className="notification-meta">
                    <span>
                      📅 {formatDate(notification.created_at)}
                    </span>

                    {notification.booking_id && (
                      <span>
                        Booking #{notification.booking_id}
                      </span>
                    )}
                  </div>

                  {!notification.is_read && (
                    <button
                      className="notification-mark-read"
                      onClick={() =>
                        handleMarkAsRead(notification.id)
                      }
                    >
                      ✓ Mark as Read
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default Notifications;