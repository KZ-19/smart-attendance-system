<?php
// api/attendance.php
require_once 'db.php';
header('Content-Type: application/json');

try {
    $dateFilter = $_GET['date'] ?? null;
    
    $sql = "SELECT id, class_name, student_number, name, major, scan_date, scan_time, status FROM attendance";
    $params = [];

    if ($dateFilter) {
        $sql .= " WHERE scan_date = ?";
        $params[] = $dateFilter;
    }

    $sql .= " ORDER BY scan_date DESC, scan_time DESC LIMIT 500";

    $stmt = $pdo->prepare($sql);
    $stmt->execute($params);
    $attendance = $stmt->fetchAll();

    echo json_encode($attendance);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['error' => $e->getMessage()]);
}
?>
