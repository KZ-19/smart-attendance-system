import { useState, useEffect } from 'react';

const DashboardOverview = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/stats.php')
      .then(res => res.json())
      .then(data => {
        setStats(data);
        setLoading(false);
      })
      .catch(err => console.error("Failed to fetch stats", err));
  }, []);

  if (loading) return (
    <div className="loading fade-in">
      <div className="spinner"></div> Loading Dashboard...
    </div>
  );

  return (
    <div className="fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '40px' }}>
      <div className="stats-grid">
        <div className="stat-card glass-panel">
          <div className="stat-icon icon-blue">
            <svg width="24" height="24" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" /></svg>
          </div>
          <div className="stat-title">Total Students</div>
          <div className="stat-value">{stats?.totalStudents || 0}</div>
        </div>

        <div className="stat-card glass-panel">
          <div className="stat-icon icon-green">
            <svg width="24" height="24" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
          </div>
          <div className="stat-title">Today's Attendance</div>
          <div className="stat-value">{stats?.todayAttendance || 0}</div>
        </div>

        <div className="stat-card glass-panel">
          <div className="stat-icon icon-purple">
            <svg width="24" height="24" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9.5a2.5 2.5 0 00-2.5-2.5H15" /></svg>
          </div>
          <div className="stat-title">Total Classes Recorded</div>
          <div className="stat-value">{stats?.totalClasses || 0}</div>
        </div>
      </div>

      <div>
        <h2 style={{ marginBottom: '24px' }}>Recent Scans</h2>
        <div className="table-container glass-panel">
          <table>
            <thead>
              <tr>
                <th>Student Name</th>
                <th>Major</th>
                <th>Class</th>
                <th>Time</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {stats?.recentScans?.map((scan, index) => (
                <tr key={index}>
                  <td>{scan.name}</td>
                  <td>{scan.major}</td>
                  <td>{scan.class_name}</td>
                  <td>{scan.scan_time}</td>
                  <td>
                    <span className={`status-badge status-${scan.status.toLowerCase()}`}>
                      {scan.status}
                    </span>
                  </td>
                </tr>
              ))}
              {(!stats?.recentScans || stats.recentScans.length === 0) && (
                <tr>
                  <td colSpan="5" style={{ textAlign: 'center', padding: '32px' }}>No recent scans recorded.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default DashboardOverview;
