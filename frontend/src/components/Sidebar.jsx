import React from 'react';
import { 
  LayoutDashboard, 
  TrendingUp, 
  AlertTriangle, 
  Crosshair, 
  Cpu, 
  ShieldCheck 
} from 'lucide-react';

export default function Sidebar({ currentTab, setTab, serverStatus }) {
  const navItems = [
    { id: 'dashboard', label: 'Overview Dashboard', icon: LayoutDashboard },
    { id: 'forecast', label: 'Cost Forecasting', icon: TrendingUp },
    { id: 'anomalies', label: 'Anomaly Detection', icon: AlertTriangle },
    { id: 'rootcause', label: 'Root Cause Analysis', icon: Crosshair },
    { id: 'performance', label: 'Model Performance', icon: Cpu },
  ];

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <ShieldCheck size={22} />
        </div>
        <div className="brand-text">
          <h1>CloudCost AI</h1>
          <span>FinOps Anomaly Suite</span>
        </div>
      </div>

      <nav className="nav-links">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentTab === item.id;
          return (
            <button
              key={item.id}
              className={`nav-btn ${isActive ? 'active' : ''}`}
              onClick={() => setTab(item.id)}
            >
              <Icon size={18} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <div className="status-pill">
          <div className="status-dot" style={{ backgroundColor: serverStatus ? '#10b981' : '#f43f5e' }}></div>
          <span>{serverStatus ? 'API Connected (FastAPI)' : 'API Disconnected'}</span>
        </div>
        <div style={{ marginTop: '8px', fontSize: '11px', color: '#64748b' }}>
          AWS Services: 6 · ML Models: 3
        </div>
      </div>
    </aside>
  );
}
