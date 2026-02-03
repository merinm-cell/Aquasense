import React from "react";

function About() {
  return (
    <div className="page">
      <h2>About AquaSense</h2>
      <p>
        AquaSense is an IoT-based water quality monitoring system that measures
        pH, temperature, and turbidity using sensors connected to an ESP32.
        Sensor data is transmitted via MQTT and displayed on a live web dashboard.
      </p>
    </div>
  );
}

export default About;
