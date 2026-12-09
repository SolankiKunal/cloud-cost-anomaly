import React, { useState, useEffect } from 'react';
import { 
  DollarSign, 
  Database, 
  AlertOctagon, 
  Percent, 
  Calendar,
  Layers,
  ArrowUpRight
} from 'lucide-react';
import { 
  AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend 
} from 'recharts';
import api from '../services/api';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#06b6d4'];

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [services, setServices] = useState([]);
  const [trend, setTrend] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [sumRes, servRes, trendRes] = await Promise.all([
        api.getDashboardSummary(),
        api.getCostsByService(),
        api.getDailyTrend(45),
      ]);
      setSummary(sumRes);
      setServices(servRes);
      setTrend(trendRes);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading && !summary) {
    return (
      <div className="state-center">
        <div className="spinner"></div>
        <p>Loading Cloud FinOps telemetry from FastAPI & PostgreSQL...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="alert-box alert-danger">
        <AlertOctagon size={20} />
        <div>
          <strong>Error loading dashboard telemetry:</strong> {error}
          <div style={{ marginTop: '8px' }}>
            <button className="btn-secondary" onClick={fetchData}>Try Again</button>
          </div>
        </div>
      </div>
    );
  }

  const formatCurrency = (val) => `$${Number(val || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

  return (
    <div>
      {/* 1. Stat Cards Grid */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Total Cloud Cost</span>
            <div className="stat-icon"><DollarSign size={18} /></div>
          </div>
          <div className="stat-value">{formatCurrency(summary?.total_cost)}</div>
          <div className="stat-desc">Across all ingested AWS observations</div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Average Daily Spend</span>
            <div className="stat-icon" style={{ color: '#10b981', background: 'rgba(16,185,129,0.1)' }}>
              <Calendar size={18} />
            </div>
          </div>
          <div className="stat-value">{formatCurrency(summary?.average_daily_cost)}</div>
          <div className="stat-desc">Normalized daily expenditure</div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Telemetry Records</span>
            <div className="stat-icon" style={{ color: '#06b6d4', background: 'rgba(6,182,212,0.1)' }}>
              <Database size={18} />
            </div>
          </div>
          <div className="stat-value">{Number(summary?.total_records || 0).toLocaleString()}</div>
          <div className="stat-desc">6 AWS services tracked</div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Detected Anomalies</span>
            <div className="stat-icon" style={{ color: '#f43f5e', background: 'rgba(244,63,94,0.1)' }}>
              <AlertOctagon size={18} />
            </div>
          </div>
          <div className="stat-value" style={{ color: '#f43f5e' }}>{summary?.total_anomalies || 0}</div>
          <div className="stat-desc">{summary?.open_anomalies || 0} open incidents requiring action</div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Anomaly Rate</span>
            <div className="stat-icon" style={{ color: '#f59e0b', background: 'rgba(245,158,11,0.1)' }}>
              <Percent size={18} />
            </div>
          </div>
          <div className="stat-value">{summary?.anomaly_percentage || 0}%</div>
          <div className="stat-desc">Flagged via Hybrid Detector</div>
        </div>
      </div>

      {/* 2. Charts Section */}
      <div className="grid-2">
        {/* Cost Trend Chart */}
        <div className="panel">
          <div className="panel-title">
            <div>
              <h3>Cost Trend Over Time</h3>
              <p className="panel-sub">Aggregated daily spend across services (Last 45 days)</p>
            </div>
          </div>
          <div style={{ height: '300px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trend} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="costGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.4}/>
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0.0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#23314d" />
                <XAxis dataKey="date" stroke="#64748b" tick={{ fontSize: 11 }} />
                <YAxis stroke="#64748b" tick={{ fontSize: 11 }} tickFormatter={(v) => `$${v}`} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#111827', borderColor: '#23314d', borderRadius: '8px' }}
                  formatter={(val) => [`$${Number(val).toFixed(2)}`, 'Daily Total']}
                />
                <Area type="monotone" dataKey="total" stroke="#3b82f6" strokeWidth={2} fillOpacity={1} fill="url(#costGradient)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Cost by Service Chart */}
        <div className="panel">
          <div className="panel-title">
            <div>
              <h3>Cost Distribution by Service</h3>
              <p className="panel-sub">Cumulative expenditure across 6 AWS services</p>
            </div>
          </div>
          <div style={{ height: '300px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={services} margin={{ top: 10, right: 10, left: 10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#23314d" />
                <XAxis dataKey="service" stroke="#64748b" tick={{ fontSize: 11 }} />
                <YAxis stroke="#64748b" tick={{ fontSize: 11 }} tickFormatter={(v) => `$${(v/1000).toFixed(0)}k`} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#111827', borderColor: '#23314d', borderRadius: '8px' }}
                  formatter={(val) => [`$${Number(val).toLocaleString()}`, 'Total Cost']}
                />
                <Bar dataKey="total_cost" radius={[4, 4, 0, 0]}>
                  {services.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* 3. Service Comparison Table & Recent Anomalies */}
      <div className="grid-2">
        {/* Service Comparison Table */}
        <div className="panel">
          <div className="panel-title">
            <div>
              <h3>AWS Service Comparison</h3>
              <p className="panel-sub">Spending summary by infrastructure component</p>
            </div>
          </div>
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Service</th>
                  <th>Total Cost</th>
                  <th>Avg Daily Cost</th>
                  <th>Records</th>
                </tr>
              </thead>
              <tbody>
                {services.map((s, idx) => (
                  <tr key={s.service}>
                    <td>
                      <span style={{ display: 'inline-block', width: '8px', height: '8px', borderRadius: '50%', backgroundColor: COLORS[idx % COLORS.length], marginRight: '8px' }}></span>
                      <strong>{s.service}</strong>
                    </td>
                    <td>{formatCurrency(s.total_cost)}</td>
                    <td>{formatCurrency(s.average_cost)}</td>
                    <td>{s.record_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Recent Anomalies Panel */}
        <div className="panel">
          <div className="panel-title">
            <div>
              <h3>Recent Anomalies Detected</h3>
              <p className="panel-sub">Highest priority cost spikes from telemetry</p>
            </div>
          </div>
          {summary?.recent_anomalies?.length ? (
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Service</th>
                    <th>Actual</th>
                    <th>Expected</th>
                    <th>Severity</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.recent_anomalies.map((a) => (
                    <tr key={a.id}>
                      <td>{a.timestamp.split('T')[0]}</td>
                      <td><strong>{a.service}</strong></td>
                      <td>{formatCurrency(a.actual_cost)}</td>
                      <td>{formatCurrency(a.expected_cost)}</td>
                      <td>
                        <span className={`badge badge-${a.severity.toLowerCase()}`}>
                          {a.severity}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="state-center">
              <p>No open anomalies found in the database.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
