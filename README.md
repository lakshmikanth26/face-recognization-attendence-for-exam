# Face Recognition Attendance System for Exams

A complete Python-based Face Recognition Attendance System built with Flask, OpenCV, and TensorFlow. This system automatically captures student attendance during exams using facial recognition technology.

## 🚀 Features

- **Real-time Face Recognition**: Uses pre-trained TensorFlow/Keras model for accurate face detection
- **Automated Attendance**: Automatically marks attendance when a face is recognized with high confidence
- **Web Interface**: Modern, responsive Flask web application
- **Database Management**: SQLite database for storing attendance records
- **Duplicate Prevention**: Ensures each student is marked only once per session
- **Export Functionality**: Export attendance reports to CSV format
- **Print Support**: Print-friendly attendance reports
- **Session Management**: Reset attendance for new exam sessions

## 📋 Requirements

- Python 3.8 or higher
- Webcam/Camera for face capture
- Pre-trained Keras model (`keras_model.h5`)
- Student labels file (`labels.txt`)

## 🛠️ Installation

1. **Clone or download the project**
   ```bash
   cd face-recognization-attendence-for-exam
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify model and labels files**
   - Ensure `converted_keras/keras_model.h5` exists
   - Ensure `converted_keras/labels.txt` exists with proper format

## 📁 Project Structure

```
face-recognization-attendence-for-exam/
├── app.py                 # Flask application entry point
├── recognizer.py          # Face recognition and attendance logic
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── attendance.db         # SQLite database (created automatically)
├── converted_keras/
│   ├── keras_model.h5    # Pre-trained TensorFlow model
│   └── labels.txt        # Student names and IDs mapping
├── static/
│   └── css/
│       └── style.css     # CSS styling
└── templates/
    ├── index.html        # Home page template
    └── attendance.html   # Attendance list template
```

## 📝 Labels File Format

The `labels.txt` file should contain student information in the following format:
```
0 StudentName1
1 StudentName2
2 StudentName3
...
```

Example:
```
0 Bhoomika
1 Spoorthi
2 Vaishnavi
3 Yashwanth
4 Harini
```

## 🚀 Usage

1. **Start the application**
   ```bash
   python app.py
   ```

2. **Access the web interface**
   - Open your browser and go to `http://localhost:5000`
   - You'll see the main dashboard with attendance statistics

3. **Start Attendance Capture**
   - Click "Start Recognition" button
   - Position yourself in front of the camera
   - The system will automatically detect and recognize faces
   - Attendance will be marked when a face is recognized with high confidence
   - Press `ESC` key to stop the camera

4. **View Attendance List**
   - Click "View List" to see all students and their attendance status
   - Export the list to CSV or print the report

5. **Reset Session**
   - Click "Reset Attendance" to clear all attendance records for a new session

## 🎯 System Workflow

1. **Initialization**: System loads the pre-trained model and student labels
2. **Face Detection**: OpenCV detects faces in the camera feed
3. **Face Recognition**: TensorFlow model predicts the identity of detected faces
4. **Confidence Check**: Only faces recognized with >80% confidence are processed
5. **Attendance Marking**: Student attendance is recorded in the SQLite database
6. **Duplicate Prevention**: System prevents marking the same student multiple times

## ⚙️ Configuration

### Model Settings
- **Confidence Threshold**: Default 0.8 (80%) - can be modified in `recognizer.py`
- **Recognition Interval**: 2 seconds between recognition attempts
- **Image Size**: 224x224 pixels (adjust based on your model requirements)

### Database Schema
```sql
-- Students table
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    register_number TEXT
);

-- Attendance table
CREATE TABLE attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    register_number TEXT NOT NULL,
    name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Present',
    timestamp DATETIME NOT NULL,
    session_id TEXT NOT NULL DEFAULT 'default'
);
```

## 🔧 Troubleshooting

### Common Issues

1. **Camera not working**
   - Check if camera is connected and not used by other applications
   - Try changing camera index in `recognizer.py` (cv2.VideoCapture(0) to cv2.VideoCapture(1))

2. **Model loading error**
   - Verify `keras_model.h5` file exists and is not corrupted
   - Check TensorFlow version compatibility

3. **Face not recognized**
   - Ensure good lighting conditions
   - Position face clearly in front of camera
   - Check if the person is in the labels.txt file

4. **Low recognition accuracy**
   - Improve lighting conditions
   - Ensure camera quality is good
   - Retrain model with more diverse data if needed

### Performance Optimization

- **For better performance**: Reduce image resolution in preprocessing
- **For better accuracy**: Increase confidence threshold
- **For faster processing**: Increase recognition interval

## 🛡️ Security Considerations

- The system stores attendance data locally in SQLite database
- No facial images are permanently stored
- Consider implementing user authentication for production use
- Regular database backups are recommended

## 📊 Features Overview

### Web Interface
- **Dashboard**: Real-time attendance statistics
- **Modern UI**: Responsive design with professional styling
- **Interactive Elements**: Buttons with loading states and feedback
- **Export Options**: CSV export and print functionality

### Recognition System
- **Real-time Processing**: Live camera feed with face detection
- **High Accuracy**: TensorFlow-based recognition with confidence scoring
- **Error Handling**: Graceful handling of unknown faces and system errors
- **Performance Optimized**: Efficient processing with minimal resource usage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the code comments for implementation details
3. Create an issue in the repository

## 🔮 Future Enhancements

- [ ] Multi-session support with session management
- [ ] Email notifications for attendance reports
- [ ] Integration with external databases
- [ ] Mobile app companion
- [ ] Advanced analytics and reporting
- [ ] Face mask detection capability
- [ ] Multiple camera support
- [ ] Cloud storage integration

---

**Note**: This system is designed for educational and small-scale institutional use. For large-scale deployment, consider additional security measures and performance optimizations.