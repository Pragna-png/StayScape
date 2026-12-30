import { Link, useNavigate } from "react-router-dom";
import { useState, useEffect } from "react";
import { getUnreadNotificationCount } from "../services/api";

function Navbar() {
  const navigate = useNavigate();

  const [unreadCount, setUnreadCount] = useState(0);
  const [isLoggedIn, setIsLoggedIn] = useState(
    !!localStorage.getItem("access_token")
  );

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    setIsLoggedIn(false);
    setUnreadCount(0);
    alert("Logged out successfully!");
    navigate("/login");
  };

  useEffect(() => {
    const checkLogin = () => {
      setIsLoggedIn(!!localStorage.getItem("access_token"));
    };

    checkLogin();

    const loadUnreadCount = async () => {
      if (!localStorage.getItem("access_token")) {
        setUnreadCount(0);
        return;
      }

      try {
        const data = await getUnreadNotificationCount();
        setUnreadCount(data.unread_count ?? data.count ?? 0);
      } catch (error) {
        console.error("Failed to load unread notifications:", error);
      }
    };

    loadUnreadCount();

    const interval = setInterval(() => {
      checkLogin();
      loadUnreadCount();
    }, 15000);

    return () => clearInterval(interval);
  }, []);

  return (
    <nav className="navbar">
      <h2 className="logo">🌿 StayScape</h2>

      <div className="nav-links">
        <Link to="/">🏠 Home</Link>

        <Link to="/resorts">🏝️ Resorts</Link>

        {isLoggedIn ? (
          <>
            <Link to="/profile">👤 Profile</Link>

            <Link to="/my-bookings">📅 My Bookings</Link>

            <Link to="/booking-dashboard">📊 Booking Dashboard</Link>

            <Link to="/my-wishlist">❤️ My Wishlist</Link>

            <Link to="/notifications" className="navbar-notification-link">
              🔔 Notifications
              {unreadCount > 0 && (
                <span className="notification-badge">
                  {unreadCount > 99 ? "99+" : unreadCount}
                </span>
              )}
            </Link>

            <button onClick={handleLogout}>🚪 Logout</button>
          </>
        ) : (
          <>
            <Link to="/login">🔑 Login</Link>

            <Link to="/register">📝 Register</Link>
          </>
        )}
      </div>
    </nav>
  );
}

export default Navbar;
