<?php
// api/students.php
require_once 'db.php';
header('Content-Type: application/json');

try {
    $stmt = $pdo->query("SELECT uid, student_number, name, major FROM students ORDER BY name ASC");
    $students = $stmt->fetchAll();

    echo json_encode($students);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['error' => $e->getMessage()]);
}
?>
