import React from "react";
import { useNavigate } from "react-router-dom";

function Home() {
  const navigate = useNavigate();

  return (
    <div className="home">
      <h1 className="title">AquaSense</h1>
      <p className="subtitle">Live Water Quality Monitoring System</p>

      <div className="icon-container">
        <div className="icon-card" onClick={() => navigate("/about")}>
          <span>ℹ️</span>
          <p>About Us</p>
        </div>

        <div className="icon-card" onClick={() => navigate("/history")}>
          <span>📜</span>
          <p>History</p>
        </div>

        <div className="icon-card" onClick={() => navigate("/live")}>
          <span>📊</span>
          <p>Live Data</p>
        </div>
      </div>
    </div>
  );
}

export default Home;
