import cv2
import numpy as np
import tensorflow as tf
from tensorflow import keras
import sqlite3
from datetime import datetime
import threading
import time
import base64
import os
import random
from io import BytesIO

class FaceRecognizer:
    def __init__(self):
        self.model = None
        self.labels = {}
        self.face_cascade = None
        self.is_running = False
        self.confidence_threshold = 0.8
        self.marked_students = set()  # Track students already marked in current session
        self.current_frame = None
        self.frame_lock = threading.Lock()
        self.cap = None
        self.test_mode = os.environ.get('TEST_MODE', None)
        self.test_counter = 0
        self.pending_verification = None  # Store pending verification data
        self.verification_lock = threading.Lock()
        self.single_student_mode = True  # Only identify one student per session
        self.session_complete = False  # Track if current session is complete
        
        self.load_model()
        self.load_labels()
        self.setup_face_detection()
    
    def load_model(self):
        """Load the pre-trained Keras model"""
        try:
            self.model = keras.models.load_model('converted_keras/keras_model.h5')
            print("Model loaded successfully")
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
    
    def load_labels(self):
        """Load labels from labels.txt"""
        try:
            with open('converted_keras/labels.txt', 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        parts = line.split(' ', 1)
                        if len(parts) == 2:
                            class_id = int(parts[0])
                            name = parts[1]
                            self.labels[class_id] = name
            print(f"Loaded {len(self.labels)} labels")
        except Exception as e:
            print(f"Error loading labels: {e}")
            raise
    
    def setup_face_detection(self):
        """Setup OpenCV face detection"""
        try:
            # Load face cascade classifier
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            print("Face detection setup complete")
        except Exception as e:
            print(f"Error setting up face detection: {e}")
            raise
    
    def preprocess_face(self, face_img):
        """Preprocess face image for model prediction"""
        # Resize to model input size (assuming 224x224, adjust if different)
        face_resized = cv2.resize(face_img, (224, 224))
        
        # Convert BGR to RGB
        face_rgb = cv2.cvtColor(face_resized, cv2.COLOR_BGR2RGB)
        
        # Normalize pixel values to [0, 1]
        face_normalized = face_rgb.astype(np.float32) / 255.0
        
        # Add batch dimension
        face_batch = np.expand_dims(face_normalized, axis=0)
        
        return face_batch
    
    def predict_face(self, face_img):
        """Predict the identity of a face"""
        # Test mode simulation
        if self.test_mode:
            return self.simulate_prediction()
        
        try:
            # Preprocess the face
            processed_face = self.preprocess_face(face_img)
            
            # Make prediction
            predictions = self.model.predict(processed_face, verbose=0)
            
            # Get the class with highest probability
            predicted_class = np.argmax(predictions[0])
            confidence = np.max(predictions[0])
            
            return predicted_class, confidence
        except Exception as e:
            print(f"Error in face prediction: {e}")
            return None, 0.0
    
    def simulate_prediction(self):
        """Simulate face prediction for testing"""
        self.test_counter += 1
        
        if self.test_mode == 'success':
            # Always return successful recognition
            student_ids = list(self.labels.keys())
            if student_ids:
                predicted_class = random.choice(student_ids)
                confidence = random.uniform(0.85, 0.98)  # High confidence
                return predicted_class, confidence
            return 0, 0.9
            
        elif self.test_mode == 'fail':
            # Always return failed recognition (low confidence)
            confidence = random.uniform(0.3, 0.7)  # Low confidence
            return 0, confidence
            
        elif self.test_mode == 'mixed':
            # Mix of success and failure
            if self.test_counter % 3 == 0:  # Every 3rd attempt fails
                confidence = random.uniform(0.3, 0.7)  # Low confidence
                return 0, confidence
            else:
                student_ids = list(self.labels.keys())
                if student_ids:
                    predicted_class = random.choice(student_ids)
                    confidence = random.uniform(0.85, 0.98)  # High confidence
                    return predicted_class, confidence
                return 0, 0.9
        
        return None, 0.0
    
    def set_pending_verification(self, student_name, register_number, confidence, face_img=None):
        """Set a student for verification"""
        with self.verification_lock:
            # Don't set if there's already a pending verification for the same student
            if (self.pending_verification and 
                self.pending_verification.get('name') == student_name):
                return False
            
            # Don't set if session is already complete
            if self.session_complete:
                return False
            
            self.pending_verification = {
                'name': student_name,
                'register_number': register_number,
                'confidence': confidence,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'created_at': time.time(),  # For timeout checking
                'face_image': face_img  # Store the face image for saving later
            }
            return True
    
    def get_pending_verification(self):
        """Get current pending verification, auto-clear if expired"""
        with self.verification_lock:
            if self.pending_verification:
                # Check if verification has expired (30 seconds timeout)
                if time.time() - self.pending_verification.get('created_at', 0) > 30:
                    print(f"⏰ Verification timeout for {self.pending_verification['name']}")
                    self.pending_verification = None
                    return None
                return self.pending_verification.copy()
            return None
    
    def clear_pending_verification(self):
        """Clear pending verification"""
        with self.verification_lock:
            self.pending_verification = None
    
    def start_new_session(self):
        """Start a new identification session"""
        with self.verification_lock:
            self.session_complete = False
            self.pending_verification = None
        print("🔄 New identification session started")
    
    def complete_session(self):
        """Mark current session as complete"""
        with self.verification_lock:
            self.session_complete = True
        print("✅ Identification session completed")
    
    def is_session_complete(self):
        """Check if current session is complete"""
        with self.verification_lock:
            return self.session_complete
    
    def approve_verification(self):
        """Approve the pending verification and mark attendance"""
        with self.verification_lock:
            if not self.pending_verification:
                return False, "No pending verification"
            
            student_name = self.pending_verification['name']
            register_number = self.pending_verification['register_number']
            face_image = self.pending_verification.get('face_image')
            
            # Save face image if available
            image_filename = None
            if face_image is not None:
                image_filename = self.save_face_image(face_image, student_name, register_number)
                if image_filename:
                    print(f"📸 Face image saved: {image_filename}")
            
            # Clear pending verification immediately to prevent duplicates
            self.pending_verification = None
            
            # Mark attendance with image path
            success, message = self.mark_attendance(student_name, register_number, image_filename)
            
            if success:
                self.marked_students.add(student_name)
                # Complete session after successful approval
                if self.single_student_mode:
                    self.session_complete = True
                    print(f"✅ Session completed for {student_name}")
            
            return success, message
    
    def reject_verification(self):
        """Reject the pending verification"""
        with self.verification_lock:
            if not self.pending_verification:
                return False, "No pending verification"
            
            self.pending_verification = None
            return True, "Verification rejected"

    def save_face_image(self, face_img, student_name, register_number):
        """Save the captured face image"""
        try:
            # Create filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{register_number}_{student_name}_{timestamp}.jpg"
            filepath = os.path.join('captured_images', filename)
            
            # Save the face image
            cv2.imwrite(filepath, face_img)
            return filename
        except Exception as e:
            print(f"Error saving face image: {e}")
            return None

    def mark_attendance(self, student_name, register_number, image_path=None):
        """Mark attendance for a student"""
        try:
            conn = sqlite3.connect('attendance.db')
            cursor = conn.cursor()
            
            # Check if student is already marked
            cursor.execute(
                'SELECT COUNT(*) FROM attendance WHERE name = ?',
                (student_name,)
            )
            
            if cursor.fetchone()[0] > 0:
                conn.close()
                return False, "Already marked present"
            
            # Mark attendance
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute(
                'INSERT INTO attendance (register_number, name, status, timestamp, image_path) VALUES (?, ?, ?, ?, ?)',
                (register_number, student_name, 'Present', timestamp, image_path)
            )
            
            conn.commit()
            conn.close()
            
            return True, "Attendance marked successfully"
        except Exception as e:
            print(f"Error marking attendance: {e}")
            return False, f"Database error: {e}"
    
    def start_recognition(self):
        """Start the face recognition process"""
        self.is_running = True
        self.marked_students.clear()  # Clear marked students for new session
        
        # Initialize camera
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        print("Face recognition started. Press 'ESC' to stop.")
        
        # Variables for recognition timing
        last_recognition_time = 0
        recognition_interval = 2.0  # Recognize every 2 seconds
        
        while self.is_running:
            ret, frame = cap.read()
            if not ret:
                print("Error: Could not read frame")
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100)
            )
            
            current_time = time.time()
            
            # Process each detected face
            for (x, y, w, h) in faces:
                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Extract face region
                face_roi = frame[y:y+h, x:x+w]
                
                # Perform recognition only at intervals
                if current_time - last_recognition_time > recognition_interval:
                    predicted_class, confidence = self.predict_face(face_roi)
                    
                    if predicted_class is not None and confidence > self.confidence_threshold:
                        if predicted_class in self.labels:
                            student_name = self.labels[predicted_class]
                            register_number = f"REG{predicted_class:03d}"
                            
                            # Display recognition result
                            label = f"{student_name} ({confidence:.2f})"
                            cv2.putText(frame, label, (x, y-10), 
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                            
                            # Mark attendance if not already marked
                            if student_name not in self.marked_students:
                                success, message = self.mark_attendance(student_name, register_number)
                                if success:
                                    self.marked_students.add(student_name)
                                    print(f"✓ Attendance marked: {student_name} ({register_number})")
                                    
                                    # Show success message on frame
                                    cv2.putText(frame, "ATTENDANCE MARKED!", (x, y+h+30),
                                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                                else:
                                    print(f"⚠ {student_name}: {message}")
                        else:
                            cv2.putText(frame, "Unknown Person", (x, y-10),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    else:
                        cv2.putText(frame, "Unregistered Student", (x, y-10),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    
                    last_recognition_time = current_time
            
            # Add instructions to frame
            cv2.putText(frame, "Press ESC to stop", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Add attendance count
            present_count = len(self.marked_students)
            cv2.putText(frame, f"Present: {present_count}", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Display frame
            cv2.imshow('Face Recognition Attendance', frame)
            
            # Check for ESC key
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC key
                break
        
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        self.is_running = False
        print("Face recognition stopped.")
    
    def stop_recognition(self):
        """Stop the face recognition process"""
        self.is_running = False
        if self.cap is not None:
            self.cap.release()
            self.cap = None
    
    def generate_frames(self):
        """Generate frames for video streaming"""
        self.is_running = True
        self.start_new_session()  # Start fresh session
        
        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("Error: Could not open camera")
            return
        
        # Set camera properties for better performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("Video streaming started for web interface - Single student mode")
        
        # Variables for recognition timing
        last_recognition_time = 0
        recognition_interval = 2.0  # Recognize every 2 seconds
        
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                print("Error: Could not read frame")
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Check if session is complete
            if self.is_session_complete():
                # Show session complete message
                cv2.putText(frame, "SESSION COMPLETE", (frame.shape[1]//2 - 150, frame.shape[0]//2 - 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                cv2.putText(frame, "Student identified successfully", (frame.shape[1]//2 - 180, frame.shape[0]//2),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(frame, "Check web interface for options", (frame.shape[1]//2 - 200, frame.shape[0]//2 + 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Store current frame for streaming
                with self.frame_lock:
                    self.current_frame = frame.copy()
                
                # Encode frame as JPEG
                ret, buffer = cv2.imencode('.jpg', frame)
                if ret:
                    frame_bytes = buffer.tobytes()
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                
                time.sleep(0.1)  # Slower refresh when session complete
                continue
            
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100)
            )
            
            current_time = time.time()
            
            # Process each detected face
            for (x, y, w, h) in faces:
                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Extract face region
                face_roi = frame[y:y+h, x:x+w]
                
                # Check if there's a pending verification - if so, pause recognition
                current_pending = self.get_pending_verification()
                
                if current_pending:
                    # Show pending verification info
                    student_name = current_pending['name']
                    label = f"{student_name} - PENDING VERIFICATION"
                    cv2.putText(frame, label, (x, y-10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                    cv2.putText(frame, "VERIFICATION PENDING", (x, y+h+30),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                    cv2.putText(frame, "Please check web interface", (x, y+h+55),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
                else:
                    # Perform recognition only at intervals and when no verification is pending
                    if current_time - last_recognition_time > recognition_interval:
                        predicted_class, confidence = self.predict_face(face_roi)
                        
                        if predicted_class is not None and confidence > self.confidence_threshold:
                            if predicted_class in self.labels:
                                student_name = self.labels[predicted_class]
                                register_number = f"REG{predicted_class:03d}"
                                
                                # Display recognition result
                                label = f"{student_name} ({confidence:.2f})"
                                cv2.putText(frame, label, (x, y-10), 
                                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                                
                                # Check if student needs verification
                                if student_name not in self.marked_students:
                                    # Try to set new pending verification with face image
                                    verification_set = self.set_pending_verification(student_name, register_number, confidence, face_roi)
                                    if verification_set:
                                        print(f"🔍 Verification needed: {student_name} ({register_number}) - Confidence: {confidence:.2f}")
                                    
                                    # Show verification needed message
                                    cv2.putText(frame, "VERIFICATION NEEDED", (x, y+h+30),
                                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                                    cv2.putText(frame, "Check Web Interface", (x, y+h+55),
                                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
                                else:
                                    # Show already marked message
                                    cv2.putText(frame, "ALREADY MARKED", (x, y+h+30),
                                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                            else:
                                cv2.putText(frame, "Unknown Person", (x, y-10),
                                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                        else:
                            cv2.putText(frame, "Unregistered Student", (x, y-10),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                        
                        last_recognition_time = current_time
            
            # Add status information to frame
            cv2.putText(frame, f"Present: {len(self.marked_students)}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Check if recognition is paused due to pending verification
            current_pending = self.get_pending_verification()
            
            if current_pending:
                cv2.putText(frame, "RECOGNITION PAUSED", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                cv2.putText(frame, "Awaiting Verification", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            elif self.test_mode:
                cv2.putText(frame, f"TEST MODE: {self.test_mode.upper()}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                cv2.putText(frame, "Simulated Recognition Active", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            else:
                cv2.putText(frame, "Face Recognition Active", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Store current frame for streaming
            with self.frame_lock:
                self.current_frame = frame.copy()
            
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            
            time.sleep(0.033)  # ~30 FPS
        
        # Cleanup
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        print("Video streaming stopped.")
    
    def get_current_frame_base64(self):
        """Get current frame as base64 encoded string"""
        with self.frame_lock:
            if self.current_frame is not None:
                ret, buffer = cv2.imencode('.jpg', self.current_frame)
                if ret:
                    img_base64 = base64.b64encode(buffer).decode('utf-8')
                    return f"data:image/jpeg;base64,{img_base64}"
        return None
