"""
Setup script: Copies ML files to backend, deletes old root-level files, then runs the app.
Run this from the project root: python setup_and_run.py
"""
import shutil
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

def copy_ml_files():
    """Copy ML model files to backend/ml_model/"""
    src = os.path.join(ROOT, 'ml_model')
    dst = os.path.join(ROOT, 'backend', 'ml_model')
    os.makedirs(dst, exist_ok=True)
    
    for f in ['model.pkl', 'scaler.pkl', 'iot_data.csv']:
        s = os.path.join(src, f)
        d = os.path.join(dst, f)
        if os.path.exists(s):
            shutil.copy2(s, d)
            print(f"  ✓ Copied {f}")
        else:
            print(f"  ⚠ {f} not found in source")

def copy_logs():
    """Copy logs to backend/logs/"""
    src = os.path.join(ROOT, 'logs')
    dst = os.path.join(ROOT, 'backend', 'logs')
    os.makedirs(dst, exist_ok=True)
    
    if os.path.exists(src):
        for f in os.listdir(src):
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
        print(f"  ✓ Copied {len(os.listdir(src))} log files")

def delete_old_files():
    """Delete old root-level files and folders"""
    # Files to delete
    files_to_delete = [
        'app.py', 'config.py', 'configure_aws.py', 
        'requirements.txt', '.env', 'alarm-log.txt.txt',
        'CLEANUP_INSTRUCTIONS.txt'
    ]
    
    for f in files_to_delete:
        path = os.path.join(ROOT, f)
        if os.path.exists(path):
            os.remove(path)
            print(f"  ✓ Deleted {f}")
    
    # Folders to delete
    folders_to_delete = ['templates', 'static', '__pycache__', 'ml_model', 'logs']
    
    for d in folders_to_delete:
        path = os.path.join(ROOT, d)
        if os.path.exists(path):
            shutil.rmtree(path)
            print(f"  ✓ Deleted {d}/")

def run_app():
    """Start the Flask app from backend/"""
    backend_dir = os.path.join(ROOT, 'backend')
    os.chdir(backend_dir)
    print(f"\n🚀 Starting app from {backend_dir}...")
    os.system(f'"{sys.executable}" app.py')

if __name__ == '__main__':
    print("=" * 50)
    print("Smart Alarm IoT - Project Restructure Setup")
    print("=" * 50)
    
    print("\n📦 Step 1: Copying ML model files...")
    copy_ml_files()
    
    print("\n📋 Step 2: Copying log files...")
    copy_logs()
    
    print("\n🗑️  Step 3: Deleting old root-level files...")
    delete_old_files()
    
    # Delete this setup script itself
    setup_script = os.path.join(ROOT, 'setup_and_run.py')
    
    print("\n✅ Restructure complete!")
    print("\nNew structure:")
    print("  backend/  - Python Flask server + ML model")
    print("  frontend/ - HTML, CSS, JavaScript")
    
    print("\n" + "=" * 50)
    run_app()
