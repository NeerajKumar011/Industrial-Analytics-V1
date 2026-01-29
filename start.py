import subprocess
import sys
import os
import time

def run():
    print("🚀 FOSSEE Hybrid Industrial Suite: Launching...")
    ROOT_DIR = os.path.abspath(os.getcwd())
    BACKEND_DIR = os.path.join(ROOT_DIR, 'backend')
    FRONTEND_DIR = os.path.join(ROOT_DIR, 'frontend-web')
    MANAGE_PY = os.path.join(BACKEND_DIR, 'manage.py')

    # 1. Environment & Database Prep
    print("--- [1/4] Preparing Backend & Database ---")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", os.path.join(BACKEND_DIR, "requirements.txt")])
    
    # Run migrations
    subprocess.run([sys.executable, MANAGE_PY, "makemigrations", "api"], cwd=BACKEND_DIR)
    subprocess.run([sys.executable, MANAGE_PY, "migrate"], cwd=BACKEND_DIR)
    
    # RUTHLESS FIX: Force Superuser existence and ownership
    print("🔑 Configuring Evaluator Credentials & Data Ownership...")
    setup_logic = (
        "from django.contrib.auth.models import User; "
        "from api.models import EquipmentDataset; "
        "u, created = User.objects.get_or_create(username='FOSSEE_Evaluator'); "
        "u.set_password('ScreeningPass2026'); "
        "u.is_superuser = True; "
        "u.is_staff = True; "
        "u.save(); "
        "EquipmentDataset.objects.all().update(user=u); " # Ensures all demo data is visible
        "print('✅ Evaluator Synced.')"
    )
    subprocess.run([sys.executable, MANAGE_PY, "shell", "-c", setup_logic], cwd=BACKEND_DIR)

    # 2. UI Dependency Check
    print("--- [2/4] Checking UI Dependencies ---")
    if not os.path.exists(os.path.join(FRONTEND_DIR, 'node_modules')):
        print("📦 node_modules missing. Installing...")
        subprocess.run("npm install", cwd=FRONTEND_DIR, shell=True)

    # 3. Ignition: Launch Background Servers
    print("--- [3/4] Ignition: Starting Engines ---")
    # stdout=subprocess.DEVNULL keeps the terminal clean for your video recording
    backend_proc = subprocess.Popen(
        [sys.executable, MANAGE_PY, "runserver", "--noreload"], 
        cwd=BACKEND_DIR, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT
    )
    
    frontend_proc = subprocess.Popen(
        "npm run dev", 
        cwd=FRONTEND_DIR, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT
    )

    # 4. Desktop Wrapper
    print("--- [4/4] Launching Standalone Desktop App ---")
    print("⏳ Waiting 7 seconds for server warm-up...")
    time.sleep(7)
    
    try:
        import webview
        window = webview.create_window(
            'Industrial Analytics Suite - Desktop Edition', 
            'http://localhost:5173',
            width=1280, height=850,
            background_color='#020617'
        )
        
        def on_closed():
            print("\n🛑 Shutting down background servers...")
            backend_proc.terminate()
            if os.name == 'nt':
                # Force kill Node/Vite on Windows
                subprocess.run(f"taskkill /F /T /PID {frontend_proc.pid}", shell=True, capture_output=True)
            else:
                frontend_proc.terminate()
            os._exit(0)

        window.events.closed += on_closed
        print("✨ SYSTEM ONLINE. You are ready to record.")
        webview.start()

    except Exception as e:
        print(f"❌ Launcher Error: {e}")
        backend_proc.kill()
        if os.name == 'nt':
            subprocess.run(f"taskkill /F /T /PID {frontend_proc.pid}", shell=True, capture_output=True)
        else:
            frontend_proc.kill()

if __name__ == "__main__":
    run()