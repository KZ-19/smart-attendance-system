<?php
// api/stats.php
require_once 'db.php';
header('Content-Type: application/json');

try {
    // Total Students
    $stmt = $pdo->query("SELECT COUNT(*) as total FROM students");
    $totalStudents = $stmt->fetch()['total'];

    // Today's Attendance
    $today = date('Y-m-d');
    $stmt = $pdo->prepare("SELECT COUNT(*) as total FROM attendance WHERE scan_date = ?");
    $stmt->execute([$today]);
    $todayAttendance = $stmt->fetch()['total'];

    // Total Classes Recorded (Unique class_name + scan_date combinations)
    $stmt = $pdo->query("SELECT COUNT(DISTINCT class_name, scan_date) as total FROM attendance");
    $totalClasses = $stmt->fetch()['total'];

    // Recent Scans (last 5)
    $stmt = $pdo->query("SELECT name, major, status, scan_time, class_name FROM attendance ORDER BY id DESC LIMIT 5");
    $recentScans = $stmt->fetchAll();

    echo json_encode([
        'totalStudents' => $totalStudents,
        'todayAttendance' => $todayAttendance,
        'totalClasses' => $totalClasses,
        'recentScans' => $recentScans
    ]);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['error' => $e->getMessage()]);
}
?>
