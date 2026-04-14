#!/usr/bin/env python3
"""
Clean startup script for Adaptive IDS

This script:
1. Clears Streamlit cache
2. Removes old model files
3. Handles imports gracefully
4. Starts the Streamlit app

Usage:
    python startup.py              # Start dashboard
    python startup.py --api        # Start API
    python startup.py --demo       # Run demo
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def clear_streamlit_cache():
    """Clear Streamlit cache"""
    cache_dir = Path.home() / ".streamlit" / "cache"
    if cache_dir.exists():
        try:
            shutil.rmtree(cache_dir)
            print("✅ Streamlit cache cleared")
        except Exception as e:
            print(f"⚠️  Could not clear Streamlit cache: {e}")

def remove_old_models():
    """Remove old model files"""
    for model_file in ["ids_model.pkl", "ids_model.pkl.backup"]:
        if os.path.exists(model_file):
            try:
                os.remove(model_file)
                print(f"✅ Removed {model_file}")
            except Exception as e:
                print(f"⚠️  Could not remove {model_file}: {e}")

def check_dependencies():
    """Check if required packages are installed"""
    required = ["streamlit", "pandas", "numpy", "scikit-learn", "plotly"]
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print(f"\nInstalling: pip install -r requirements.txt")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Packages installed\n")

def start_dashboard():
    """Start Streamlit dashboard"""
    print("\n🚀 Starting Adaptive IDS Dashboard...")
    print("📱 Dashboard will open at: http://localhost:8501\n")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])

def start_api():
    """Start Flask API"""
    try:
        import flask
    except ImportError:
        print("Flask not installed. Installing dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    print("\n🚀 Starting API Server...")
    print("🔌 API will be available at: http://localhost:5000\n")
    subprocess.run([sys.executable, "api_server.py"])

def run_demo():
    """Run demo script"""
    try:
        import requests
    except ImportError:
        print("Installing dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    print("\n🚀 Running Demo...\n")
    subprocess.run([sys.executable, "demo.py"])

def show_help():
    """Show help message"""
    print("""
╔════════════════════════════════════════════════════════════╗
║         Adaptive IDS - Startup Helper                      ║
╚════════════════════════════════════════════════════════════╝

Usage: python startup.py [OPTION]

Options:
    (no args)       Start Streamlit Dashboard (default)
    --api           Start Flask API Server
    --demo          Run comprehensive demo
    --help, -h      Show this help message

Examples:
    python startup.py              # Dashboard
    python startup.py --api        # API Server
    python startup.py --demo       # Run tests

What it does:
    ✅ Clears Streamlit cache
    ✅ Removes old model files
    ✅ Checks dependencies
    ✅ Starts selected service

📱 Dashboard:  http://localhost:8501
🔌 API:        http://localhost:5000
    """)

def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("  🛡️  Adaptive Intrusion Detection System - Startup")
    print("="*60 + "\n")
    
    # Parse arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg in ["-h", "--help"]:
            show_help()
            return 0
    
    # Clean up
    print("🧹 Cleaning up old data...\n")
    clear_streamlit_cache()
    remove_old_models()
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    check_dependencies()
    
    # Start service
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg == "--api":
            start_api()
        elif arg == "--demo":
            run_demo()
        else:
            show_help()
            return 1
    else:
        start_dashboard()
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⏹️  Shutdown signal received. Goodbye! 👋\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTry running with --help for more info")
        sys.exit(1)
