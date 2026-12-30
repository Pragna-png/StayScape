import { useEffect, useState } from "react";
import { getMyBookings } from "../services/api";
import { Link } from "react-router-dom";
import { Doughnut } from "react-chartjs-2";
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
} from "chart.js";
import { jsPDF } from "jspdf";

ChartJS.register(ArcElement, Tooltip, Legend);

function BookingDashboard() {
  const [bookings, setBookings] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  // Fetch bookings
  const fetchBookings = async () => {
    try {
      setError("");
      setLoading(true);

      const data = await getMyBookings();
      setBookings(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBookings();
  }, []);

  // Booking Statistics
  const pending = bookings.filter(
    (booking) => booking.status === "pending"
  ).length;

  const confirmed = bookings.filter(
    (booking) => booking.status === "confirmed"
  ).length;

  const cancelled = bookings.filter(
    (booking) => booking.status === "cancelled"
  ).length;

  const rejected = bookings.filter(
    (booking) => booking.status === "rejected"
  ).length;

  // Upcoming confirmed bookings
  const upcoming = bookings.filter(
    (booking) =>
      booking.status === "confirmed" &&
      new Date(booking.check_in) >= new Date()
  );

  // Financial Summary
  const confirmedBookings = bookings.filter(
    (booking) => booking.status === "confirmed"
  );

  const totalConfirmedValue = confirmedBookings.reduce(
    (total, booking) =>
      total + Number(booking.total_price || 0),
    0
  );

  const averageBookingCost =
    bookings.length > 0
      ? bookings.reduce(
          (total, booking) =>
            total + Number(booking.total_price || 0),
          0
        ) / bookings.length
      : 0;

  const upcomingExpenses = upcoming.reduce(
    (total, booking) =>
      total + Number(booking.total_price || 0),
    0
  );

  // Booking Status Chart
  const chartData = {
    labels: ["Pending", "Confirmed", "Cancelled", "Rejected"],
    datasets: [
      {
        data: [pending, confirmed, cancelled, rejected],
        backgroundColor: [
          "#f0ad4e",
          "#28a745",
          "#dc3545",
          "#6c757d",
        ],
        borderWidth: 2,
      },
    ],
  };

  // Export Booking Summary as CSV
  const exportBookingsCSV = () => {
    if (bookings.length === 0) {
      alert("No bookings available to export.");
      return;
    }

    const headers = [
      "Booking ID",
      "Room ID",
      "Check-in",
      "Check-out",
      "Guests",
      "Total Price",
      "Status",
    ];

    const rows = bookings.map((booking) => [
      booking.id,
      booking.room_id,
      booking.check_in,
      booking.check_out,
      booking.guests,
      booking.total_price,
      booking.status,
    ]);

    const csvContent = [
      headers.join(","),
      ...rows.map((row) => row.join(",")),
    ].join("\n");

    const blob = new Blob([csvContent], {
      type: "text/csv;charset=utf-8;",
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "StayScape_Booking_Summary.csv";

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    URL.revokeObjectURL(url);
  };

  // Export Booking Summary as PDF
  const exportBookingsPDF = () => {
    if (bookings.length === 0) {
      alert("No bookings available to export.");
      return;
    }

    const doc = new jsPDF();

    // PDF Heading
    doc.setFontSize(20);
    doc.text("StayScape Booking Summary", 20, 20);

    // Booking Statistics
    doc.setFontSize(12);

    doc.text(`Total Bookings: ${bookings.length}`, 20, 35);
    doc.text(`Pending: ${pending}`, 20, 45);
    doc.text(`Confirmed: ${confirmed}`, 20, 55);
    doc.text(`Cancelled: ${cancelled}`, 20, 65);
    doc.text(`Rejected: ${rejected}`, 20, 75);

    doc.text(
      `Total Confirmed Value: Rs. ${totalConfirmedValue}`,
      20,
      85
    );

    doc.text(
      `Average Booking Cost: Rs. ${Math.round(averageBookingCost)}`,
      20,
      95
    );

    doc.text(
      `Upcoming Trip Expenses: Rs. ${upcomingExpenses}`,
      20,
      105
    );

    doc.setFontSize(16);
    doc.text("Booking Details", 20, 120);

    doc.setFontSize(11);

    let y = 130;

    bookings.forEach((booking, index) => {
      // Add a new page if required
      if (y > 250) {
        doc.addPage();
        y = 20;
      }

      doc.text(`Booking ${index + 1}`, 20, y);

      doc.text(`Booking ID: ${booking.id}`, 25, y + 7);
      doc.text(`Room ID: ${booking.room_id}`, 25, y + 14);
      doc.text(`Check-in: ${booking.check_in}`, 25, y + 21);
      doc.text(`Check-out: ${booking.check_out}`, 25, y + 28);
      doc.text(`Guests: ${booking.guests}`, 25, y + 35);

      doc.text(
        `Total Price: Rs. ${booking.total_price}`,
        25,
        y + 42
      );

      doc.text(`Status: ${booking.status}`, 25, y + 49);

      y += 60;
    });

    // Save PDF
    doc.save("StayScape_Booking_Report.pdf");
  };

  // Loading State
  if (loading) {
    return <p>Loading booking dashboard...</p>;
  }

  // Dashboard UI
  return (
    <div className="dashboard-container">

      {/* Dashboard Header */}
      <div className="dashboard-header">
        <h2>📊 My Booking Dashboard</h2>

        <div>
          <button onClick={fetchBookings} disabled={loading}>
            {loading
              ? "Refreshing..."
              : "🔄 Refresh Dashboard"}
          </button>

          <button onClick={exportBookingsCSV}>
            📥 Download Booking Summary
          </button>

          <button onClick={exportBookingsPDF}>
            📄 Download Booking Report (PDF)
          </button>
        </div>
      </div>

      {error && (
        <p style={{ color: "red" }}>
          {error}
        </p>
      )}

      {/* Financial Summary */}
      <div className="dashboard-grid">

        <div className="dashboard-card dashboard-total">
          <h3>💰 Total Confirmed Value</h3>
          <p>
            ₹{totalConfirmedValue.toLocaleString("en-IN")}
          </p>
        </div>

        <div className="dashboard-card dashboard-pending">
          <h3>🧾 Average Booking Cost</h3>
          <p>
            ₹{Math.round(averageBookingCost).toLocaleString("en-IN")}
          </p>
        </div>

        <div className="dashboard-card dashboard-confirmed">
          <h3>🏖️ Upcoming Trip Expenses</h3>
          <p>
            ₹{upcomingExpenses.toLocaleString("en-IN")}
          </p>
        </div>

      </div>

      {/* Booking Statistics */}
      <div className="dashboard-grid">

        <div className="dashboard-card dashboard-total">
          <h3>Total Bookings</h3>
          <p>{bookings.length}</p>
        </div>

        <div className="dashboard-card dashboard-pending">
          <h3>Pending Bookings</h3>
          <p>{pending}</p>
        </div>

        <div className="dashboard-card dashboard-confirmed">
          <h3>Confirmed Bookings</h3>
          <p>{confirmed}</p>
        </div>

        <div className="dashboard-card dashboard-cancelled">
          <h3>Cancelled Bookings</h3>
          <p>{cancelled}</p>
        </div>

      </div>

      {/* Booking Status Chart */}
      <div className="dashboard-upcoming">
        <h3>📊 Booking Status Overview</h3>

        <div
          style={{
            maxWidth: "400px",
            height: "350px",
            margin: "0 auto",
            position: "relative",
          }}
        >
          <Doughnut
            data={chartData}
            options={{
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                legend: {
                  position: "bottom",
                },
              },
            }}
          />
        </div>
      </div>

      {/* Booking Status Progress */}
      <div className="dashboard-upcoming">
        <h3>📈 Booking Status Progress</h3>

        {bookings.length === 0 ? (
          <p>No booking data available.</p>
        ) : (
          <>
            <div className="status-progress-bar">

              <div
                className="progress-pending"
                style={{
                  width: `${(pending / bookings.length) * 100}%`,
                }}
              ></div>

              <div
                className="progress-confirmed"
                style={{
                  width: `${(confirmed / bookings.length) * 100}%`,
                }}
              ></div>

              <div
                className="progress-cancelled"
                style={{
                  width: `${(cancelled / bookings.length) * 100}%`,
                }}
              ></div>

              <div
                className="progress-rejected"
                style={{
                  width: `${(rejected / bookings.length) * 100}%`,
                }}
              ></div>

            </div>

            <div className="progress-legend">
              <span>🟡 Pending: {pending}</span>
              <span>🟢 Confirmed: {confirmed}</span>
              <span>🔴 Cancelled: {cancelled}</span>
              <span>⚪ Rejected: {rejected}</span>
            </div>
          </>
        )}
      </div>

      {/* Upcoming Stays */}
      <div className="dashboard-upcoming">
        <h3>🏖️ Upcoming Stays</h3>

        {upcoming.length === 0 ? (
          <p>No upcoming confirmed stays.</p>
        ) : (
          upcoming.map((booking) => (
            <div
              className="booking-card"
              key={booking.id}
            >
              <p>Booking ID: {booking.id}</p>
              <p>Check-in: {booking.check_in}</p>
              <p>Check-out: {booking.check_out}</p>
              <p>Guests: {booking.guests}</p>
              <p>Total Price: ₹{booking.total_price}</p>
              <p>Status: {booking.status}</p>

              <Link to="/my-bookings">
                <button>View My Bookings</button>
              </Link>
            </div>
          ))
        )}
      </div>

      {/* Quick Actions */}
      <div className="dashboard-actions">
        <h3>🚀 Quick Actions</h3>

        <Link to="/resorts">
          <button>🏨 Explore Resorts</button>
        </Link>

        <Link to="/my-bookings">
          <button>📅 View My Bookings</button>
        </Link>

        <Link to="/my-wishlist">
          <button>❤️ My Wishlist</button>
        </Link>
      </div>

    </div>
  );
}

export default BookingDashboard;