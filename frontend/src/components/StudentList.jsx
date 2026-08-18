import { useState, useEffect } from 'react';

const StudentList = () => {
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/students.php')
      .then(res => res.json())
      .then(data => {
        setStudents(data);
        setLoading(false);
      })
      .catch(err => console.error("Failed to fetch students", err));
  }, []);

  if (loading) return (
    <div className="loading fade-in">
      <div className="spinner"></div> Loading Students Directory...
    </div>
  );

  return (
    <div className="fade-in">
      <div className="table-container glass-panel">
        <table>
          <thead>
            <tr>
              <th>Student ID</th>
              <th>Name</th>
              <th>Major</th>
              <th>RFID UID</th>
            </tr>
          </thead>
          <tbody>
            {students.map((student) => (
              <tr key={student.uid}>
                <td style={{ fontWeight: 500 }}>{student.student_number}</td>
                <td>{student.name}</td>
                <td>{student.major}</td>
                <td style={{ fontFamily: 'monospace', color: 'var(--text-muted)' }}>{student.uid}</td>
              </tr>
            ))}
            {students.length === 0 && (
              <tr>
                <td colSpan="4" style={{ textAlign: 'center', padding: '40px' }}>
                  No students registered.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default StudentList;
