import serial
import time
import mysql.connector
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()


# =====================================================
# CONFIGURATION
# =====================================================

COM_PORT = 'COM3'
BAUD_RATE = 9600

MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASS = os.getenv("MYSQL_PASS", "")
MYSQL_DB   = os.getenv("MYSQL_DB",   "rfid_attendance")

# First 1 minute = Present
# After 1 minute = Late
LATE_THRESHOLD_MINUTES = 1

# Total class duration
CLASS_DURATION_MINUTES = 2


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_db_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASS,
        database=MYSQL_DB
    )


def ensure_connected(connection):
    """Ping the DB and transparently reconnect if the connection was lost."""
    try:
        connection.ping(reconnect=True, attempts=3, delay=2)
    except Exception:
        connection = get_db_connection()
    return connection


try:
    db = get_db_connection()

    _init_cursor = db.cursor()

    _init_cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INT AUTO_INCREMENT PRIMARY KEY,
            class_name VARCHAR(100) NOT NULL,
            student_number VARCHAR(20) NOT NULL,
            name VARCHAR(100) NOT NULL,
            major VARCHAR(50) NOT NULL,
            scan_date DATE NOT NULL,
            scan_time TIME NOT NULL,
            status VARCHAR(20) NOT NULL
        )
    """)

    db.commit()
    _init_cursor.close()

    print("Database connected successfully.")

except Exception as e:
    print(f"Error connecting to MySQL: {e}")
    exit()


# =====================================================
# SERIAL CONNECTION
# =====================================================

try:
    ser = serial.Serial(
        COM_PORT,
        BAUD_RATE,
        timeout=0.1
    )

    time.sleep(2)

    print(f"Connected to Arduino on {COM_PORT}")

except Exception as e:
    print(f"Error connecting to Serial Port {COM_PORT}: {e}")
    exit()


# =====================================================
# AUTO MARK UNSCANNED STUDENTS ABSENT
# =====================================================

def auto_mark_unscanned_absent(class_name, session_date):
    global db
    db = ensure_connected(db)
    cursor = db.cursor()

    print("\nProcessing end-of-class attendance...")

    # Get all registered students
    cursor.execute("""
        SELECT student_number, name, major
        FROM students
    """)

    all_students = cursor.fetchall()

    # Get everyone who scanned during this class
    cursor.execute("""
        SELECT student_number
        FROM attendance
        WHERE class_name = %s
        AND scan_date = %s
    """, (class_name, session_date))

    scanned_students = {
        row[0] for row in cursor.fetchall()
    }

    absent_count = 0

    current_time = datetime.now().strftime("%H:%M:%S")

    # Students who have no scan record = Absent
    for student_num, name, major in all_students:

        if student_num not in scanned_students:

            cursor.execute("""
                INSERT INTO attendance
                (
                    class_name,
                    student_number,
                    name,
                    major,
                    scan_date,
                    scan_time,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                class_name,
                student_num,
                name,
                major,
                session_date,
                current_time,
                "Absent"
            ))

            absent_count += 1

    db.commit()
    cursor.close()

    print(
        f"Automatically marked "
        f"{absent_count} student(s) as ABSENT."
    )


# =====================================================
# EXPORT ATTENDANCE
# =====================================================

def export_class_attendance(class_name, session_date):
    global db
    db = ensure_connected(db)
    cursor = db.cursor()

    print(
        f"\n--- EXPORTING ATTENDANCE FOR: "
        f"{class_name} ---"
    )

    query = """
        SELECT
            student_number,
            name,
            major,
            scan_date,
            scan_time,
            status
        FROM attendance
        WHERE class_name = %s
        AND scan_date = %s
        ORDER BY student_number ASC
    """

    cursor.execute(
        query,
        (class_name, session_date)
    )

    rows = cursor.fetchall()
    cursor.close()

    if not rows:
        print("No attendance recorded.")
        return

    columns = [
        "student_number",
        "name",
        "major",
        "scan_date",
        "scan_time",
        "status"
    ]

    df = pd.DataFrame(
        rows,
        columns=columns
    )

    # Make MySQL TIME readable
    df["scan_time"] = df["scan_time"].astype(str)

    output_dir = "Attendance_Reports"

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H%M%S"
    )

    # Prevent invalid filename characters
    safe_class_name = "".join(
        c if c.isalnum() or c in "-_" else "_"
        for c in class_name
    )

    excel_path = os.path.join(
        output_dir,
        f"{safe_class_name}_{timestamp}.xlsx"
    )

    csv_path = os.path.join(
        output_dir,
        f"{safe_class_name}_{timestamp}.csv"
    )

    df.to_csv(
        csv_path,
        index=False
    )

    df.to_excel(
        excel_path,
        index=False
    )

    print("Attendance exported successfully!")
    print(f"Excel: {excel_path}")
    print(f"CSV:   {csv_path}")


# =====================================================
# MAIN CLASS SESSION
# =====================================================

def run_class_session():
    global db
    db = ensure_connected(db)
    cursor = db.cursor()

    print("\n" + "=" * 50)

    class_name = input(
        "Enter Class / Subject Name "
        "(e.g. CSE101_Period1): "
    ).strip()

    if not class_name:
        class_name = "Class_Session"

    class_start_time = datetime.now()

    late_time_limit = (
        class_start_time
        + timedelta(
            minutes=LATE_THRESHOLD_MINUTES
        )
    )

    class_end_time = (
        class_start_time
        + timedelta(
            minutes=CLASS_DURATION_MINUTES
        )
    )

    session_date = class_start_time.strftime(
        "%Y-%m-%d"
    )

    print(f"\nCLASS STARTED: {class_name}")
    print(f"Date: {session_date}")

    print(
        "Start Time: "
        + class_start_time.strftime("%H:%M:%S")
    )

    print(
        "Late after: "
        + late_time_limit.strftime("%H:%M:%S")
    )

    print(
        "Class End: "
        + class_end_time.strftime("%H:%M:%S")
    )

    print("=" * 50)

    ser.reset_input_buffer()

    try:

        while True:

            now = datetime.now()

            # =========================================
            # CLASS END
            # =========================================

            if now >= class_end_time:

                print(
                    f"\n{CLASS_DURATION_MINUTES} "
                    "minutes elapsed."
                )

                print("Class session ended.")

                break

            # =========================================
            # RFID SERIAL DATA
            # =========================================

            if ser.in_waiting > 0:

                raw_uid = (
                    ser.readline()
                    .decode(
                        "utf-8",
                        errors="ignore"
                    )
                    .strip()
                )

                if not raw_uid.startswith("UID:"):
                    continue

                card_uid = (
                    raw_uid
                    .replace("UID:", "")
                    .strip()
                    .upper()
                )

                current_date = now.strftime(
                    "%Y-%m-%d"
                )

                current_time = now.strftime(
                    "%H:%M:%S"
                )

                print(
                    f"\nCard detected: {card_uid}"
                )

                # =====================================
                # FIND STUDENT
                # =====================================

                cursor.execute("""
                    SELECT
                        student_number,
                        name,
                        major
                    FROM students
                    WHERE uid = %s
                """, (card_uid,))

                student = cursor.fetchone()

                # =====================================
                # UNKNOWN CARD
                # =====================================

                if not student:

                    print(
                        f"Unknown Card: {card_uid}"
                    )

                    ser.write(
                        b"NOT_FOUND\n"
                    )

                    continue

                student_num, name, major = student

                # =====================================
                # CHECK PREVIOUS SCAN
                # =====================================

                cursor.execute("""
                    SELECT status
                    FROM attendance
                    WHERE student_number = %s
                    AND scan_date = %s
                    AND class_name = %s
                    LIMIT 1
                """, (
                    student_num,
                    current_date,
                    class_name
                ))

                existing_record = cursor.fetchone()

                # =====================================
                # DUPLICATE SCAN
                # =====================================

                if existing_record:

                    previous_status = (
                        existing_record[0]
                        .strip()
                    )

                    print(
                        f"Duplicate scan: "
                        f"{name} "
                        f"({student_num})"
                    )

                    print(
                        f"Existing status: "
                        f"{previous_status}"
                    )

                    # -----------------------------
                    # Was previously PRESENT
                    # -----------------------------

                    if previous_status == "Present":

                        ser.write(
                            b"DUPLICATE_PRESENT\n"
                        )

                    # -----------------------------
                    # Was previously LATE
                    # -----------------------------

                    elif previous_status == "Late":

                        ser.write(
                            b"DUPLICATE_LATE\n"
                        )

                    # -----------------------------
                    # Was ABSENT
                    # -----------------------------

                    elif previous_status == "Absent":

                        ser.write(
                            b"DUPLICATE_ABSENT\n"
                        )

                    else:

                        ser.write(
                            b"DUPLICATE\n"
                        )

                    continue

                # =====================================
                # LATE ATTENDANCE
                # =====================================

                if now > late_time_limit:

                    print(
                        f"LATE: "
                        f"{name} "
                        f"({student_num})"
                    )

                    cursor.execute("""
                        INSERT INTO attendance
                        (
                            class_name,
                            student_number,
                            name,
                            major,
                            scan_date,
                            scan_time,
                            status
                        )
                        VALUES
                        (%s, %s, %s, %s, %s, %s, %s)
                    """, (
                        class_name,
                        student_num,
                        name,
                        major,
                        current_date,
                        current_time,
                        "Late"
                    ))

                    db.commit()

                    # IMPORTANT:
                    # Arduino receives LATE
                    ser.write(
                        b"LATE\n"
                    )

                    continue

                # =====================================
                # PRESENT
                # =====================================

                cursor.execute("""
                    INSERT INTO attendance
                    (
                        class_name,
                        student_number,
                        name,
                        major,
                        scan_date,
                        scan_time,
                        status
                    )
                    VALUES
                    (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    class_name,
                    student_num,
                    name,
                    major,
                    current_date,
                    current_time,
                    "Present"
                ))

                db.commit()

                print(
                    f"PRESENT: "
                    f"{name} "
                    f"({student_num})"
                )

                response = (
                    f"OK:{student_num}\n"
                )

                ser.write(
                    response.encode("utf-8")
                )

            time.sleep(0.05)

    except KeyboardInterrupt:

        print(
            "\nClass session "
            "stopped manually."
        )

    # =============================================
    # CLASS FINISHED
    # =============================================

    cursor.close()

    auto_mark_unscanned_absent(
        class_name,
        session_date
    )

    export_class_attendance(
        class_name,
        session_date
    )


# =====================================================
# MULTI CLASS
# =====================================================

if __name__ == "__main__":

    while True:

        run_class_session()

        print(
            "\nWhat would you like "
            "to do next?"
        )

        print(
            "1. Start Next Class Session"
        )

        print(
            "2. Exit Program"
        )

        choice = input(
            "Enter option (1 or 2): "
        ).strip()

        if choice != "1":

            print(
                "Exiting Attendance System."
            )

            break


# =====================================================
# CLEANUP
# =====================================================

try:
    ser.close()
except:
    pass

try:
    db.close()
except:
    pass