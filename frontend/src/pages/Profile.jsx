import { useState, useEffect } from "react";
import { getCurrentUser } from "../services/api";

function Profile() {
  const [user, setUser] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getCurrentUser()
      .then((data) => setUser(data))
      .catch((err) => setError(err.message));
  }, []);

  if (error) {
    return (
      <div className="premium-profile-page">
        <div className="profile-error-card">
          <span>⚠️</span>
          <h2>Unable to Load Profile</h2>
          <p>{error}</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="premium-profile-page">
        <div className="profile-loading-card">
          <span>🌿</span>
          <h2>Preparing Your StayScape Experience</h2>
          <p>Loading your profile...</p>
        </div>
      </div>
    );
  }

  const initials = user.full_name
    ? user.full_name
        .split(" ")
        .map((name) => name[0])
        .join("")
        .slice(0, 2)
        .toUpperCase()
    : "SS";

  return (
    <div className="premium-profile-page">
      <section className="profile-hero">
        <div className="profile-hero-overlay"></div>

        <div className="profile-hero-content">
          <span className="profile-hero-tag">
            YOUR PERSONAL STAYSCAPE SPACE
          </span>

          <h1>
            Welcome Back,
            <br />
            <span>{user.full_name}</span>
          </h1>

          <p>
            Your journey to unforgettable resort experiences
            starts right here.
          </p>
        </div>

        <div className="profile-hero-decoration">🌴</div>
      </section>

      <section className="profile-main-container">
        <div className="profile-overview-card">
          <div className="profile-avatar">
            {initials}
          </div>

          <div className="profile-overview-info">
            <span className="profile-member-label">
              STAYSCAPE MEMBER
            </span>

            <h2>{user.full_name}</h2>

            <p>{user.email}</p>

            <div className="profile-role-badge">
              ✨ {user.role || "Customer"}
            </div>
          </div>

          <div className="profile-overview-decoration">
            <span>🌿</span>
            <p>Your next escape awaits</p>
          </div>
        </div>

        <div className="profile-section-heading">
          <span>YOUR ACCOUNT</span>
          <h2>Personal Information</h2>
          <p>Your details for a seamless StayScape experience.</p>
        </div>

        <div className="profile-details-grid">
          <div className="profile-detail-card">
            <div className="profile-detail-icon">👤</div>

            <div>
              <span>FULL NAME</span>
              <h3>{user.full_name}</h3>
            </div>
          </div>

          <div className="profile-detail-card">
            <div className="profile-detail-icon">✉️</div>

            <div>
              <span>EMAIL ADDRESS</span>
              <h3>{user.email}</h3>
            </div>
          </div>

          <div className="profile-detail-card">
            <div className="profile-detail-icon">📱</div>

            <div>
              <span>PHONE NUMBER</span>
              <h3>{user.phone_number || "Not provided"}</h3>
            </div>
          </div>

          <div className="profile-detail-card">
            <div className="profile-detail-icon">💎</div>

            <div>
              <span>MEMBERSHIP ROLE</span>
              <h3>{user.role || "Customer"}</h3>
            </div>
          </div>
        </div>

        <div className="profile-bottom-banner">
          <div>
            <span>YOUR NEXT JOURNEY</span>
            <h2>Discover. Relax. Experience.</h2>
            <p>
              Find your perfect destination and create
              memories that last forever.
            </p>
          </div>

          <a href="/resorts" className="profile-explore-btn">
            Explore Resorts →
          </a>
        </div>
      </section>
    </div>
  );
}

export default Profile;