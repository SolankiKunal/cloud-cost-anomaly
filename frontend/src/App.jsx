import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import Topbar from './components/Topbar';
import Dashboard from './pages/Dashboard';
import Forecast from './pages/Forecast';
import Anomalies from './pages/Anomalies';
import RootCause from './pages/RootCause';
import ModelPerformance from './pages/ModelPerformance';
import api from './services/api';

export default function App() {
  const [currentTab, setTab] = useState('dashboard');
  const [serverOnline, setServerOnline] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);
  const [refreshing, setRefreshing] = useState(false);

  const checkHealth = async () => {
    try {
      await api.getHealth();
      setServerOnline(true);
    } catch {
      setServerOnline(false);
    }
  };

  useEffect(() => {
    checkHealth();
    const timer = setInterval(checkHealth, 30000);
    return () => clearInterval(timer);
  }, []);

  const handleRefresh = async () => {
    setRefreshing(true);
    await checkHealth();
    setRefreshKey((prev) => prev + 1);
    setTimeout(() => setRefreshing(false), 600);
  };

  const getPageTitle = () => {
    switch (currentTab) {
      case 'dashboard':
        return 'Overview Dashboard';
      case 'forecast':
        return 'Cost Forecasting & Outlook';
      case 'anomalies':
        return 'Anomaly Detection & Telemetry';
      case 'rootcause':
        return 'Root Cause & Factor Analysis';
      case 'performance':
        return 'Model Performance & Validation';
      default:
        return 'Cloud Cost Intelligence';
    }
  };

  return (
    <div className="app-layout">
      <Sidebar 
        currentTab={currentTab} 
        setTab={setTab} 
        serverStatus={serverOnline} 
      />

      <div className="main-wrapper">
        <Topbar 
          title={getPageTitle()} 
          onRefresh={handleRefresh} 
          loading={refreshing} 
        />

        <main className="page-content" key={refreshKey}>
          {currentTab === 'dashboard' && <Dashboard />}
          {currentTab === 'forecast' && <Forecast />}
          {currentTab === 'anomalies' && <Anomalies />}
          {currentTab === 'rootcause' && <RootCause />}
          {currentTab === 'performance' && <ModelPerformance />}
        </main>
      </div>
    </div>
  );
}
