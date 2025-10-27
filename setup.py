#!/usr/bin/env python3
"""
Setup script for Tobacco Pricing Analysis Chatbot
Helps users quickly install and configure the system.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version check passed: {sys.version}")
    return True


def check_node_installed():
    """Check if Node.js is installed."""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Node.js found: {result.stdout.strip()}")
            return True
        else:
            print("❌ Node.js not found")
            return False
    except FileNotFoundError:
        print("❌ Node.js not found")
        return False


def install_python_dependencies():
    """Install Python dependencies."""
    print("📦 Installing Python dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Python dependencies: {e}")
        return False
    except FileNotFoundError:
        print("❌ requirements.txt file not found")
        return False


def install_context7():
    """Install Context7 MCP server."""
    print("🔄 Installing Context7 MCP server...")
    try:
        subprocess.run(['npx', '-y', '@upstash/context7-mcp'], check=True)
        print("✅ Context7 MCP server installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"⚠️ Context7 installation failed: {e}")
        print("You can continue without Context7, but some features may be limited")
        return False
    except FileNotFoundError:
        print("⚠️ npx not found. Install Node.js to use Context7 features")
        return False


def create_env_file():
    """Create environment configuration file."""
    env_file = Path("config.env")
    
    if env_file.exists():
        print("📄 config.env already exists")
        return True
    
    print("📝 Creating config.env file...")
    
    # Get OpenAI API key from user
    api_key = input("Enter your OpenAI API key (or press Enter to skip): ").strip()
    if not api_key:
        api_key = "your_openai_api_key_here"
        print("⚠️ OpenAI API key not provided. Please edit config.env manually.")
    
    env_content = f"""# OpenAI Configuration
OPENAI_API_KEY={api_key}

# Context7 Configuration (optional)
CONTEXT7_API_URL=https://mcp.context7.com/mcp

# Application Configuration
APP_TITLE=Tobacco Pricing Analysis Chatbot
APP_DESCRIPTION=Interactive chatbot for tobacco pricing data analysis using CrewAI agents
"""
    
    try:
        with open(env_file, 'w') as f:
            f.write(env_content)
        print("✅ config.env file created")
        return True
    except Exception as e:
        print(f"❌ Failed to create config.env: {e}")
        return False


def check_csv_file():
    """Check if the required CSV file exists."""
    csv_file = Path("Formatted_Crop_Data.csv")
    
    if csv_file.exists():
        print("✅ Formatted_Crop_Data.csv found")
        return True
    else:
        print("❌ Formatted_Crop_Data.csv not found")
        print("Please ensure the CSV file is in the project root directory")
        return False


def create_startup_script():
    """Create a startup script for easy launching."""
    if os.name == 'nt':  # Windows
        script_content = """@echo off
echo Starting Tobacco Pricing Analysis Chatbot...
streamlit run main_app.py
pause
"""
        script_name = "start_app.bat"
    else:  # Unix/Linux/macOS
        script_content = """#!/bin/bash
echo "Starting Tobacco Pricing Analysis Chatbot..."
streamlit run main_app.py
"""
        script_name = "start_app.sh"
    
    try:
        with open(script_name, 'w') as f:
            f.write(script_content)
        
        if os.name != 'nt':
            os.chmod(script_name, 0o755)  # Make executable on Unix systems
        
        print(f"✅ Startup script created: {script_name}")
        return True
    except Exception as e:
        print(f"❌ Failed to create startup script: {e}")
        return False


def run_system_check():
    """Run a quick system check."""
    print("🔍 Running system check...")
    
    checks = [
        ("Python version", check_python_version()),
        ("CSV data file", check_csv_file()),
        ("Node.js (for Context7)", check_node_installed()),
    ]
    
    all_passed = all(result for _, result in checks)
    
    print("\n📊 System Check Results:")
    for check_name, result in checks:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {check_name}: {status}")
    
    return all_passed


def main():
    """Main setup function."""
    print("🚀 Tobacco Pricing Analysis Chatbot Setup")
    print("=" * 50)
    
    # Check if we're in the correct directory
    if not Path("main_app.py").exists():
        print("❌ main_app.py not found. Please run this script from the project root directory.")
        return False
    
    success_steps = []
    
    # Step 1: System check
    print("\n1️⃣ Running system check...")
    if run_system_check():
        success_steps.append("System check")
    
    # Step 2: Install Python dependencies
    print("\n2️⃣ Installing Python dependencies...")
    if install_python_dependencies():
        success_steps.append("Python dependencies")
    
    # Step 3: Install Context7 (optional)
    print("\n3️⃣ Installing Context7...")
    if install_context7():
        success_steps.append("Context7 integration")
    
    # Step 4: Create environment file
    print("\n4️⃣ Setting up configuration...")
    if create_env_file():
        success_steps.append("Environment configuration")
    
    # Step 5: Create startup script
    print("\n5️⃣ Creating startup script...")
    if create_startup_script():
        success_steps.append("Startup script")
    
    # Final summary
    print("\n" + "=" * 50)
    print("🏁 Setup Complete!")
    print(f"✅ Completed steps: {len(success_steps)}/5")
    
    if len(success_steps) >= 3:
        print("\n🎉 Your system is ready to use!")
        print("\nTo start the application:")
        print("  Option 1: Run 'streamlit run main_app.py'")
        if os.name == 'nt':
            print("  Option 2: Double-click 'start_app.bat'")
        else:
            print("  Option 2: Run './start_app.sh'")
        
        print("\n📖 Don't forget to:")
        print("  1. Add your OpenAI API key to config.env")
        print("  2. Ensure Formatted_Crop_Data.csv is in the root directory")
        print("  3. Visit http://localhost:8501 once the app starts")
        
    else:
        print("\n⚠️ Setup incomplete. Please resolve the issues above and run setup again.")
    
    return len(success_steps) >= 3


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed with error: {e}")
        sys.exit(1) 