import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";

function AIChatbot() {
  const [isOpen, setIsOpen] = useState(false);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();

  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Welcome to StayScape AI 🌿\n\nI'm your personal resort and travel assistant. I can help you discover resorts, compare prices, find available rooms, and plan memorable vacations.\n\nWhere would you love to go next?",
      resorts: [],
      rooms: [],
    },
  ]);

  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  // SEND MESSAGE TO AI
  const sendMessage = async () => {
    if (!message.trim() || loading) return;

    const userMessage = message.trim();

    setMessages((prev) => [
      ...prev,
      {
        role: "user",
        content: userMessage,
        resorts: [],
        rooms: [],
      },
    ]);

    setMessage("");
    setLoading(true);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/ai/chat",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
        body: JSON.stringify({
    message: userMessage,

    conversation_history: [
        ...messages
            .filter((msg) =>
                msg.role === "user" || msg.role === "assistant"
            )
            .slice(-10)
            .map((msg) => ({
                role: msg.role,
                content: msg.content,
                rooms: msg.rooms || [],
                resorts: msg.resorts || [],
            })),

        {
            role: "user",
            content: userMessage,
            rooms: [],
            resorts: [],
        },
    ],
}), 
        }
      );

      if (!response.ok) {
        throw new Error("AI request failed");
      }

      const data = await response.json();

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.reply,
          resorts: data.resorts || [],
          rooms: data.rooms || [],
        },
      ]);
    } catch (error) {
      console.error("StayScape AI Error:", error);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            "I'm having trouble connecting right now. Please check whether StayScape's backend is running and try again.",
          resorts: [],
          rooms: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  // ENTER KEY SUPPORT
  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  };

  // VIEW RESORT
  const viewResort = (resortId) => {
    navigate(`/resorts/${resortId}`);
    setIsOpen(false);
  };

  // BOOK ROOM
  const bookRoom = (roomId) => {
    navigate(`/book/${roomId}`);
    setIsOpen(false);
  };

  return (
    <>
      {/* FLOATING AI BUTTON */}

      <button
        className="stayscape-ai-toggle"
        onClick={() => setIsOpen(!isOpen)}
        aria-label="Open StayScape AI"
      >
        {isOpen ? "✕" : "✦"}
      </button>

      {/* CHAT WINDOW */}

      {isOpen && (
        <div className="stayscape-ai-window">

          {/* HEADER */}

          <div className="stayscape-ai-header">

            <div className="stayscape-ai-avatar">
              ✦
            </div>

            <div className="stayscape-ai-header-text">
              <h3>StayScape AI</h3>

              <span>
                <span className="stayscape-ai-online-dot"></span>
                Your personal travel assistant
              </span>
            </div>

            <button
              className="stayscape-ai-close"
              onClick={() => setIsOpen(false)}
            >
              ✕
            </button>

          </div>

          {/* CHAT MESSAGES */}

          <div className="stayscape-ai-messages">

            <div className="stayscape-ai-welcome">
              ✨ Plan your next extraordinary escape
            </div>

            {messages.map((msg, index) => (

              <div key={index}>

                {/* MESSAGE BUBBLE */}

                <div
                  className={`stayscape-ai-message ${
                    msg.role === "user"
                      ? "stayscape-ai-user"
                      : "stayscape-ai-bot"
                  }`}
                >
                  {msg.content}
                </div>

                {/* RESORT CARDS */}

                {msg.role === "assistant" &&
                  msg.resorts &&
                  msg.resorts.length > 0 && (

                    <div className="stayscape-ai-resort-list">

                      {msg.resorts.map((resort) => (

                        <div
                          className="stayscape-ai-resort-card"
                          key={resort.id}
                        >

                          <div className="stayscape-ai-resort-icon">
                            🏨
                          </div>

                          <div className="stayscape-ai-resort-info">

                            <h4>{resort.name}</h4>

                            <p className="stayscape-ai-resort-location">
                              📍 {resort.location}
                            </p>

                            <p className="stayscape-ai-resort-description">
                              {resort.description}
                            </p>

                            <div className="stayscape-ai-resort-details">

                              <span>
                                ⭐ {resort.rating}/5
                              </span>

                              <span>
                                ₹{resort.price_per_night}
                                <small> / night</small>
                              </span>

                            </div>

                            <button
                              className="stayscape-ai-view-resort"
                              onClick={() => viewResort(resort.id)}
                            >
                              View Resort →
                            </button>

                          </div>

                        </div>

                      ))}

                    </div>

                  )}

                {/* ROOM CARDS */}

                {msg.role === "assistant" &&
                  msg.rooms &&
                  msg.rooms.length > 0 && (

                    <div className="stayscape-ai-room-list">

                      {msg.rooms.map((room) => (

                        <div
                          className="stayscape-ai-room-card"
                          key={room.room_id}
                        >

                          {/* ROOM IMAGE / ICON */}

                          <div className="stayscape-ai-room-icon">
                            🛏️
                          </div>

                          {/* ROOM DETAILS */}

                          <div className="stayscape-ai-room-info">

                            <h4>
                              {room.room_type} Room
                            </h4>

                            <p className="stayscape-ai-room-resort">
                              🏨 {room.resort_name}
                            </p>

                            <p className="stayscape-ai-room-location">
                              📍 {room.location}
                            </p>

                            <p className="stayscape-ai-room-description">
                              {room.description}
                            </p>

                            <div className="stayscape-ai-room-details">

                              <span>
                                👥 {room.capacity} Guests
                              </span>

                              <span>
                                ⭐ {room.rating}/5
                              </span>

                            </div>

                            <div className="stayscape-ai-room-price">

                              <strong>
                                ₹{room.price_per_night}
                              </strong>

                              <small>
                                / night
                              </small>

                            </div>

                            <div className="stayscape-ai-room-availability">

                              {room.available ? (
                                <span className="stayscape-ai-room-available">
                                  ● Available
                                </span>
                              ) : (
                                <span className="stayscape-ai-room-unavailable">
                                  ● Unavailable
                                </span>
                              )}

                            </div>

                            <button
                              className="stayscape-ai-book-room"
                              onClick={() => bookRoom(room.room_id)}
                              disabled={!room.available}
                            >
                              Book Now →
                            </button>

                          </div>

                        </div>

                      ))}

                    </div>

                  )}

              </div>

            ))}

            {/* AI LOADING */}

            {loading && (

              <div className="stayscape-ai-message stayscape-ai-bot">

                <div className="stayscape-ai-typing">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>

                Finding the perfect stay for you...

              </div>

            )}

            <div ref={messagesEndRef} />

          </div>

          {/* INPUT AREA */}

          <div className="stayscape-ai-input-area">

            <textarea
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Find resorts or available rooms..."
              rows={1}
              disabled={loading}
            />

            <button
              onClick={sendMessage}
              disabled={!message.trim() || loading}
              className="stayscape-ai-send"
            >
              ➤
            </button>

          </div>

          {/* FOOTER */}

          <div className="stayscape-ai-footer">
            Powered by StayScape Intelligence ✨
          </div>

        </div>
      )}
    </>
  );
}

export default AIChatbot;