#!/usr/bin/env python3
"""
Setup script for Revit LLM UI
Provides easy installation and configuration
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def check_prerequisites():
    """Check if required software is installed"""
    print("🔍 Checking prerequisites...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        return False
    print(f"✅ Python {sys.version.split()[0]} found")
    
    # Check Node.js
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Node.js {result.stdout.strip()} found")
        else:
            print("❌ Node.js not found. Please install Node.js 16+")
            return False
    except FileNotFoundError:
        print("❌ Node.js not found. Please install Node.js 16+")
        return False
    
    # Check npm
    try:
        result = subprocess.run(["npm", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ npm {result.stdout.strip()} found")
        else:
            print("❌ npm not found")
            return False
    except FileNotFoundError:
        print("❌ npm not found")
        return False
    
    return True

def install_python_dependencies():
    """Install Python dependencies"""
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        return False
    return True

def install_node_dependencies():
    """Install Node.js dependencies"""
    if not run_command("npm install", "Installing Node.js dependencies"):
        return False
    return True

def setup_environment():
    """Set up environment file"""
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    if env_example.exists():
        shutil.copy(env_example, env_file)
        print("✅ Created .env file from template")
        print("⚠️  Please edit .env file and add your API keys")
        return True
    else:
        print("❌ .env.example not found")
        return False

def build_frontend():
    """Build the frontend for production"""
    return run_command("npm run build", "Building frontend")

def check_revit_integration():
    """Check for Revit and pyRevit"""
    print("🔍 Checking Revit integration...")
    
    # Common Revit paths
    revit_paths = [
        r"C:\Program Files\Autodesk\Revit 2024",
        r"C:\Program Files\Autodesk\Revit 2023",
        r"C:\Program Files\Autodesk\Revit 2022",
        r"C:\Program Files\Autodesk\Revit 2021"
    ]
    
    revit_found = False
    for path in revit_paths:
        if os.path.exists(path):
            print(f"✅ Found Revit at: {path}")
            revit_found = True
            break
    
    if not revit_found:
        print("⚠️  Revit not found in standard locations")
        print("   Please ensure Revit is installed for full functionality")
    
    # Check for pyRevit (this is a basic check)
    pyrevit_paths = [
        os.path.expanduser("~\\AppData\\Roaming\\pyRevit"),
        r"C:\Program Files\pyRevit"
    ]
    
    pyrevit_found = False
    for path in pyrevit_paths:
        if os.path.exists(path):
            print(f"✅ Found pyRevit at: {path}")
            pyrevit_found = True
            break
    
    if not pyrevit_found:
        print("⚠️  pyRevit not found")
        print("   Please install pyRevit from https://pyrevit.com for Revit integration")
    
    return True

def create_run_scripts():
    """Create convenient run scripts"""
    
    # Windows batch script
    batch_script = """@echo off
echo Starting Revit LLM Assistant...
echo.

echo Starting backend...
start "Backend" cmd /k "python backend/main.py"

timeout /t 3 /nobreak > nul

echo Starting frontend...
start "Frontend" cmd /k "npm run dev"

echo.
echo Both services are starting...
echo Frontend: http://localhost:5173
echo Backend: http://localhost:8000
pause
"""
    
    with open("start.bat", "w") as f:
        f.write(batch_script)
    
    # Unix shell script
    shell_script = """#!/bin/bash
echo "Starting Revit LLM Assistant..."
echo

echo "Starting backend..."
python backend/main.py &
BACKEND_PID=$!

sleep 3

echo "Starting frontend..."
npm run dev &
FRONTEND_PID=$!

echo
echo "Both services are starting..."
echo "Frontend: http://localhost:5173"
echo "Backend: http://localhost:8000"
echo
echo "Press Ctrl+C to stop both services"

# Function to handle shutdown
cleanup() {
    echo "Shutting down services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Wait for processes
wait
"""
    
    with open("start.sh", "w") as f:
        f.write(shell_script)
    
    # Make shell script executable
    if os.name != 'nt':
        os.chmod("start.sh", 0o755)
    
    print("✅ Created run scripts (start.bat / start.sh)")

def main():
    """Main setup function"""
    print("🚀 Revit LLM UI Setup")
    print("=" * 50)
    
    # Check prerequisites
    if not check_prerequisites():
        print("\n❌ Prerequisites check failed. Please install required software.")
        return False
    
    # Install dependencies
    print("\n📦 Installing dependencies...")
    if not install_python_dependencies():
        return False
    
    if not install_node_dependencies():
        return False
    
    # Setup environment
    print("\n⚙️ Setting up environment...")
    if not setup_environment():
        return False
    
    # Check Revit integration
    check_revit_integration()
    
    # Create run scripts
    print("\n📝 Creating run scripts...")
    create_run_scripts()
    
    # Build frontend for production (optional)
    if "--build" in sys.argv:
        print("\n🏗️ Building frontend...")
        if not build_frontend():
            print("⚠️  Frontend build failed, but setup can continue")
    
    print("\n" + "=" * 50)
    print("🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Edit .env file and add your API keys")
    print("2. Ensure Revit is running with pyRevit installed")
    print("3. Run the application:")
    
    if os.name == 'nt':
        print("   - Windows: Double-click start.bat")
    else:
        print("   - Unix/macOS: ./start.sh")
    
    print("   - Or manually:")
    print("     python backend/main.py")
    print("     npm run dev")
    print("\n4. Open http://localhost:5173 in your browser")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error during setup: {e}")
        sys.exit(1)