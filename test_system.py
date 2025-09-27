#!/usr/bin/env python3
"""
Test script for Face Recognition Attendance System
Run this to verify all components are working correctly
"""

import os
import sys
import sqlite3
from pathlib import Path

def test_file_structure():
    """Test if all required files exist"""
    print("🔍 Testing file structure...")
    
    required_files = [
        'app.py',
        'recognizer.py',
        'requirements.txt',
        'README.md',
        'converted_keras/keras_model.h5',
        'converted_keras/labels.txt',
        'templates/index.html',
        'templates/attendance.html',
        'static/css/style.css'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print("✅ All required files present")
        return True

def test_dependencies():
    """Test if required Python packages are available"""
    print("\n🔍 Testing dependencies...")
    
    required_packages = [
        'flask',
        'cv2',
        'tensorflow',
        'numpy',
        'sqlite3'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'sqlite3':
                import sqlite3
            else:
                __import__(package)
            print(f"✅ {package} - OK")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - Missing")
    
    if missing_packages:
        print(f"\n❌ Missing packages: {missing_packages}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("✅ All dependencies available")
        return True

def test_model_loading():
    """Test if the model can be loaded"""
    print("\n🔍 Testing model loading...")
    
    try:
        from tensorflow import keras
        model = keras.models.load_model('converted_keras/keras_model.h5')
        print("✅ Model loaded successfully")
        print(f"   Input shape: {model.input_shape}")
        print(f"   Output shape: {model.output_shape}")
        return True
    except Exception as e:
        print(f"❌ Model loading failed: {e}")
        return False

def test_labels_file():
    """Test if labels file is properly formatted"""
    print("\n🔍 Testing labels file...")
    
    try:
        labels = {}
        with open('converted_keras/labels.txt', 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if line:
                    parts = line.split(' ', 1)
                    if len(parts) == 2:
                        try:
                            class_id = int(parts[0])
                            name = parts[1]
                            labels[class_id] = name
                        except ValueError:
                            print(f"❌ Invalid class ID on line {line_num}: {line}")
                            return False
                    else:
                        print(f"❌ Invalid format on line {line_num}: {line}")
                        return False
        
        print(f"✅ Labels file valid - {len(labels)} students found")
        for class_id, name in labels.items():
            print(f"   {class_id}: {name}")
        return True
    except Exception as e:
        print(f"❌ Labels file error: {e}")
        return False

def test_database_setup():
    """Test database initialization"""
    print("\n🔍 Testing database setup...")
    
    try:
        # Remove existing database for clean test
        if os.path.exists('attendance.db'):
            os.remove('attendance.db')
        
        # Import and initialize
        from app import init_db, populate_students
        init_db()
        populate_students()
        
        # Test database content
        conn = sqlite3.connect('attendance.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM students')
        student_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT * FROM students LIMIT 3')
        sample_students = cursor.fetchall()
        
        conn.close()
        
        print(f"✅ Database initialized - {student_count} students")
        print("   Sample students:")
        for student in sample_students:
            print(f"   ID: {student[0]}, Name: {student[1]}, Reg: {student[2]}")
        
        return True
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

def test_camera_access():
    """Test camera access"""
    print("\n🔍 Testing camera access...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Camera not accessible")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret and frame is not None:
            print(f"✅ Camera accessible - Frame shape: {frame.shape}")
            return True
        else:
            print("❌ Camera accessible but no frame captured")
            return False
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Face Recognition Attendance System - Test Suite")
    print("=" * 50)
    
    tests = [
        test_file_structure,
        test_dependencies,
        test_model_loading,
        test_labels_file,
        test_database_setup,
        test_camera_access
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to use.")
        print("\nTo start the application, run:")
        print("   python app.py")
    else:
        print("⚠️  Some tests failed. Please fix the issues before running the application.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
