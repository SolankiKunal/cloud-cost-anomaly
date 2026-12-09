import React, { useState, useEffect } from 'react';
import { 
  AlertTriangle, 
  Filter, 
  Search, 
  CheckCircle2, 
  Activity, 
  ShieldAlert,
  Play
} from 'lucide-react';
import api from '../services/api';

export default function Anomalies() {
  const [anomalies, setAnomalies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Filters
  const [selectedService, setSelectedService] = useState('ALL');
  const [selectedSeverity, setSelectedSeverity] = useState('ALL');
  const [searchDate, setSearchDate] = useState('');

  // Live Detector Form State
  const [detectForm, setDetectForm] = useState({
    service: 'EC2',
    timestamp: '2025-06-15T00:00:00',
    daily_cost: 650.0,
    rolling_mean_7: 220.0,
    rolling_mean_14: 215.0,
    rolling_std_7: 18.0,
    previous_day_cost: 230.0,
    previous_week_cost: 210.0,
    usage_hours: 24.0,
    data_transfer_gb: 45.0,
    storage_gb: 250.0,
    request_count: 22000,
    cpu_utilization: 88.0,
    memory_utilization: 92.0,
  });
  const [detectResult, setDetectResult] = useState(null);
  const [detectLoading, setDetectLoading] = useState(false);
  const [detectError, setDetectError] = useState(null);

  const fetchAnomalies = async () => {
    try {
      setLoading(true);
      setError(null);
      const params = {};
      if (selectedService !== 'ALL') params.service = selectedService;
      if (selectedSeverity !== 'ALL') params.severity = selectedSeverity;
      const data = await api.getAnomalies(params);
      setAnomalies(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnomalies();
  }, [selectedService, selectedSeverity]);

  const handleLiveDetect = async (e) => {
    e.preventDefault();
    try {
      setDetectLoading(true);
      setDetectError(null);
      const res = await api.detectAnomaly({
        ...detectForm,
        daily_cost: parseFloat(detectForm.daily_cost),
        rolling_mean_7: parseFloat(detectForm.rolling_mean_7),
        rolling_mean_14: parseFloat(detectForm.rolling_mean_14),
        rolling_std_7: parseFloat(detectForm.rolling_std_7),
        previous_day_cost: parseFloat(detectForm.previous_day_cost),
        previous_week_cost: parseFloat(detectForm.previous_week_cost),
        usage_hours: parseFloat(detectForm.usage_hours),
        data_transfer_gb: parseFloat(detectForm.data_transfer_gb),
        storage_gb: parseFloat(detectForm.storage_gb),
        request_count: parseFloat(detectForm.request_count),
        cpu_utilization: parseFloat(detectForm.cpu_utilization),
        memory_utilization: parseFloat(detectForm.memory_utilization),
      });
      setDetectResult(res);
    } catch (err) {
      setDetectError(err.message);
    } finally {
      setDetectLoading(false);
    }
  };

  const filtered = anomalies.filter((a) => {
    if (searchDate && !a.timestamp.includes(searchDate)) return false;
    return true;
  });

  const highCount = anomalies.filter((a) => a.severity.toLowerCase() === 'high').length;
  const medCount = anomalies.filter((a) => a.severity.toLowerCase() === 'medium').length;
  const lowCount = anomalies.filter((a) => a.severity.toLowerCase() === 'low').length;

  return (
    <div>
      {/* 1. Stat Highlights */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Total Anomalies</span>
            <div className="stat-icon"><ShieldAlert size={18} /></div>
          </div>
          <div className="stat-value">{anomalies.length}</div>
          <div className="stat-desc">Flagged by Isolation Forest & Statistical MAD</div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">High Severity</span>
            <div className="stat-icon" style={{ color: '#f43f5e', background: 'rgba(244,63,94,0.1)' }}>
              <AlertTriangle size={18} />
            </div>
          </div>
          <div className="stat-value" style={{ color: '#f43f5e' }}>{highCount}</div>
          <div className="stat-desc">Spend &gt; 250% baseline deviation</div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Medium Severity</span>
            <div className="stat-icon" style={{ color: '#f59e0b', background: 'rgba(245,158,11,0.1)' }}>
              <Activity size={18} />
            </div>
          </div>
          <div className="stat-value" style={{ color: '#f59e0b' }}>{medCount}</div>
          <div className="stat-desc">Spend 175% - 250% deviation</div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Low Severity</span>
            <div className="stat-icon" style={{ color: '#10b981', background: 'rgba(16,185,129,0.1)' }}>
              <CheckCircle2 size={18} />
            </div>
          </div>
          <div className="stat-value" style={{ color: '#10b981' }}>{lowCount}</div>
          <div className="stat-desc">Minor deviation signals</div>
        </div>
      </div>

      {/* 2. Filter Bar */}
      <div className="panel" style={{ padding: '16px 20px', marginBottom: '20px' }}>
        <div className="filter-bar">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Filter size={16} color="#94a3b8" />
            <span style={{ fontSize: '12px', fontWeight: '600', color: '#94a3b8', textTransform: 'uppercase' }}>Filters:</span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <label style={{ fontSize: '12px', color: '#cbd5e1' }}>Service:</label>
            <select 
              className="form-select" 
              style={{ padding: '6px 10px', fontSize: '12px' }}
              value={selectedService} 
              onChange={(e) => setSelectedService(e.target.value)}
            >
              <option value="ALL">All Services</option>
              {['EC2', 'S3', 'RDS', 'Lambda', 'EBS', 'CloudFront'].map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <label style={{ fontSize: '12px', color: '#cbd5e1' }}>Severity:</label>
            <select 
              className="form-select" 
              style={{ padding: '6px 10px', fontSize: '12px' }}
              value={selectedSeverity} 
              onChange={(e) => setSelectedSeverity(e.target.value)}
            >
              <option value="ALL">All Severities</option>
              <option value="High">High</option>
              <option value="Medium">Medium</option>
              <option value="Low">Low</option>
            </select>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginLeft: 'auto' }}>
            <Search size={14} color="#94a3b8" />
            <input 
              type="text" 
              placeholder="Search by date (YYYY-MM-DD)..." 
              className="form-input"
              style={{ padding: '6px 10px', fontSize: '12px', width: '220px' }}
              value={searchDate}
              onChange={(e) => setSearchDate(e.target.value)}
            />
          </div>
        </div>
      </div>

      {/* 3. Anomalies Table */}
      <div className="panel">
        <div className="panel-title">
          <div>
            <h3>Cloud Cost Anomaly Incidents</h3>
            <p className="panel-sub">Verified deviations exceeding statistical & Isolation Forest thresholds</p>
          </div>
        </div>

        {loading ? (
          <div className="state-center">
            <div className="spinner"></div>
            <p>Loading anomalies...</p>
          </div>
        ) : filtered.length === 0 ? (
          <div className="state-center">
            <p>No anomalies match the current filters.</p>
          </div>
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Service</th>
                  <th>Actual Cost</th>
                  <th>Expected Cost</th>
                  <th>Deviation ($)</th>
                  <th>Anomaly Score</th>
                  <th>Severity</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((a) => {
                  const dev = a.actual_cost - a.expected_cost;
                  const devPct = a.expected_cost > 0 ? ((dev / a.expected_cost) * 100).toFixed(1) : 0;
                  return (
                    <tr key={a.id}>
                      <td><strong>{a.timestamp.split('T')[0]}</strong></td>
                      <td>{a.service}</td>
                      <td><span style={{ color: '#f43f5e', fontWeight: '600' }}>${a.actual_cost.toFixed(2)}</span></td>
                      <td>${a.expected_cost.toFixed(2)}</td>
                      <td>
                        <span style={{ color: '#fb7185' }}>
                          +${dev.toFixed(2)} (+{devPct}%)
                        </span>
                      </td>
                      <td>
                        <span style={{ fontFamily: 'var(--font-mono)' }}>{a.anomaly_score.toFixed(2)}</span>
                      </td>
                      <td>
                        <span className={`badge badge-${a.severity.toLowerCase()}`}>
                          {a.severity}
                        </span>
                      </td>
                      <td>
                        <span className="badge" style={{ background: 'rgba(59, 130, 246, 0.15)', color: '#60a5fa' }}>
                          {a.status}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* 4. Live Anomaly Detection Simulator (POST /detect-anomaly) */}
      <div className="panel">
        <div className="panel-title">
          <div>
            <h3>Live Telemetry Anomaly Detector</h3>
            <p className="panel-sub">Evaluate a custom observation against the serialized Isolation Forest model (POST /detect-anomaly)</p>
          </div>
        </div>

        <form onSubmit={handleLiveDetect}>
          <div className="form-grid">
            <div className="form-group">
              <label className="form-label">Service</label>
              <select className="form-select" value={detectForm.service} onChange={(e) => setDetectForm({ ...detectForm, service: e.target.value })}>
                {['EC2', 'S3', 'RDS', 'Lambda', 'EBS', 'CloudFront'].map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Observation Date</label>
              <input type="datetime-local" className="form-input" value={detectForm.timestamp.slice(0, 16)} onChange={(e) => setDetectForm({ ...detectForm, timestamp: e.target.value + ':00' })} />
            </div>
            <div className="form-group">
              <label className="form-label">Daily Cost ($)</label>
              <input type="number" step="0.1" className="form-input" value={detectForm.daily_cost} onChange={(e) => setDetectForm({ ...detectForm, daily_cost: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">7-Day Rolling Mean ($)</label>
              <input type="number" step="0.1" className="form-input" value={detectForm.rolling_mean_7} onChange={(e) => setDetectForm({ ...detectForm, rolling_mean_7: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">CPU Utilization (%)</label>
              <input type="number" step="1" className="form-input" value={detectForm.cpu_utilization} onChange={(e) => setDetectForm({ ...detectForm, cpu_utilization: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Memory Utilization (%)</label>
              <input type="number" step="1" className="form-input" value={detectForm.memory_utilization} onChange={(e) => setDetectForm({ ...detectForm, memory_utilization: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Request Count</label>
              <input type="number" className="form-input" value={detectForm.request_count} onChange={(e) => setDetectForm({ ...detectForm, request_count: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Usage Hours</label>
              <input type="number" step="0.5" className="form-input" value={detectForm.usage_hours} onChange={(e) => setDetectForm({ ...detectForm, usage_hours: e.target.value })} />
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <button type="submit" className="btn-primary" disabled={detectLoading}>
              <Play size={15} />
              <span>{detectLoading ? 'Evaluating...' : 'Run Anomaly Detection'}</span>
            </button>
            {detectResult && (
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: '12px', 
                background: detectResult.is_anomaly ? 'rgba(244, 63, 94, 0.15)' : 'rgba(16, 185, 129, 0.1)', 
                padding: '8px 16px', 
                borderRadius: '6px', 
                border: detectResult.is_anomaly ? '1px solid rgba(244, 63, 94, 0.4)' : '1px solid rgba(16, 185, 129, 0.3)' 
              }}>
                <ShieldAlert size={18} color={detectResult.is_anomaly ? '#f43f5e' : '#10b981'} />
                <span style={{ fontSize: '13px', color: '#fff' }}>
                  Verdict: <strong style={{ color: detectResult.is_anomaly ? '#f43f5e' : '#10b981' }}>{detectResult.is_anomaly ? 'ANOMALY DETECTED' : 'NORMAL TELEMETRY'}</strong>
                  &nbsp;· Score: {detectResult.anomaly_score.toFixed(4)}
                </span>
              </div>
            )}
            {detectError && (
              <div style={{ color: '#f43f5e', fontSize: '13px' }}>Error: {detectError}</div>
            )}
          </div>
        </form>
      </div>
    </div>
  );
}
