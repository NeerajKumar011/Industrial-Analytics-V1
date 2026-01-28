import webview
import time
import subprocess
import sys
import os

def start_logic():
    # 1. Give the servers a few seconds to boot up
    print("🖥️ Initializing Desktop Window...")
    time.sleep(5) 
    
    # 2. Open the React Dev server URL in a native desktop window
    # Once you build for production, this would point to an index.html file
    webview.create_window(
        'Industrial Analytics Suite V1', 
        'http://localhost:5173',
        width=1200,
        height=800,
        resizable=True,
        confirm_close=True
    )
    webview.start()

if __name__ == "__main__":
    start_logic()