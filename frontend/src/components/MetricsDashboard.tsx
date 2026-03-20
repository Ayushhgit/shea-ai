'use client';
import React, { useEffect, useState } from 'react';
import { WorkflowLog } from '../hooks/useWebSocket';
import { BarChart3, TrendingUp, ArrowRight } from 'lucide-react';

interface Metrics {
  total_attempts: number;
  failures_detected: number;
  fixes_applied: number;
  before_response_rate: number | null;
  after_response_rate: number | null;
  before_interviews: number | null;
  after_interviews: number | null;
}

export function MetricsDashboard({
  workflowId,
  logs,
}: {
  workflowId: string | null;
  logs: WorkflowLog[];
}) {
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const isFinished = logs.some((l) => l.step === 'Pipeline Finished');

  useEffect(() => {
    if (!workflowId) return;
    const fetchMetrics = async () => {
      try {
        const res = await fetch(`http://localhost:8000/metrics/${workflowId}`);
        const data = await res.json();
        setMetrics(data.metrics);
      } catch (e) {
        console.error('Metrics fetch error:', e);
      }
    };
    fetchMetrics();
    const interval = setInterval(fetchMetrics, 1500);
    return () => clearInterval(interval);
  }, [workflowId, logs.length]);

  const pctFmt = (v: number | null | undefined) =>
    v != null ? `${(v * 100).toFixed(0)}%` : '--';

  return (
    <div className="glass-card rounded-2xl p-5">
      <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider flex items-center gap-2 mb-5">
        <BarChart3 size={14} />
        Metrics
      </h2>

      {/* Stat cards */}
      <div className="grid grid-cols-3 gap-2 mb-5">
        <div className="metric-card">
          <div className="text-[9px] uppercase tracking-widest text-zinc-600 font-semibold mb-1">Attempts</div>
          <div className="text-xl font-bold text-zinc-100 tabular-nums">{metrics?.total_attempts ?? '--'}</div>
        </div>
        <div className="metric-card" style={{ borderColor: 'rgba(239,68,68,0.1)' }}>
          <div className="text-[9px] uppercase tracking-widest text-red-500/70 font-semibold mb-1">Failures</div>
          <div className="text-xl font-bold text-red-400 tabular-nums">{metrics?.failures_detected ?? '--'}</div>
        </div>
        <div className="metric-card" style={{ borderColor: 'rgba(34,197,94,0.1)' }}>
          <div className="text-[9px] uppercase tracking-widest text-emerald-500/70 font-semibold mb-1">Fixes</div>
          <div className="text-xl font-bold text-emerald-400 tabular-nums">{metrics?.fixes_applied ?? '--'}</div>
        </div>
      </div>

      {/* Before vs After */}
      {isFinished && metrics?.before_response_rate != null && metrics?.after_response_rate != null ? (
        <div className="animate-fade-in space-y-3">
          <h3 className="text-[10px] font-semibold uppercase tracking-wider text-zinc-600 mb-2 flex items-center gap-1.5">
            <TrendingUp size={11} />
            Recovery Impact
          </h3>

          {/* Response Rate */}
          <div>
            <div className="flex justify-between text-[11px] mb-1.5">
              <span className="text-zinc-500">Response Rate</span>
              <span className="font-mono tabular-nums">
                <span className="text-red-400/80">{pctFmt(metrics.before_response_rate)}</span>
                <ArrowRight size={10} className="inline mx-1 text-zinc-700" />
                <span className="text-emerald-400 font-semibold">{pctFmt(metrics.after_response_rate)}</span>
              </span>
            </div>
            <div className="h-1.5 rounded-full bg-zinc-900 overflow-hidden relative">
              <div
                className="absolute inset-y-0 left-0 bg-red-500/30 rounded-full"
                style={{ width: `${Math.min((metrics.before_response_rate ?? 0) * 100 * 2.5, 100)}%` }}
              />
              <div
                className="absolute inset-y-0 left-0 bg-emerald-500 rounded-full transition-all duration-1000"
                style={{ width: `${Math.min((metrics.after_response_rate ?? 0) * 100 * 2.5, 100)}%` }}
              />
            </div>
          </div>

          {/* Interviews */}
          {metrics.before_interviews != null && metrics.after_interviews != null && (
            <div>
              <div className="flex justify-between text-[11px] mb-1.5">
                <span className="text-zinc-500">Interviews</span>
                <span className="font-mono tabular-nums">
                  <span className="text-red-400/80">{metrics.before_interviews}</span>
                  <ArrowRight size={10} className="inline mx-1 text-zinc-700" />
                  <span className="text-emerald-400 font-semibold">{metrics.after_interviews}</span>
                </span>
              </div>
              <div className="h-1.5 rounded-full bg-zinc-900 overflow-hidden relative">
                <div
                  className="absolute inset-y-0 left-0 bg-red-500/30 rounded-full"
                  style={{ width: `${Math.min((metrics.before_interviews / 8) * 100, 100)}%` }}
                />
                <div
                  className="absolute inset-y-0 left-0 bg-emerald-500 rounded-full transition-all duration-1000"
                  style={{ width: `${Math.min((metrics.after_interviews / 8) * 100, 100)}%` }}
                />
              </div>
            </div>
          )}

          {/* Improvement */}
          {metrics.before_response_rate > 0 && (
            <div className="flex justify-center pt-1">
              <span className="text-[10px] font-semibold px-3 py-1 rounded-md bg-emerald-500/5 border border-emerald-500/15 text-emerald-400 flex items-center gap-1">
                <TrendingUp size={10} />
                {(((metrics.after_response_rate! - metrics.before_response_rate) / metrics.before_response_rate) * 100).toFixed(0)}% improvement
              </span>
            </div>
          )}
        </div>
      ) : (
        <p className="text-[11px] text-zinc-700 text-center">
          {workflowId ? 'Calculating…' : 'Start a workflow to see metrics.'}
        </p>
      )}
    </div>
  );
}
