import React from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip } from "recharts";

const data = [
  { name: "10:00", pH: 7.1, temp: 28, turbidity: 3 },
  { name: "10:05", pH: 7.2, temp: 29, turbidity: 3.4 },
  { name: "10:10", pH: 7.0, temp: 30, turbidity: 3.1 }
];

function LiveData() {
  return (
    <div className="page">
      <h2>Live Water Quality Data</h2>

      <LineChart width={600} height={300} data={data}>
        <XAxis dataKey="name" />
        <YAxis />
        <Tooltip />
        <Line type="monotone" dataKey="pH" stroke="#00b4d8" />
        <Line type="monotone" dataKey="temp" stroke="#ff6b6b" />
        <Line type="monotone" dataKey="turbidity" stroke="#6c757d" />
      </LineChart>

      <table>
        <thead>
          <tr>
            <th>Time</th>
            <th>pH</th>
            <th>Temperature</th>
            <th>Turbidity</th>
          </tr>
        </thead>
        <tbody>
          {data.map((d, i) => (
            <tr key={i}>
              <td>{d.name}</td>
              <td>{d.pH}</td>
              <td>{d.temp}</td>
              <td>{d.turbidity}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default LiveData;
