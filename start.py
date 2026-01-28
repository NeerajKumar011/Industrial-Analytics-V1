import subprocess
import sys
import os
import time

def run():
    print("🚀 FOSSEE Industrial Suite: Automated Startup")
    
    # 1. Install Backend Deps
    print("--- Installing Backend Requirements ---")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"])

    # 2. Setup Database & Evaluator Account
    print("--- Initializing Database ---")
    manage = os.path.join('backend', 'manage.py')
    subprocess.run([sys.executable, manage, "makemigrations"])
    subprocess.run([sys.executable, manage, "migrate"])
    
    setup_user = "from django.contrib.auth.models import User; User.objects.create_superuser('FOSSEE_Evaluator', '', 'ScreeningPass2026') if not User.objects.filter(username='FOSSEE_Evaluator').exists() else None"
    subprocess.run([sys.executable, manage, "shell", "-c", setup_user])

    # 3. Install Frontend Deps
    print("--- Installing Frontend Dependencies (NPM) ---")
    # This assumes they have Node.js installed
    os.chdir('frontend-web')
    subprocess.run(["npm", "install"], shell=True)
    
    # 4. Launch Everything
    print("🔥 LAUNCHING SERVERS...")
    subprocess.Popen([sys.executable, "../backend/manage.py", "runserver"])
    subprocess.run(["npm", "run", "dev"], shell=True)

if __name__ == "__main__":
    run()