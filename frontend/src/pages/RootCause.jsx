import React, { useState, useEffect } from 'react';
import { 
  Crosshair, 
  HelpCircle, 
  TrendingUp, 
  Layers, 
  AlertCircle,
  FileText
} from 'lucide-react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell 
} from 'recharts';
import api from '../services/api';

const COLORS = ['#ef4444', '#f97316', '#f59e0b', '#3b82f6', '#8b5cf6', '#10b981'];

export default function RootCause() {
  const [summary, setSummary] = useState([]);
  const [factors, setFactors] = useState([]);
  const [details, setDetails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const loadRootCauseData = async () => {
      try {
        setLoading(true);
        setError(null);
        const [sumRes, facRes, detRes] = await Promise.all([
          api.getRootCauseSummary(),
          api.getRootCauseFactors(),
          api.getRootCauseDetails(),
        ]);
        setSummary(sumRes.items || []);
        setFactors(facRes.items || []);
        setDetails(detRes.items || []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    loadRootCauseData();
  }, []);

  if (loading) {
    return (
      <div className="state-center">
        <div className="spinner"></div>
        <p>Analyzing root-cause operational factors and service impact...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="alert-box alert-danger">
        <AlertCircle size={20} />
        <div><strong>Error loading Root Cause analysis:</strong> {error}</div>
      </div>
    );
  }

  // Find primary affected service and strongest anomaly
  const primaryService = summary.length ? summary[0] : null;
  const strongestAnomaly = details.length ? [...details].sort((a, b) => b.hybrid_anomaly_score - a.hybrid_anomaly_score)[0] : null;

  return (
    <div>
      {/* 1. Mandatory Scientific Disclaimer */}
      <div className="alert-box alert-info">
        <HelpCircle size={20} style={{ flexShrink: 0, marginTop: '2px' }} />
        <div>
          <strong>Statistical Contributing-Factor Methodology:</strong>
          <p style={{ marginTop: '4px', fontSize: '12.5px' }}>
            This analysis evaluates shifts in operational metrics (CPU, usage hours, transfer volumes, requests) during detected anomaly windows compared to baseline historical operating distributions. It provides evidence-backed <em>contributing-factor attribution</em> rather than deterministic causal proof.
          </p>
        </div>
      </div>

      {/* 2. Top Summary Highlights */}
      <div className="stats-grid">
        <div className="stat-card" style={{ borderColor: '#ef4444' }}>
          <div className="stat-header">
            <span className="stat-title">Primary Affected Service</span>
            <div className="stat-icon" style={{ color: '#ef4444', background: 'rgba(239,68,68,0.1)' }}>
              <Layers size={18} />
            </div>
          </div>
          <div className="stat-value" style={{ color: '#ef4444' }}>{primaryService?.service || 'EC2'}</div>
          <div className="stat-desc">
            Rank #{primaryService?.root_cause_rank || 1} · {primaryService?.anomaly_count || 0} incidents ({((primaryService?.anomaly_rate || 0) * 100).toFixed(1)}% rate)
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Avg Cost Deviation</span>
            <div className="stat-icon" style={{ color: '#f59e0b', background: 'rgba(245,158,11,0.1)' }}>
              <TrendingUp size={18} />
            </div>
          </div>
          <div className="stat-value">
            +{primaryService?.average_cost_deviation ? Number(primaryService.average_cost_deviation).toFixed(1) : 0}%
          </div>
          <div className="stat-desc">
            Max deviation: +{primaryService?.maximum_cost_deviation ? Number(primaryService.maximum_cost_deviation).toFixed(1) : 0}%
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-title">Strongest Anomaly Incident</span>
            <div className="stat-icon" style={{ color: '#8b5cf6', background: 'rgba(139,92,246,0.1)' }}>
              <Crosshair size={18} />
            </div>
          </div>
          <div className="stat-value" style={{ color: '#a78bfa' }}>
            Score: {strongestAnomaly ? strongestAnomaly.hybrid_anomaly_score.toFixed(2) : 'N/A'}
          </div>
          <div className="stat-desc">
            {strongestAnomaly ? `${strongestAnomaly.service} on ${strongestAnomaly.timestamp} (+${strongestAnomaly.cost_deviation_percent.toFixed(1)}%)` : 'None'}
          </div>
        </div>
      </div>

      {/* 3. Operational Factors Shift Table */}
      <div className="panel">
        <div className="panel-title">
          <div>
            <h3>Operational Metric Shifts During Anomalies</h3>
            <p className="panel-sub">Comparing normal operation distribution means vs anomaly incident means</p>
          </div>
        </div>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Operational Metric</th>
                <th>Normal Operating Mean</th>
                <th>Anomaly Mean</th>
                <th>Absolute Shift</th>
                <th>Percentage Shift</th>
              </tr>
            </thead>
            <tbody>
              {factors.map((f, i) => {
                const metricName = f.factor || f['Unnamed: 0'] || `Metric ${i}`;
                const pct = Number(f.percentage_change || 0);
                const isPositive = pct > 0;
                return (
                  <tr key={metricName}>
                    <td><strong>{metricName}</strong></td>
                    <td>{Number(f.normal_mean || 0).toLocaleString(undefined, { maximumFractionDigits: 2 })}</td>
                    <td><strong style={{ color: isPositive ? '#f43f5e' : '#38bdf8' }}>{Number(f.anomaly_mean || 0).toLocaleString(undefined, { maximumFractionDigits: 2 })}</strong></td>
                    <td>{Number(f.difference || 0).toLocaleString(undefined, { maximumFractionDigits: 2 })}</td>
                    <td>
                      <span className={`badge ${isPositive ? 'badge-high' : 'badge-low'}`}>
                        {isPositive ? '+' : ''}{pct.toFixed(1)}%
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* 4. Service Summary Breakdown & Detailed Case Table */}
      <div className="panel">
        <div className="panel-title">
          <div>
            <h3>Detailed Incident Explanations</h3>
            <p className="panel-sub">Incident-by-incident breakdown of operational contributing factors and evidence</p>
          </div>
        </div>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Service</th>
                <th>Actual Cost</th>
                <th>Expected Cost</th>
                <th>Cost Deviation</th>
                <th>Primary Operational Factor</th>
                <th>Explanation & Evidence</th>
              </tr>
            </thead>
            <tbody>
              {details.map((d, idx) => (
                <tr key={`${d.timestamp}-${d.service}-${idx}`}>
                  <td><strong>{d.timestamp}</strong></td>
                  <td><span className="badge" style={{ background: 'rgba(59, 130, 246, 0.15)', color: '#60a5fa' }}>{d.service}</span></td>
                  <td>${Number(d.daily_cost).toFixed(2)}</td>
                  <td>${Number(d.expected_cost).toFixed(2)}</td>
                  <td>
                    <span style={{ color: '#f43f5e', fontWeight: '600' }}>
                      +{Number(d.cost_deviation_percent).toFixed(1)}%
                    </span>
                  </td>
                  <td><strong>{d.primary_operational_factor}</strong></td>
                  <td style={{ fontSize: '12px', color: '#cbd5e1', maxWidth: '380px' }}>
                    {d.root_cause_explanation}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
