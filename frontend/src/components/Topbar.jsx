import React from 'react';
import { RefreshCw, Database } from 'lucide-react';

export default function Topbar({ title, onRefresh, loading }) {
  return (
    <header className="topbar">
      <div>
        <h2 className="page-title">{title}</h2>
      </div>
      <div className="topbar-actions">
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px', color: '#94a3b8', marginRight: '8px' }}>
          <Database size={14} color="#3b82f6" />
          <span>PostgreSQL Active</span>
        </div>
        <button className="btn-secondary" onClick={onRefresh} disabled={loading}>
          <RefreshCw size={14} className={loading ? 'spinner' : ''} style={loading ? { animation: 'spin 1s linear infinite' } : {}} />
          <span>{loading ? 'Refreshing...' : 'Refresh Data'}</span>
        </button>
      </div>
    </header>
  );
}
