import sys
import requests
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QFileDialog, QLabel

class MasterDesktopClient(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IndustrialAnalytics | Engineering Client")
        self.setGeometry(100, 100, 800, 600)
        
        # Central Layout
        self.layout = QVBoxLayout()
        self.status_label = QLabel("Ready to analyze local telemetry.")
        self.btn = QPushButton("📂 Upload Sensor CSV")
        self.btn.clicked.connect(self.process_data)
        
        # Matplotlib Figure
        self.figure = plt.figure(figsize=(10, 5))
        self.canvas = FigureCanvas(self.figure)
        
        self.layout.addWidget(self.status_label)
        self.layout.addWidget(self.btn)
        self.layout.addWidget(self.canvas)
        
        container = QWidget()
        container.setLayout(self.layout)
        self.setCentralWidget(container)

    def process_data(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Industrial Data", "", "CSV Files (*.csv)")
        if file_path:
            self.status_label.setText(f"Processing: {file_path}")
            
            # 1. Sync with Unified Backend (CyberFlow logic)
            with open(file_path, 'rb') as f:
                files = {'file': f}
                auth = ('FOSSEE_Evaluator', 'ScreeningPass2026')
                try:
                    r = requests.post('http://127.0.0.1:8000/api/upload/', files=files, auth=auth)
                    if r.status_code == 201:
                        self.status_label.setText("✅ Synchronized with Cloud. Updating Local Visuals...")
                        self.plot_preview(file_path)
                except Exception as e:
                    self.status_label.setText(f"❌ Connection Error: {str(e)}")

    def plot_preview(self, path):
        import pandas as pd
        df = pd.read_csv(path)
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        df.plot(kind='line', x='Equipment Name', y='Pressure', ax=ax, marker='o', color='#3b82f6')
        ax.set_title("Real-Time Pressure Analytics")
        self.canvas.draw()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MasterDesktopClient()
    window.show()
    sys.exit(app.exec_())