from flask import Flask, render_template, request, jsonify, redirect, url_for, Response, send_from_directory
import sqlite3
import os
from datetime import datetime
from recognizer import FaceRecognizer
import threading
import time

app = Flask(__name__)
app.secret_key = 'face_recognition_attendance_system'

# Initialize face recognizer
recognizer = FaceRecognizer()

# Check if running in test mode
test_mode = os.environ.get('TEST_MODE', None)
if test_mode:
    print(f"🧪 Application running in TEST MODE: {test_mode}")
    print("   Face recognition will be simulated for testing purposes")

# Database setup
def init_db():
    """Initialize the SQLite database with attendance table"""
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    # Create attendance table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            register_number TEXT NOT NULL,
            name TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Present',
            timestamp DATETIME NOT NULL,
            session_id TEXT NOT NULL DEFAULT 'default',
            image_path TEXT
        )
    ''')
    
    # Create students table from labels
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            register_number TEXT
        )
    ''')
    
    # Check if image_path column exists, if not add it (for existing databases)
    cursor.execute("PRAGMA table_info(attendance)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if 'image_path' not in columns:
        print("🔧 Adding image_path column to existing database...")
        cursor.execute('ALTER TABLE attendance ADD COLUMN image_path TEXT')
        print("✅ Database schema updated successfully")
    
    conn.commit()
    conn.close()

def populate_students():
    """Populate students table from labels.txt"""
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    # Clear existing students
    cursor.execute('DELETE FROM students')
    
    # Read labels and populate students
    with open('converted_keras/labels.txt', 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                parts = line.split(' ', 1)
                if len(parts) == 2:
                    class_id = int(parts[0])
                    name = parts[1]
                    # Generate register number (you can modify this logic)
                    register_number = f"REG{class_id:03d}"
                    cursor.execute(
                        'INSERT INTO students (id, name, register_number) VALUES (?, ?, ?)',
                        (class_id, name, register_number)
                    )
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    """Home page with navigation options"""
    return render_template('index.html')

@app.route('/start_attendance')
def start_attendance():
    """Start the attendance capture process"""
    try:
        if recognizer.is_running:
            return jsonify({
                'status': 'info',
                'message': 'Attendance capture is already running.'
            })
        
        return jsonify({
            'status': 'success',
            'message': 'Attendance capture started. Video feed is now active.'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error starting attendance: {str(e)}'
        })

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(recognizer.generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/stop_attendance')
def stop_attendance():
    """Stop the attendance capture process"""
    recognizer.stop_recognition()
    return jsonify({
        'status': 'success',
        'message': 'Attendance capture stopped.'
    })

@app.route('/attendance_list')
def attendance_list():
    """Display attendance list page"""
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    # Get all students with their attendance status
    try:
        cursor.execute('''
            SELECT s.register_number, s.name, 
                   COALESCE(a.status, 'Not Attended') as status,
                   a.timestamp, a.image_path
            FROM students s
            LEFT JOIN attendance a ON s.name = a.name
            ORDER BY s.register_number
        ''')
    except sqlite3.OperationalError as e:
        # Fallback query without image_path if column doesn't exist
        print(f"Database error: {e}")
        print("Using fallback query without image support...")
        cursor.execute('''
            SELECT s.register_number, s.name, 
                   COALESCE(a.status, 'Not Attended') as status,
                   a.timestamp, NULL as image_path
            FROM students s
            LEFT JOIN attendance a ON s.name = a.name
            ORDER BY s.register_number
        ''')
    
    students = cursor.fetchall()
    conn.close()
    
    return render_template('attendance.html', students=students)

@app.route('/reset_attendance', methods=['POST'])
def reset_attendance():
    """Reset attendance for a new session"""
    try:
        conn = sqlite3.connect('attendance.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM attendance')
        conn.commit()
        conn.close()
        
        return jsonify({
            'status': 'success',
            'message': 'Attendance reset successfully.'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error resetting attendance: {str(e)}'
        })

@app.route('/get_attendance_status')
def get_attendance_status():
    """Get current attendance statistics"""
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    # Count total students
    cursor.execute('SELECT COUNT(*) FROM students')
    total_students = cursor.fetchone()[0]
    
    # Count present students
    cursor.execute('SELECT COUNT(*) FROM attendance WHERE status = "Present"')
    present_students = cursor.fetchone()[0]
    
    # Count absent students (explicitly marked as absent)
    cursor.execute('SELECT COUNT(*) FROM attendance WHERE status = "Absent"')
    absent_students = cursor.fetchone()[0]
    
    # Not attended = total - (present + absent)
    not_attended_students = total_students - (present_students + absent_students)
    
    conn.close()
    
    return jsonify({
        'total_students': total_students,
        'present_students': present_students,
        'absent_students': absent_students,
        'not_attended_students': not_attended_students,
        'test_mode': test_mode
    })

@app.route('/get_test_mode')
def get_test_mode():
    """Get current test mode status"""
    return jsonify({
        'test_mode': test_mode,
        'is_test_mode': test_mode is not None
    })

@app.route('/get_pending_verification')
def get_pending_verification():
    """Get current pending verification"""
    pending = recognizer.get_pending_verification()
    
    # Remove face_image from pending data as it's not JSON serializable
    if pending and 'face_image' in pending:
        pending_copy = pending.copy()
        del pending_copy['face_image']
        pending = pending_copy
    
    return jsonify({
        'pending': pending,
        'has_pending': pending is not None
    })

@app.route('/approve_verification', methods=['POST'])
def approve_verification():
    """Approve the pending verification"""
    try:
        success, message = recognizer.approve_verification()
        return jsonify({
            'status': 'success' if success else 'error',
            'message': message
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error approving verification: {str(e)}'
        })

@app.route('/reject_verification', methods=['POST'])
def reject_verification():
    """Reject the pending verification"""
    try:
        success, message = recognizer.reject_verification()
        return jsonify({
            'status': 'success' if success else 'error',
            'message': message
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error rejecting verification: {str(e)}'
        })

@app.route('/get_session_status')
def get_session_status():
    """Get current session status"""
    return jsonify({
        'is_complete': recognizer.is_session_complete(),
        'is_running': recognizer.is_running
    })

@app.route('/start_new_session', methods=['POST'])
def start_new_session():
    """Start a new identification session"""
    try:
        recognizer.start_new_session()
        return jsonify({
            'status': 'success',
            'message': 'New session started. Ready for next student.'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error starting new session: {str(e)}'
        })

@app.route('/mark_absent', methods=['POST'])
def mark_absent():
    """Mark a student as absent"""
    try:
        data = request.get_json()
        student_name = data.get('name')
        register_number = data.get('register_number')
        
        if not student_name or not register_number:
            return jsonify({
                'status': 'error',
                'message': 'Student name and register number required'
            })
        
        conn = sqlite3.connect('attendance.db')
        cursor = conn.cursor()
        
        # Check if student already has attendance record
        cursor.execute('SELECT COUNT(*) FROM attendance WHERE name = ?', (student_name,))
        if cursor.fetchone()[0] > 0:
            conn.close()
            return jsonify({
                'status': 'error',
                'message': 'Student already has attendance record'
            })
        
        # Mark as absent
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute(
            'INSERT INTO attendance (register_number, name, status, timestamp, image_path) VALUES (?, ?, ?, ?, ?)',
            (register_number, student_name, 'Absent', timestamp, None)
        )
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'status': 'success',
            'message': f'{student_name} marked as absent'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error marking absent: {str(e)}'
        })

@app.route('/images/<filename>')
def serve_image(filename):
    """Serve captured face images"""
    return send_from_directory('captured_images', filename)

if __name__ == '__main__':
    # Initialize database and populate students
    init_db()
    populate_students()
    
    # Get port from environment variable or use default
    port = int(os.environ.get('FLASK_PORT', 5000))
    
    print("Face Recognition Attendance System")
    print("================================")
    print(f"Starting Flask server on port {port}...")
    print(f"Open http://localhost:{port} in your browser")
    
    app.run(debug=True, host='0.0.0.0', port=port)
