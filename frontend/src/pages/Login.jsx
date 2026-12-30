import { useState } from "react";
import { loginUser } from "../services/api";
import { useNavigate, Link } from "react-router-dom";

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();

  async function handleLogin(event) {
    event.preventDefault();
    setLoading(true);
    setMessage("");

    try {
      const data = await loginUser(email, password);

      localStorage.setItem("access_token", data.access_token);

      setMessage("Login successful!");
      navigate("/");
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-background-overlay"></div>

      <div className="auth-card">
        <Link to="/" className="auth-brand">
          Stay<span>Scape</span>
        </Link>

        <p className="auth-eyebrow">YOUR LUXURY ESCAPE BEGINS HERE</p>

        <h1>Welcome Back</h1>

        <p className="auth-subtitle">
          Sign in to discover extraordinary stays and unforgettable experiences.
        </p>

        <form onSubmit={handleLogin} className="auth-form">
          <div className="auth-input-group">
            <label>Email Address</label>
            <input
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </div>

          <div className="auth-input-group">
            <label>Password</label>
            <input
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
          </div>

          <button type="submit" className="auth-submit-btn" disabled={loading}>
            {loading ? "Signing In..." : "Sign In →"}
          </button>
        </form>

        {message && <p className="auth-message">{message}</p>}

        <p className="auth-switch">
          New to StayScape? <Link to="/register">Create an account</Link>
        </p>

        <p className="auth-footer">A WORLD OF SERENITY AWAITS</p>
      </div>
    </div>
  );
}

export default Login;
