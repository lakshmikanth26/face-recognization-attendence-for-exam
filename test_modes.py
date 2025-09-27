#!/usr/bin/env python3
"""
Test script to demonstrate different test modes
"""

import subprocess
import sys
import time

def run_test_mode(mode, description):
    """Run a specific test mode"""
    print(f"\n🧪 Testing: {description}")
    print("=" * 50)
    print(f"Command: python3 start.py --test-{mode}")
    print("This will start the application in test mode.")
    print("Open http://localhost:5001 to see the simulated recognition.")
    print("Press Ctrl+C to stop and try the next test mode.")
    print("-" * 50)
    
    try:
        subprocess.run([sys.executable, 'start.py', f'--test-{mode}'])
    except KeyboardInterrupt:
        print(f"\n✅ {description} test stopped")
        return True
    except Exception as e:
        print(f"\n❌ Error running {mode} test: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Face Recognition Test Modes Demo")
    print("=" * 60)
    print("This script will demonstrate the different test modes available.")
    print("Each mode simulates different face recognition scenarios.")
    print("\nAvailable test modes:")
    print("1. --test-success  : Always successful recognition")
    print("2. --test-fail     : Always failed recognition (low confidence)")
    print("3. --test-mixed    : Mix of success and failure")
    print("\n" + "=" * 60)
    
    tests = [
        ('success', 'Always Successful Recognition'),
        ('fail', 'Always Failed Recognition'),
        ('mixed', 'Mixed Success/Failure Recognition')
    ]
    
    for mode, description in tests:
        response = input(f"\n🤔 Run {description} test? (y/n/q): ").lower().strip()
        
        if response == 'q':
            print("👋 Exiting test demo")
            break
        elif response == 'y':
            run_test_mode(mode, description)
        else:
            print(f"⏭️  Skipping {description} test")
    
    print("\n🎉 Test demo completed!")
    print("\nTo run individual tests manually:")
    print("  python3 start.py --test-success")
    print("  python3 start.py --test-fail")
    print("  python3 start.py --test-mixed")
    print("  python3 start.py  # Normal mode (requires trained faces)")

if __name__ == "__main__":
    main()
