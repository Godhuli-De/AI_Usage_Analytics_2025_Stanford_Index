#!/usr/bin/env python3
"""
Setup script for AI Usage Analytics Dashboard 2025
Automates the installation and setup process
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def print_header():
    """Print setup header."""
    print("=" * 60)
    print("🤖 AI Usage Analytics Dashboard 2025 - Setup")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible."""
    print("📋 Checking Python version...")
    if sys.version_info < (3, 7):
        print("❌ Error: Python 3.7 or higher is required.")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

def check_data_directory():
    """Check if the Stanford AI Index data directory exists."""
    print("\n📁 Checking for Stanford AI Index Report data...")
    data_dir = "PUBLIC DATA_ 2025 AI Index Report"
    
    if not os.path.exists(data_dir):
        print(f"❌ Error: Data directory '{data_dir}' not found.")
        print("   Please ensure you have the Stanford AI Index Report 2025 data")
        print("   in the correct directory structure.")
        return False
    
    # Check for some expected subdirectories
    expected_dirs = [
        "1. Research and Development",
        "4. Economy", 
        "8. Public Opinion"
    ]
    
    missing_dirs = []
    for dir_name in expected_dirs:
        if not os.path.exists(os.path.join(data_dir, dir_name)):
            missing_dirs.append(dir_name)
    
    if missing_dirs:
        print(f"⚠️  Warning: Some expected directories are missing:")
        for dir_name in missing_dirs:
            print(f"   - {dir_name}")
        print("   The setup will continue, but some features may not work.")
    else:
        print("✅ Data directory structure looks good")
    
    return True

def install_requirements():
    """Install required Python packages."""
    print("\n📦 Installing required packages...")
    
    try:
        # Check if requirements.txt exists
        if not os.path.exists("requirements.txt"):
            print("❌ Error: requirements.txt not found")
            return False
        
        # Install packages
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ All packages installed successfully")
            return True
        else:
            print("❌ Error installing packages:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Error during package installation: {str(e)}")
        return False

def process_data():
    """Run the data processing script."""
    print("\n🔄 Processing Stanford AI Index data...")
    print("   This may take a few minutes...")
    
    try:
        result = subprocess.run([
            sys.executable, "data_processor.py"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Data processing completed successfully")
            
            # Check if processed data was created
            if os.path.exists("processed_data"):
                files = os.listdir("processed_data")
                csv_files = [f for f in files if f.endswith('.csv')]
                print(f"   Created {len(csv_files)} processed data files")
                
                # Show summary if available
                summary_path = os.path.join("processed_data", "summary.json")
                if os.path.exists(summary_path):
                    with open(summary_path, 'r') as f:
                        summary = json.load(f)
                    print(f"   Total data points: {summary.get('total_rows', 'Unknown'):,}")
                    print(f"   Categories processed: {summary.get('total_categories', 'Unknown')}")
            
            return True
        else:
            print("❌ Error during data processing:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Error running data processor: {str(e)}")
        return False

def create_launch_script():
    """Create a launch script for easy dashboard startup."""
    print("\n📝 Creating launch script...")
    
    # Windows batch file
    if sys.platform == "win32":
        script_content = """@echo off
echo Starting AI Usage Analytics Dashboard...
streamlit run dashboard.py
pause
"""
        with open("launch_dashboard.bat", "w") as f:
            f.write(script_content)
        print("✅ Created launch_dashboard.bat")
    
    # Unix shell script
    else:
        script_content = """#!/bin/bash
echo "Starting AI Usage Analytics Dashboard..."
streamlit run dashboard.py
"""
        with open("launch_dashboard.sh", "w") as f:
            f.write(script_content)
        
        # Make executable
        os.chmod("launch_dashboard.sh", 0o755)
        print("✅ Created launch_dashboard.sh")

def print_completion_message():
    """Print setup completion message."""
    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("=" * 60)
    print()
    print("📋 Next steps:")
    print("   1. Run the dashboard:")
    print("      streamlit run dashboard.py")
    print()
    print("   2. Or use the launch script:")
    if sys.platform == "win32":
        print("      launch_dashboard.bat")
    else:
        print("      ./launch_dashboard.sh")
    print()
    print("   3. Open your browser to:")
    print("      http://localhost:8501")
    print()
    print("📊 Dashboard features:")
    print("   • Global AI adoption analysis")
    print("   • Time series trend analysis") 
    print("   • Interactive data exploration")
    print("   • Country and category filtering")
    print("   • Data export capabilities")
    print()
    print("📖 For more information, see README.md")
    print()

def main():
    """Main setup function."""
    print_header()
    
    # Run setup steps
    steps = [
        ("Checking Python version", check_python_version),
        ("Checking data directory", check_data_directory),
        ("Installing requirements", install_requirements),
        ("Processing data", process_data),
        ("Creating launch script", create_launch_script)
    ]
    
    for step_name, step_func in steps:
        if not step_func():
            print(f"\n❌ Setup failed at: {step_name}")
            print("   Please resolve the issue and run setup again.")
            sys.exit(1)
    
    print_completion_message()

if __name__ == "__main__":
    main()
