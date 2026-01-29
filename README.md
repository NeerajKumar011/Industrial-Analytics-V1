# Industrial Analytics Master Suite (Hybrid Edition)

A high-integrity telemetry monitoring system built for the **FOSSEE Screening Task**. This application combines a **Django REST Backend** with a **React (Vite) Frontend**, orchestrated as a standalone **Native Desktop Application**.

## 🚀 Key Technical Features

* **Hybrid Architecture:** Operates as both a responsive web application and a native desktop suite via a `PyWebView` container.
* **Statistical Analytics Engine:** Implements dynamic **Z-Score anomaly detection** using `SciPy` and `NumPy` to identify industrial outliers based on standard deviations.
* **Zero-Config Orchestration:** Includes a `start.py` script that automates environment setup, dependency installation, database migrations, and background process management.
* **Industrial Reporting:** High-fidelity PDF generation using `ReportLab` with in-memory binary streaming for secure, on-demand auditing.
* **Data Integrity:** Enforces a "Last 5" rolling history rule per user, backed by atomic database transactions to prevent data corruption.

## 🛠️ Tech Stack
- **Backend:** Python 3.13, Django 4.2+, Django REST Framework
- **Frontend:** React 18, Vite, Tailwind CSS, Recharts (for telemetry visualization)
- **Math/Logic:** SciPy, Pandas, NumPy
- **Desktop Wrapper:** PyWebView

## 🏁 Quick Start (Evaluation Guide)

The project is designed for **Zero-Configuration** execution.

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/NeerajKumar011/Industrial-Analytics-V1.git
   cd IndustrialAnalytics