import subprocess
import sys
import os
import time
import signal

def run():
    print("🚀 FOSSEE Hybrid Suite: Launching...")
    ROOT_DIR = os.path.abspath(os.getcwd())
    BACKEND_DIR = os.path.join(ROOT_DIR, 'backend')
    FRONTEND_DIR = os.path.join(ROOT_DIR, 'frontend-web')
    MANAGE_PY = os.path.join(BACKEND_DIR, 'manage.py')

    # 1. Environment Prep
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", os.path.join(BACKEND_DIR, "requirements.txt")])
    subprocess.run([sys.executable, MANAGE_PY, "migrate"], cwd=BACKEND_DIR)

    # 2. Launch Backend (Capture Process)
    print("📡 Starting Backend Engine...")
    backend_proc = subprocess.Popen(
        [sys.executable, MANAGE_PY, "runserver", "--noreload"], 
        cwd=BACKEND_DIR
    )

    # 3. Launch Frontend (Capture Process)
    print("🎨 Starting UI Engine...")
    frontend_proc = subprocess.Popen(
        "npm run dev", 
        cwd=FRONTEND_DIR, 
        shell=True
    )

    # 4. Launch Desktop Window
    time.sleep(7)
    try:
        import webview
        window = webview.create_window(
            'Industrial Analytics Suite', 
            'http://localhost:5173',
            width=1280, height=850
        )
        
        # This function runs when the window is closed
        def on_closed():
            print("🛑 Shutting down servers...")
            backend_proc.terminate()
            # On Windows, we often need taskkill for node/npm
            if os.name == 'nt':
                subprocess.run("taskkill /F /T /PID %i" % frontend_proc.pid, shell=True)
            else:
                frontend_proc.terminate()
            os._exit(0)

        window.events.closed += on_closed
        webview.start()

    except Exception as e:
        print(f"Launcher Error: {e}")
        backend_proc.kill()
        frontend_proc.kill()

if __name__ == "__main__":
    run()