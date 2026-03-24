'use client';

import { useState, useEffect } from 'react';
import { useAppStore } from '@/stores/appStore';
import { api } from '@/lib/api';
import { cn, formatCurrency } from '@/lib/utils';

export default function DashboardPage() {
  const { theme, toggleTheme, language } = useAppStore();
  const [weather, setWeather] = useState<any>(null);
  const [metrics, setMetrics] = useState<any>(null);
  const [health, setHealth] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    setLoading(true);
    const [w, m, h] = await Promise.all([
      api.getWeather(17.385, 78.4867),
      api.getAgentMetrics(),
      api.getHealth(),
    ]);
    if (w.success) setWeather(w.data);
    if (m.success) setMetrics(m.data);
    if (h.success) setHealth(h.data);
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-[var(--bg-primary)]">
      {/* Header */}
      <header className="border-b border-[var(--border)] px-4 py-3 glass-card">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <a href="/" className="w-10 h-10 rounded-xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center text-white text-xl font-bold shadow-lg">K</a>
            <div>
              <h1 className="text-lg font-bold gradient-text">KrishiMitra Dashboard</h1>
              <p className="text-xs text-[var(--text-muted)]">System Health & Farm Overview</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <a href="/chat" className="btn-primary text-sm">Open Chat</a>
            <button onClick={toggleTheme} className="p-2 rounded-lg hover:bg-[var(--bg-secondary)]">
              {theme === 'dark' ? '☀️' : '🌙'}
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6 space-y-6">
        {/* System Status */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatusCard title="System Status" value={health?.status === 'healthy' ? 'Healthy' : 'Loading...'} icon="🟢" color="green" />
          <StatusCard title="Total Queries" value={String(health?.total_queries_processed || 0)} icon="💬" color="blue" />
          <StatusCard title="Active Agents" value="9" icon="🤖" color="purple" />
          <StatusCard title="LLM Providers" value="4" icon="⚡" color="orange" />
        </div>

        {/* Provider Health */}
        <div className="glass-card p-6">
          <h2 className="text-lg font-bold mb-4">LLM Provider Health</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {health?.providers && Object.entries(health.providers).map(([name, status]: [string, any]) => (
              <div key={name} className={cn("rounded-xl p-4 border", status.is_available ? "border-green-500/30 bg-green-500/5" : "border-red-500/30 bg-red-500/5")}>
                <div className="flex items-center gap-2 mb-2">
                  <span className={cn("w-2.5 h-2.5 rounded-full", status.is_available ? "bg-green-500" : "bg-red-500")} />
                  <span className="text-sm font-semibold capitalize">{name.replace('_', ' ')}</span>
                </div>
                <div className="text-xs text-[var(--text-secondary)] space-y-1">
                  <p>Requests: {status.total_requests}</p>
                  <p>Failures: {status.total_failures}</p>
                  <p>Avg Latency: {status.avg_latency_ms}ms</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Weather */}
        {weather && (
          <div className="glass-card p-6">
            <h2 className="text-lg font-bold mb-4">🌤️ Weather Intelligence</h2>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-4">
              <MiniCard label="Temperature" value={`${weather.current_conditions?.temperature || '--'}°C`} />
              <MiniCard label="Humidity" value={`${weather.current_conditions?.humidity || '--'}%`} />
              <MiniCard label="Conditions" value={weather.current_conditions?.description || '--'} />
              <MiniCard label="Soil Moisture" value={weather.current_conditions?.soil_moisture ? `${(weather.current_conditions.soil_moisture * 100).toFixed(0)}%` : '--'} />
              <MiniCard label="Data Status" value={weather.data_freshness || 'unknown'} />
            </div>
            <p className="text-sm text-[var(--text-secondary)]">{weather.agricultural_advisory}</p>
            {weather.spray_window?.suitable && (
              <div className="mt-3 p-3 rounded-xl bg-green-500/10 border border-green-500/20 text-sm text-green-700 dark:text-green-400">
                ✅ Spray window available: {weather.spray_window.best_time}
              </div>
            )}
          </div>
        )}

        {/* Agent Metrics */}
        {metrics && Object.keys(metrics).length > 0 && (
          <div className="glass-card p-6">
            <h2 className="text-lg font-bold mb-4">🤖 Agent Performance</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-[var(--text-muted)] border-b border-[var(--border)]">
                    <th className="pb-2 font-medium">Agent</th>
                    <th className="pb-2 font-medium">Calls</th>
                    <th className="pb-2 font-medium">Avg Latency</th>
                    <th className="pb-2 font-medium">Confidence</th>
                    <th className="pb-2 font-medium">Error Rate</th>
                    <th className="pb-2 font-medium">Fallback Rate</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(metrics).map(([agent, m]: [string, any]) => (
                    <tr key={agent} className="border-b border-[var(--border)]/50">
                      <td className="py-2 font-medium capitalize">{agent.replace('_', ' ')}</td>
                      <td className="py-2">{m.total_calls}</td>
                      <td className="py-2">{m.avg_latency_ms}ms</td>
                      <td className="py-2">{(m.avg_confidence * 100).toFixed(0)}%</td>
                      <td className="py-2">{(m.error_rate * 100).toFixed(1)}%</td>
                      <td className="py-2">{(m.fallback_rate * 100).toFixed(1)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function StatusCard({ title, value, icon, color }: { title: string; value: string; icon: string; color: string }) {
  const colorMap: Record<string, string> = {
    green: 'from-green-500/20 to-emerald-500/10 border-green-500/20',
    blue: 'from-blue-500/20 to-cyan-500/10 border-blue-500/20',
    purple: 'from-purple-500/20 to-violet-500/10 border-purple-500/20',
    orange: 'from-orange-500/20 to-amber-500/10 border-orange-500/20',
  };
  return (
    <div className={cn("rounded-2xl p-4 bg-gradient-to-br border", colorMap[color])}>
      <div className="text-2xl mb-2">{icon}</div>
      <p className="text-xs text-[var(--text-muted)]">{title}</p>
      <p className="text-lg font-bold">{value}</p>
    </div>
  );
}

function MiniCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="bg-[var(--bg-tertiary)] rounded-xl p-3">
      <p className="text-xs text-[var(--text-muted)] mb-1">{label}</p>
      <p className="text-sm font-semibold">{value}</p>
    </div>
  );
}
