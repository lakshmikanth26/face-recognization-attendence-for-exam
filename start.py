#!/usr/bin/env python3
"""
Automated startup script for Face Recognition Attendance System
- Creates virtual environment if it doesn't exist
- Activates virtual environment
- Installs requirements
- Starts the application on port 5001
"""

import os
import sys
import subprocess
import platform
import argparse
from pathlib import Path

def run_command(command, description, check=True, capture_output=True):
    """Run a command and handle errors"""
    print(f"🔧 {description}...")
    try:
        if capture_output:
            result = subprocess.run(command, shell=True, check=check, 
                                  capture_output=True, text=True)
            if result.stdout:
                print(f"   {result.stdout.strip()}")
        else:
            result = subprocess.run(command, shell=True, check=check)
        
        if check:
            print(f"✅ {description} completed successfully")
        return result
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        if hasattr(e, 'stderr') and e.stderr:
            print(f"   Error: {e.stderr.strip()}")
        return None

def get_venv_paths():
    """Get virtual environment paths based on OS"""
    venv_dir = Path("venv")
    
    if platform.system() == "Windows":
        python_exe = venv_dir / "Scripts" / "python.exe"
        pip_exe = venv_dir / "Scripts" / "pip.exe"
        activate_script = venv_dir / "Scripts" / "activate.bat"
    else:
        python_exe = venv_dir / "bin" / "python"
        pip_exe = venv_dir / "bin" / "pip"
        activate_script = venv_dir / "bin" / "activate"
    
    return venv_dir, python_exe, pip_exe, activate_script

def check_python_version():
    """Check if Python version is compatible"""
    print("🔍 Checking Python version...")
    version = sys.version_info
    
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible")
        print("   Required: Python 3.8 or higher")
        return False

def create_virtual_environment():
    """Create virtual environment if it doesn't exist"""
    venv_dir, python_exe, pip_exe, activate_script = get_venv_paths()
    
    if venv_dir.exists():
        print("✅ Virtual environment already exists")
        return True
    
    print("🔧 Creating virtual environment...")
    result = run_command(f"{sys.executable} -m venv venv", 
                        "Creating virtual environment")
    
    if result is None:
        return False
    
    print("✅ Virtual environment created successfully")
    return True

def install_requirements():
    """Install requirements in virtual environment"""
    venv_dir, python_exe, pip_exe, activate_script = get_venv_paths()
    
    if not python_exe.exists():
        print("❌ Virtual environment Python not found")
        return False
    
    # Upgrade pip first
    result = run_command(f'"{python_exe}" -m pip install --upgrade pip', 
                        "Upgrading pip in virtual environment")
    if result is None:
        return False
    
    # Install requirements
    if not Path("requirements.txt").exists():
        print("❌ requirements.txt not found")
        return False
    
    result = run_command(f'"{python_exe}" -m pip install -r requirements.txt', 
                        "Installing requirements in virtual environment")
    if result is None:
        return False
    
    return True

def verify_installation():
    """Verify that packages are installed in virtual environment"""
    venv_dir, python_exe, pip_exe, activate_script = get_venv_paths()
    
    print("🔍 Verifying installation in virtual environment...")
    
    # Map pip package names to import names
    packages_to_check = {
        'flask': 'flask',
        'opencv-python': 'cv2',
        'tensorflow': 'tensorflow',
        'numpy': 'numpy'
    }
    
    for package_name, import_name in packages_to_check.items():
        result = run_command(f'"{python_exe}" -c "import {import_name}; print(\'{package_name} - OK\')"', 
                           f"Checking {package_name}", check=False)
        if result is None or result.returncode != 0:
            print(f"❌ {package_name} verification failed")
            return False
    
    print("✅ All packages verified successfully")
    return True

def check_required_files():
    """Check if all required files exist"""
    print("🔍 Checking required files...")
    
    required_files = [
        'app.py',
        'recognizer.py',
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
        print(f"❌ Missing required files: {missing_files}")
        return False
    
    print("✅ All required files present")
    return True

def start_application(test_mode=None):
    """Start the Flask application using virtual environment Python"""
    venv_dir, python_exe, pip_exe, activate_script = get_venv_paths()
    
    print("🚀 Starting Face Recognition Attendance System...")
    if test_mode:
        print(f"🧪 Test Mode: {test_mode}")
    print("📱 Application will be available at: http://localhost:5001")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 50)
    
    # Set environment variables for Flask
    env = os.environ.copy()
    env['FLASK_APP'] = 'app.py'
    env['FLASK_ENV'] = 'development'
    env['FLASK_PORT'] = '5001'  # Set port to 5001
    
    # Set test mode if specified
    if test_mode:
        env['TEST_MODE'] = test_mode
    
    try:
        # Run the application directly with the virtual environment Python
        subprocess.run([str(python_exe), 'app.py'], env=env)
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")

def main():
    """Main startup function"""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Face Recognition Attendance System')
    parser.add_argument('--test-success', action='store_true', 
                       help='Run in test mode with simulated successful recognitions')
    parser.add_argument('--test-fail', action='store_true',
                       help='Run in test mode with simulated failed recognitions')
    parser.add_argument('--test-mixed', action='store_true',
                       help='Run in test mode with mixed success/fail scenarios')
    
    args = parser.parse_args()
    
    # Determine test mode
    test_mode = None
    if args.test_success:
        test_mode = 'success'
    elif args.test_fail:
        test_mode = 'fail'
    elif args.test_mixed:
        test_mode = 'mixed'
    
    print("🚀 Face Recognition Attendance System - Auto Setup & Start")
    print("=" * 60)
    
    if test_mode:
        print(f"🧪 Running in TEST MODE: {test_mode}")
        print("   This will simulate face recognition without requiring trained faces")
        print("-" * 60)
    
    # Check Python version
    if not check_python_version():
        return 1
    
    # Check required files
    if not check_required_files():
        return 1
    
    # Create virtual environment
    if not create_virtual_environment():
        print("❌ Failed to create virtual environment")
        return 1
    
    # Install requirements
    if not install_requirements():
        print("❌ Failed to install requirements")
        return 1
    
    # Verify installation
    if not verify_installation():
        print("❌ Installation verification failed")
        return 1
    
    print("\n🎉 Setup completed successfully!")
    print("🚀 Starting application...")
    
    # Start the application with test mode
    start_application(test_mode)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
