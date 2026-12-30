import "./index.css";
import { Link, Routes, Route } from "react-router-dom";

import Navbar from "./components/Navbar";
import Resorts from "./pages/Resorts";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Profile from "./pages/Profile";
import ProtectedRoute from "./components/ProtectedRoute";
import ResortDetails from "./pages/ResortDetails";
import Booking from "./pages/Booking";
import BookingConfirmation from "./pages/BookingConfirmation";
import MyBookings from "./pages/MyBookings";
import BookingHistory from "./pages/BookingHistory";
import MyWishlist from "./pages/MyWishlist";
import BookingDashboard from "./pages/BookingDashboard";
import Notifications from "./pages/Notifications";
import AIChatbot from "./components/AIChatbot";

function Home() {
  return (
    <div className="forest-luxury-home">

      {/* Hero Section */}
      <section className="forest-hero">

        {/* Background */}
        <div className="forest-background"></div>
        <div className="forest-overlay"></div>

        {/* Hero Content */}
        <div className="forest-hero-content">

          <span className="forest-label">
            STAYSCAPE · LUXURY NATURE RETREATS
          </span>

          <h1>
            Escape Into
            <br />
            <span>Extraordinary</span>
          </h1>

          <p>
            Discover hidden luxury in the heart of nature.
            Experience breathtaking landscapes, peaceful escapes,
            and unforgettable moments.
          </p>

          <div className="forest-hero-buttons">
            <Link to="/resorts" className="forest-primary-btn">
              Explore Resorts <span>↗</span>
            </Link>

            <Link to="/register" className="forest-secondary-btn">
              Begin Your Journey
            </Link>
          </div>

          <div className="forest-hero-footer">
            <span>01 — PRIVATE NATURE ESCAPES</span>
            <span>COORG · INDIA</span>
          </div>

        </div>

        

      </section>

      {/* Intro Section */}
      <section className="forest-intro">
        <div className="forest-intro-label">
          THE ART OF SLOW LIVING
        </div>

        <h2>
          Where luxury meets
          <br />
          <span>the untouched beauty of nature.</span>
        </h2>

        <p>
          StayScape brings you closer to the world's most beautiful
          retreats, where every stay becomes a story worth remembering.
        </p>

        <Link to="/resorts" className="forest-text-link">
          Discover Your Destination ↗
        </Link>
      </section>

    </div>
  );
}

function App() {
  return (
    <div>
      <Navbar />

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/resorts" element={<Resorts />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/resorts/:resortId" element={<ResortDetails />} />
        <Route path="/book/:roomId" element={<Booking />} />
        <Route
  path="/booking-confirmation"
  element={
    <ProtectedRoute>
      <BookingConfirmation />
    </ProtectedRoute>
  }
/>
        <Route
  path="/notifications"
  element={
    <ProtectedRoute>
      <Notifications />
    </ProtectedRoute>
  }
/>
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <Profile />
            </ProtectedRoute>
          }
        />

        <Route
          path="/my-bookings"
          element={
            <ProtectedRoute>
              <MyBookings />
            </ProtectedRoute>
          }
        />

        <Route
          path="/booking-history/:bookingId"
          element={
            <ProtectedRoute>
              <BookingHistory />
            </ProtectedRoute>
          }
        />

        <Route
          path="/my-wishlist"
          element={
            <ProtectedRoute>
              <MyWishlist />
            </ProtectedRoute>
          }
        />

        <Route
          path="/booking-dashboard"
          element={
            <ProtectedRoute>
              <BookingDashboard />
            </ProtectedRoute>
          }
        />

      </Routes>
       <AIChatbot />
    </div>
  );
}

export default App;
