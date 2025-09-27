# Quick Start Guide

## 🚀 One-Command Setup & Start

The easiest way to get started is using the automated start script:

```bash
python3 start.py
```

This script will automatically:
1. ✅ Check Python version compatibility
2. 🔧 Create a virtual environment (`venv/`) if it doesn't exist
3. 📦 Install all required dependencies
4. ✅ Verify installation
5. 🚀 Start the application on **port 5001**

## 🧪 Test Modes (No Trained Faces Required!)

Perfect for testing without trained face models:

### Test Success Mode
```bash
python3 start.py --test-success
```
- ✅ Always recognizes faces successfully
- 🎯 Randomly selects students from labels.txt
- 📊 High confidence scores (85-98%)
- ✨ Great for testing attendance marking

### Test Fail Mode
```bash
python3 start.py --test-fail
```
- ❌ Always fails to recognize faces
- 🔍 Low confidence scores (30-70%)
- 🚫 Shows "Unregistered Student" messages
- 📝 Perfect for testing error handling

### Test Mixed Mode
```bash
python3 start.py --test-mixed
```
- 🎲 Random mix of success and failure
- 📈 2/3 attempts succeed, 1/3 fail
- 🔄 Realistic testing scenario
- 🎯 Best for comprehensive testing

### Interactive Test Demo
```bash
python3 test_modes.py
```
- 🎮 Interactive demo of all test modes
- 📋 Step-by-step testing guide
- 🔄 Easy switching between modes

## 🌐 Access the Application

Once started, open your browser and go to:
**http://localhost:5001**

## 🛠️ Alternative Methods

### Method 1: Shell Script (Unix/Linux/Mac)
```bash
./start.sh
```

### Method 2: Manual Setup
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start application
python app.py
```

### Method 3: Using run.py (if dependencies already installed)
```bash
python run.py
```

## 📱 Using the Application

1. **Start Attendance**: Click "Start Recognition" to begin face detection
   - 📹 **Live Video Feed**: Camera feed appears directly in the web browser
   - 🎯 **Real-time Recognition**: Face detection with live overlays
   - 🔍 **Verification Required**: Manual approval before marking attendance
   
2. **Single Student Mode**:
   - 🎯 **One Student Per Session**: Camera identifies only one student then stops
   - 👤 **Face Detection**: System detects and recognizes faces
   - 📋 **Verification Modal**: Pop-up shows student details for confirmation
   - ✅ **Examiner Approval**: Click "Approve" to mark attendance and complete session
   - ❌ **Retry Option**: Click "Reject & Retry" if incorrect identification
   - 📊 **Student Info Display**: Shows name, register number, confidence, and timestamp

3. **Session Management**:
   - ✅ **Auto-Stop**: Camera stops after successful identification
   - 🔄 **Next Student**: Click "Next Student" to start new session
   - 🛑 **Finish Session**: Click "Finish Session" to stop completely
   - 📱 **Session Complete Modal**: Clear options after each student

3. **Video Controls**:
   - 🔍 **Fullscreen**: Click fullscreen button for better visibility
   - ⏹️ **Stop**: Stop video feed and recognition
   - 📊 **Live Stats**: See present count updating in real-time

4. **View List**: See all students and their attendance status
5. **Export Data**: Download CSV reports or print attendance
6. **Reset Session**: Clear attendance for new exam session

## 🔧 Troubleshooting

- **Camera issues**: Ensure no other applications are using the camera
- **Port conflicts**: The app uses port 5001 by default
- **Dependencies**: Run `python start.py` to auto-install everything

## ⏹️ Stopping the Application

Press `Ctrl+C` in the terminal to stop the server.



# Test successful recognition
python3 start.py --test-success

# Test failed recognition  
python3 start.py --test-fail

# Test mixed scenarios
python3 start.py --test-mixed

# Interactive demo
python3 test_modes.py

# Normal mode (requires trained faces)
python3 start.py