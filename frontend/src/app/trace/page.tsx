'use client';

import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import { api } from '@/lib/api';
import { cn } from '@/lib/utils';

export default function TracePage() {
  const { language } = useAppStore();
  const [trails, setTrails] = useState<any[]>([]);
  const [selectedTrail, setSelectedTrail] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadTrails(); }, []);

  const loadTrails = async () => {
    setLoading(true);
    const res = await api.listAuditTrails(50);
    if (res.success && res.data) setTrails(res.data);
    setLoading(false);
  };

  const selectTrail = async (traceId: string) => {
    const res = await api.getAuditTrail(traceId);
    if (res.success) setSelectedTrail(res.data);
  };

  return (
    <div className="min-h-screen bg-[var(--bg-primary)]">
      <header className="border-b border-[var(--border)] px-4 py-3 glass-card">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <a href="/" className="w-10 h-10 rounded-xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center text-white font-bold shadow-lg">K</a>
            <div>
              <h1 className="text-lg font-bold gradient-text">Audit Trail Explorer</h1>
              <p className="text-xs text-[var(--text-muted)]">Every AI decision logged and traceable</p>
            </div>
          </div>
          <div className="flex gap-2">
            <a href="/chat" className="btn-secondary text-sm">Chat</a>
            <a href="/dashboard" className="btn-secondary text-sm">Dashboard</a>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6">
        <div className="flex gap-6">
          {/* Trail list */}
          <div className="w-1/3 space-y-3">
            <h2 className="text-sm font-bold text-[var(--text-muted)] uppercase tracking-wide mb-3">Recent Queries ({trails.length})</h2>
            {loading ? (
              <div className="space-y-3">{[1,2,3].map(i => <div key={i} className="glass-card p-4 animate-pulse h-24 rounded-xl" />)}</div>
            ) : trails.length === 0 ? (
              <div className="glass-card p-6 text-center">
                <p className="text-[var(--text-muted)]">No queries yet. Start chatting to see audit trails here.</p>
                <a href="/chat" className="btn-primary text-sm mt-4 inline-block">Open Chat</a>
              </div>
            ) : (
              trails.map((trail) => (
                <button key={trail.trace_id} onClick={() => selectTrail(trail.trace_id)}
                  className={cn("w-full text-left glass-card p-4 rounded-xl transition-all hover:border-krishna-500",
                    selectedTrail?.trace_id === trail.trace_id && "border-krishna-500 bg-krishna-500/5"
                  )}>
                  <p className="text-sm font-medium truncate">{trail.query || 'Query'}</p>
                  <div className="flex items-center gap-2 mt-2 text-xs text-[var(--text-muted)]">
                    <span>{trail.agents_involved} agents</span>
                    <span>•</span>
                    <span>{trail.total_time_ms?.toFixed(0)}ms</span>
                    <span>•</span>
                    <span className={cn(trail.compliance === 'approved' ? 'text-green-500' : trail.compliance === 'flagged' ? 'text-yellow-500' : 'text-red-500')}>
                      {trail.compliance}
                    </span>
                  </div>
                  <div className="flex gap-1 mt-2 flex-wrap">
                    {trail.providers_used?.map((p: string, i: number) => (
                      <span key={i} className="badge badge-blue text-[10px]">{p}</span>
                    ))}
                    {trail.errors > 0 && <span className="badge badge-red text-[10px]">{trail.errors} errors</span>}
                    {trail.fallbacks > 0 && <span className="badge badge-yellow text-[10px]">{trail.fallbacks} fallbacks</span>}
                  </div>
                </button>
              ))
            )}
          </div>

          {/* Trail detail */}
          <div className="flex-1">
            {selectedTrail ? (
              <div className="space-y-4">
                {/* Summary */}
                <div className="glass-card p-6 rounded-xl">
                  <h2 className="text-lg font-bold mb-3">Trace: {selectedTrail.trace_id?.slice(0, 8)}...</h2>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <p className="text-[var(--text-muted)] text-xs">Total Time</p>
                      <p className="font-semibold">{selectedTrail.total_time_ms?.toFixed(0)}ms</p>
                    </div>
                    <div>
                      <p className="text-[var(--text-muted)] text-xs">Tokens Used</p>
                      <p className="font-semibold">{selectedTrail.total_tokens?.toLocaleString()}</p>
                    </div>
                    <div>
                      <p className="text-[var(--text-muted)] text-xs">Agents</p>
                      <p className="font-semibold">{selectedTrail.agents_involved}</p>
                    </div>
                    <div>
                      <p className="text-[var(--text-muted)] text-xs">Compliance</p>
                      <p className={cn("font-semibold capitalize",
                        selectedTrail.compliance === 'approved' ? 'text-green-500' :
                        selectedTrail.compliance === 'flagged' ? 'text-yellow-500' : 'text-red-500'
                      )}>{selectedTrail.compliance}</p>
                    </div>
                  </div>
                </div>

                {/* Timeline */}
                <div className="glass-card p-6 rounded-xl">
                  <h3 className="text-sm font-bold mb-4 text-[var(--text-muted)] uppercase tracking-wide">Decision Timeline</h3>
                  <div className="relative pl-8">
                    <div className="absolute left-3 top-0 bottom-0 w-0.5 bg-gradient-to-b from-krishna-500 via-blue-500 to-purple-500" />

                    {selectedTrail.timeline?.map((step: any, i: number) => (
                      <div key={i} className="relative mb-6 animate-slide-up" style={{ animationDelay: `${i * 0.08}s` }}>
                        {/* Node */}
                        <div className={cn("absolute -left-5 w-7 h-7 rounded-full border-2 flex items-center justify-center text-[10px] font-bold shadow-md",
                          step.error ? "border-red-500 bg-red-500 text-white" :
                          step.fallback ? "border-yellow-500 bg-yellow-500 text-white" :
                          "border-krishna-500 bg-krishna-500 text-white"
                        )}>
                          {i + 1}
                        </div>

                        {/* Card */}
                        <div className={cn("ml-4 rounded-xl border p-4 transition-all hover:shadow-md",
                          step.error ? "border-red-500/30 bg-red-500/5" :
                          step.fallback ? "border-yellow-500/30 bg-yellow-500/5" :
                          "border-[var(--border)] bg-[var(--bg-secondary)]"
                        )}>
                          <div className="flex items-center justify-between mb-2">
                            <h4 className="font-semibold capitalize text-sm">{step.agent?.replaceAll('_', ' ')}</h4>
                            <div className="flex items-center gap-2">
                              <span className="text-xs text-[var(--text-muted)]">{step.latency_ms?.toFixed(0)}ms</span>
                              {step.confidence > 0 && (
                                <span className={cn("badge text-[10px]",
                                  step.confidence > 0.7 ? 'badge-green' : step.confidence > 0.4 ? 'badge-yellow' : 'badge-red'
                                )}>
                                  {(step.confidence * 100).toFixed(0)}%
                                </span>
                              )}
                            </div>
                          </div>

                          <p className="text-sm text-[var(--text-secondary)] mb-2">{step.output}</p>

                          {step.error && (
                            <div className="text-xs text-red-500 bg-red-500/10 rounded-lg p-2 mb-2">
                              Error: {step.error}
                            </div>
                          )}

                          {step.fallback && step.fallback_reason && (
                            <div className="text-xs text-yellow-600 bg-yellow-500/10 rounded-lg p-2 mb-2">
                              Fallback: {step.fallback_reason}
                            </div>
                          )}

                          <div className="flex flex-wrap gap-1.5 mt-2">
                            {step.model && (
                              <span className="badge badge-blue text-[10px]">
                                Model: {step.model?.split('/').pop()?.slice(0, 25)}
                              </span>
                            )}
                            {step.provider && (
                              <span className="badge badge-purple text-[10px]">
                                {step.provider}
                              </span>
                            )}
                            {step.guardrails_checked?.map((g: string, j: number) => (
                              <span key={j} className="badge badge-green text-[10px]">✓ {g}</span>
                            ))}
                            {step.guardrails_triggered?.map((g: string, j: number) => (
                              <span key={j} className="badge badge-yellow text-[10px]">⚡ {g}</span>
                            ))}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="glass-card p-12 rounded-xl text-center">
                <div className="text-4xl mb-4">📋</div>
                <h3 className="text-lg font-bold mb-2">Select a query to view its audit trail</h3>
                <p className="text-sm text-[var(--text-muted)]">Every AI decision is logged with inputs, reasoning, confidence, and sources. Click a query on the left to explore.</p>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
