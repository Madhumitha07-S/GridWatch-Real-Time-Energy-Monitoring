import { useEffect, useState } from 'react'
import {
  Activity, Zap, Building2, AlertTriangle,
  Radio, RefreshCw, Gauge, Clock3
} from 'lucide-react'

import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, LineChart, Line
} from 'recharts'

import './App.css'

function App() {
  const [readings, setReadings] = useState([])
  const [alerts, setAlerts] = useState([])
  const [buildings, setBuildings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [lastUpdated, setLastUpdated] = useState(null)

  async function fetchDashboardData() {
    try {
      const [r, a, b] = await Promise.all([
        fetch('/api/readings'),
        fetch('/api/alerts'),
        fetch('/api/analytics/buildings')
      ])

      if (!r.ok || !a.ok || !b.ok) {
        throw new Error('API request failed')
      }

      setReadings(await r.json())
      setAlerts(await a.json())
      setBuildings(await b.json())
      setLastUpdated(new Date())
      setError('')
    } catch {
      setError('Backend connection unavailable. Check FastAPI.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDashboardData()
    const interval = setInterval(fetchDashboardData, 5000)
    return () => clearInterval(interval)
  }, [])

  const latestByMeter = Object.values(
    readings.reduce((result, reading) => {
      if (
        !result[reading.meter_id] ||
        new Date(reading.timestamp) >
          new Date(result[reading.meter_id].timestamp)
      ) {
        result[reading.meter_id] = reading
      }
      return result
    }, {})
  )

  const averageLoad = latestByMeter.length
    ? latestByMeter.reduce(
        (total, item) => total + item.power_consumption, 0
      ) / latestByMeter.length
    : 0

  const trendData = [...readings]
    .sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp))
    .slice(-20)
    .map(item => ({
      time: new Date(item.timestamp).toLocaleTimeString(),
      power: item.power_consumption
    }))

  const recentReadings = [...readings]
    .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
    .slice(0, 10)

  return (
    <main className="dashboard">

      <header className="topbar">
        <div className="brand">
          <div className="brand-icon"><Zap size={25} /></div>
          <div>
            <h1>GRIDWATCH</h1>
            <p>SMART ENERGY MONITORING SYSTEM</p>
          </div>
        </div>

        <div className="system-status">
          <span className="status-light"></span>
          SYSTEM MONITORING
        </div>
      </header>

      <section className="welcome-section">
        <div>
          <p className="eyebrow">ENERGY CONTROL CENTER / OVERVIEW</p>
          <h2>Live Operations Dashboard</h2>
          <p className="subtitle">
            Monitor building consumption, meter activity and unusual energy usage.
          </p>
        </div>

        <button className="refresh-button" onClick={fetchDashboardData}>
          <RefreshCw size={16} /> REFRESH DATA
        </button>
      </section>

      {error && <div className="error-banner">{error}</div>}

      <section className="metrics-grid">

        <div className="metric-card">
          <div className="metric-heading">
            <span>AVERAGE LIVE LOAD</span><Gauge size={20} />
          </div>
          <h3>{averageLoad.toFixed(2)} <small>kW</small></h3>
          <p>Latest reading per meter</p>
        </div>

        <div className="metric-card">
          <div className="metric-heading">
            <span>MONITORED BUILDINGS</span><Building2 size={20} />
          </div>
          <h3>{buildings.length.toString().padStart(2, '0')}</h3>
          <p>Buildings reporting data</p>
        </div>

        <div className="metric-card">
          <div className="metric-heading">
            <span>CONNECTED METERS</span><Radio size={20} />
          </div>
          <h3>{latestByMeter.length.toString().padStart(2, '0')}</h3>
          <p>Meters with recent readings</p>
        </div>

        <div className="metric-card alert-metric">
          <div className="metric-heading">
            <span>HIGH-LOAD ALERTS</span><AlertTriangle size={20} />
          </div>
          <h3>{alerts.length.toString().padStart(2, '0')}</h3>
          <p>Recorded high-consumption events</p>
        </div>

      </section>

      <section className="charts-grid">

        <div className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">COMPARISON</p>
              <h3>Building Consumption</h3>
            </div>
            <Building2 size={20} />
          </div>

          {buildings.length > 0 ? (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={buildings}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="building_id" />
                <YAxis />
                <Tooltip />
                <Bar
                  dataKey="average_consumption"
                  name="Average load (kW)"
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          ) : <p className="empty-state">Waiting for building data...</p>}
        </div>

        <div className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">LIVE ACTIVITY</p>
              <h3>Power Consumption Trend</h3>
            </div>
            <Activity size={20} />
          </div>

          {trendData.length > 0 ? (
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" />
                <YAxis />
                <Tooltip />
                <Line
                  type="monotone"
                  dataKey="power"
                  name="Power (kW)"
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : <p className="empty-state">Waiting for meter readings...</p>}
        </div>

      </section>

      <section className="bottom-grid">

        <div className="panel readings-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">LATEST DATA</p>
              <h3>Recent Meter Readings</h3>
            </div>
            <Clock3 size={20} />
          </div>

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>METER</th>
                  <th>BUILDING</th>
                  <th>VOLTAGE</th>
                  <th>POWER (kW)</th>
                  <th>STATUS</th>
                </tr>
              </thead>
              <tbody>
                {recentReadings.map(reading => (
                  <tr key={reading.id}>
                    <td>{reading.meter_id}</td>
                    <td>{reading.building_id}</td>
                    <td>{Number(reading.voltage).toFixed(1)} V</td>
                    <td>{Number(reading.power_consumption).toFixed(2)}</td>
                    <td>
                      <span className={
                        reading.status === 'HIGH CONSUMPTION ALERT'
                          ? 'status-tag warning'
                          : 'status-tag normal'
                      }>
                        {reading.status === 'HIGH CONSUMPTION ALERT'
                          ? 'HIGH LOAD' : 'NORMAL'}
                      </span>
                    </td>
                  </tr>
                ))}
                {recentReadings.length === 0 && (
                  <tr><td colSpan="5">
                    {loading ? 'Loading readings...' : 'No readings available.'}
                  </td></tr>
                )}
              </tbody>
            </table>
          </div>
        </div>

        <div className="panel alerts-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">ATTENTION REQUIRED</p>
              <h3>High-Load Alerts</h3>
            </div>
            <AlertTriangle size={20} />
          </div>

          <div className="alerts-list">
            {alerts.slice(0, 8).map(alert => (
              <div className="alert-item" key={alert.id}>
                <div className="alert-icon">
                  <AlertTriangle size={17} />
                </div>
                <div>
                  <strong>{alert.meter_id}</strong>
                  <p>{alert.building_id} / {alert.power_consumption} kW</p>
                  <small>{new Date(alert.timestamp).toLocaleTimeString()}</small>
                </div>
              </div>
            ))}
            {alerts.length === 0 && (
              <p className="empty-state">No high-consumption alerts recorded.</p>
            )}
          </div>
        </div>

      </section>

      <footer className="dashboard-footer">
        <span>GRIDWATCH / ENERGY INTELLIGENCE SYSTEM</span>
        <span>
          {lastUpdated
            ? `LAST UPDATED: ${lastUpdated.toLocaleTimeString()}`
            : 'WAITING FOR DATA'}
        </span>
      </footer>

    </main>
  )
}

export default App