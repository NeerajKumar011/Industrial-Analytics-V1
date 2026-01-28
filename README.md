# Industrial Analytics V1: AI-Driven Telemetry Suite

## 🧠 Statistical Logic: The Z-Score Engine
Instead of using fixed thresholds (which fail as machines age), this suite uses **Z-Score Analysis** to detect anomalies.
$$Z = \frac{x - \mu}{\sigma}$$
* **Self-Calibrating:** It compares each machine's pressure to the *current* batch mean ($\mu$) and standard deviation ($\sigma$).
* **Threshold:** Any equipment exceeding **2.0 standard deviations** from the mean is flagged as a ⚠️ **Statistical Outlier**.

## 🛡️ Industrial Security
* **Sanitized Ingestion:** All CSVs are stripped of executable scripts.
* **Rolling History:** Implements a strict **5-Dataset Rolling Buffer** using Django signals to prevent database bloat.
* **Audit Trail:** Generates a **PDF Incident Report** with red-highlighted anomalies for physical record-keeping.

## 🚀 Quick Start (For Panel Members)
1. Run `setup.bat`.
2. Access the dashboard at `http://localhost:5173`.
3. Use the **"Run Project Sample"** button to see the Z-score engine identify a simulated pump failure instantly.