import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Activity, AlertTriangle, Database, Upload, PlayCircle, Clock, FileText } from 'lucide-react';

const API_BASE = "http://127.0.0.1:8000/api";
const AUTH_HEADER = { headers: { 'Authorization': 'Basic ' + btoa('FOSSEE_Evaluator:ScreeningPass2026') } };

export default function App() {
  const [datasets, setDatasets] = useState([]);
  const [selectedDs, setSelectedDs] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => { fetchHistory(); }, []);

  const fetchHistory = async () => {
    try {
      const res = await axios.get(`${API_BASE}/history/`, AUTH_HEADER);
      setDatasets(res.data);
      if (res.data.length > 0 && !selectedDs) setSelectedDs(res.data[0]);
    } catch (err) { console.error("Connection Lost"); }
  };

  const handleAction = async (type, e = null) => {
    setLoading(true);
    try {
      if (type === 'upload') {
        const file = e.target.files[0];
        if (!file) return;
        const formData = new FormData();
        formData.append('file', file);
        await axios.post(`${API_BASE}/upload/`, formData, AUTH_HEADER);
        e.target.value = "";
      } else {
        await axios.post(`${API_BASE}/demo/`, {}, AUTH_HEADER);
      }
      await fetchHistory();
    } catch (err) { alert("Execution Failed"); }
    finally { setLoading(false); }
  };

  const downloadReport = async () => {
  if (!selectedDs) return;
  try {
    const res = await axios.get(`${API_BASE}/report/${selectedDs.id}/`, { 
      ...AUTH_HEADER, 
      responseType: 'blob' 
    });
    
    const blob = new Blob([res.data], { type: 'application/pdf' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `Industrial_Report_${selectedDs.id}.pdf`;
    link.click();
    
    // Clean up to prevent memory leaks in the desktop app
    setTimeout(() => URL.revokeObjectURL(link.href), 100);
  } catch (err) { 
    console.error(err);
    alert("PDF Error: Ensure backend is running."); 
  }
};

  return (
    <div className="min-h-screen bg-[#020617] text-slate-200 p-8 font-sans">
      <header className="flex justify-between items-center mb-10 border-b border-slate-800 pb-8">
        <div>
          <h1 className="text-3xl font-black text-blue-400 tracking-tighter">INDUSTRIAL ANALYTICS V1</h1>
          <p className="text-slate-500 font-mono text-xs mt-1 uppercase">Process: {loading ? 'ACTIVE' : 'READY'}</p>
        </div>
        <div className="flex gap-4">
          <button onClick={() => handleAction('demo')} className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 px-6 py-3 rounded-xl border border-slate-700 font-bold"><PlayCircle size={18}/> Demo</button>
          <label className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 px-6 py-3 rounded-xl cursor-pointer font-bold shadow-lg">
            <Upload size={18}/> Upload CSV <input type="file" className="hidden" onChange={(e) => handleAction('upload', e)} accept=".csv" />
          </label>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-4 space-y-4">
          <h3 className="text-xs font-black text-slate-500 uppercase flex items-center gap-2"><Clock size={14}/> Execution Stack</h3>
          {datasets.map((ds, i) => (
            <div key={ds.id} onClick={() => setSelectedDs(ds)} className={`p-4 rounded-2xl border cursor-pointer transition-all ${selectedDs?.id === ds.id ? 'bg-blue-600/10 border-blue-500' : 'bg-slate-900/50 border-slate-800 hover:border-slate-600'}`}>
              <div className="flex justify-between items-start">
                <span className="text-[9px] bg-slate-800 px-2 py-0.5 rounded text-slate-400">ID: {ds.id}</span>
                {ds.anomaly_count > 0 && <AlertTriangle size={14} className="text-amber-500 animate-pulse" />}
              </div>
              <h4 className="font-bold text-sm mt-2 truncate">{ds.name}</h4>
              <p className="text-[10px] text-slate-500 font-mono mt-1">{new Date(ds.upload_date).toLocaleTimeString()}</p>
            </div>
          ))}
        </div>

        <div className="lg:col-span-8 space-y-8">
          {selectedDs ? (
            <>
              <div className="grid grid-cols-3 gap-6">
                <StatCard label="Pressure" value={selectedDs.avg_pressure.toFixed(2)} unit="bar" />
                <StatCard label="Temperature" value={selectedDs.avg_temp.toFixed(1)} unit="°C" />
                <StatCard label="Anomalies" value={selectedDs.anomaly_count} unit="Events" color={selectedDs.anomaly_count > 0 ? "text-amber-500" : "text-blue-400"} />
              </div>

              <div className="bg-[#0f172a] rounded-3xl border border-slate-800 overflow-hidden shadow-2xl">
                <div className="p-6 border-b border-slate-800 flex justify-between items-center bg-slate-900/30">
                  <h3 className="font-bold flex items-center gap-2 text-slate-300"><Database size={18} className="text-blue-500"/> Telemetry Deep-Dive</h3>
                  <button onClick={downloadReport} className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 text-blue-400 px-4 py-2 rounded-lg text-xs font-bold border border-slate-700 transition-all"><FileText size={14} /> PDF Report</button>
                </div>
                <div className="overflow-x-auto max-h-[400px] overflow-y-auto custom-scrollbar">
                  <table className="w-full text-left text-[11px] border-collapse">
                    <thead className="sticky top-0 bg-slate-900 text-slate-500 border-b border-slate-800 z-10">
                      <tr><th className="p-4">Equipment</th><th className="p-4">Type</th><th className="p-4 text-right">Pressure</th><th className="p-4 text-right">Temp</th><th className="p-4 text-center">Status</th></tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/30">
                      {selectedDs.records?.map((rec) => (
                        <tr key={rec.id} className={`${rec.is_anomaly ? 'bg-amber-500/5' : ''} hover:bg-slate-800/20`}>
                          <td className="p-4 font-bold text-slate-300">{rec.name}</td>
                          <td className="p-4 text-slate-500 uppercase">{rec.equipment_type}</td>
                          <td className="p-4 text-right font-mono text-blue-400 font-bold">{rec.pressure.toFixed(2)}</td>
                          <td className="p-4 text-right font-mono text-emerald-400">{rec.temperature.toFixed(1)}</td>
                          <td className="p-4 text-center">
                            <span className={`px-2 py-0.5 rounded-[4px] font-black uppercase text-[8px] ${rec.is_anomaly ? 'bg-amber-500/20 text-amber-500' : 'bg-emerald-500/10 text-emerald-500'}`}>{rec.is_anomaly ? 'Anomaly' : 'Safe'}</span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          ) : <div className="h-64 flex items-center justify-center border-2 border-dashed border-slate-800 rounded-3xl text-slate-600 font-mono italic">Awaiting Telemetry Initialization...</div>}
        </div>
      </div>
    </div>
  );
}

function StatCard({ label, value, unit, color = "text-blue-400" }) {
  return (
    <div className="bg-slate-900/50 p-6 rounded-2xl border border-slate-800 text-center">
      <p className="text-[10px] text-slate-500 uppercase font-black tracking-widest mb-1">{label}</p>
      <div className="flex items-baseline justify-center gap-1">
        <p className={`text-2xl font-black ${color}`}>{value}</p>
        <p className="text-[9px] text-slate-600 font-mono">{unit}</p>
      </div>
    </div>
  );
}