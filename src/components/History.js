import React from "react";

function History() {
  return (
    <div className="page">
      <h2>Water Quality History</h2>
      <table>
        <thead>
          <tr>
            <th>Time</th>
            <th>pH</th>
            <th>Temperature (°C)</th>
            <th>Turbidity</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>10:00 AM</td>
            <td>7.1</td>
            <td>28</td>
            <td>3.2</td>
          </tr>
        </tbody>
      </table>
    </div>
  );
}

export default History;
