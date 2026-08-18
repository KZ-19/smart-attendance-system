import { useState, useEffect } from 'react';

const AttendanceTable = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/attendance.php')
      .then(res => res.json())
      .then(data => {
        setLogs(data);
        setLoading(false);
      })
      .catch(err => console.error("Failed to fetch attendance logs", err));
  }, []);

  if (loading) return (
    <div className="loading fade-in">
      <div className="spinner"></div> Loading Attendance Logs...
    </div>
  );

  return (
    <div className="fade-in">
      <div className="table-container glass-panel">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Time</th>
              <th>Class Name</th>
              <th>Student ID</th>
              <th>Name</th>
              <th>Major</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log) => (
              <tr key={log.id}>
                <td>{log.scan_date}</td>
                <td>{log.scan_time}</td>
                <td>{log.class_name}</td>
                <td>{log.student_number}</td>
                <td>{log.name}</td>
                <td>{log.major}</td>
                <td>
                  <span className={`status-badge status-${log.status.toLowerCase()}`}>
                    {log.status}
                  </span>
                </td>
              </tr>
            ))}
            {logs.length === 0 && (
              <tr>
                <td colSpan="7" style={{ textAlign: 'center', padding: '40px' }}>
                  No attendance records found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default AttendanceTable;
