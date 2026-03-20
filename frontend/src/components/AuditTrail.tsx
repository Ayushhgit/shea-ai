'use client';
import React, { useEffect, useState } from 'react';
import { ClipboardList, CheckCircle2, XCircle, Wrench } from 'lucide-react';

interface AuditEntry {
  step: string;
  status: string;
  timestamp: string;
  reason?: string;
  diagnosis?: string;
  action_taken?: string;
  new_strategy?: string;
  result?: string;
  severity?: string;
  confidence_score?: number;
  metrics?: Record<string, any>;
}

export function AuditTrail({ workflowId }: { workflowId: string | null }) {
  const [trail, setTrail] = useState<AuditEntry[]>([]);

  useEffect(() => {
    if (!workflowId) return;
    const fetchAudit = async () => {
      try {
        const res = await fetch(`http://localhost:8000/audit/${workflowId}`);
        const data = await res.json();
        setTrail(data.audit_trail || []);
      } catch (e) {
        console.error('Audit fetch error:', e);
      }
    };
    fetchAudit();
    const interval = setInterval(fetchAudit, 2000);
    return () => clearInterval(interval);
  }, [workflowId]);

  if (!workflowId || trail.length === 0) {
    return (
      <div className="glass-card rounded-2xl p-6 flex flex-col items-center justify-center min-h-[160px]">
        <div className="w-10 h-10 rounded-full border border-zinc-800 flex items-center justify-center mb-3">
          <ClipboardList size={16} className="text-zinc-600" />
        </div>
        <p className="text-[11px] text-zinc-700">Audit trail will appear here.</p>
      </div>
    );
  }

  return (
    <div className="glass-card rounded-2xl p-5">
      <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider flex items-center gap-2 mb-4">
        <ClipboardList size={14} />
        Audit Trail
      </h2>

      <div className="space-y-2">
        {trail.map((entry, i) => {
          const isFail = entry.status === 'Failed';
          const isFix = entry.status === 'Fix Applied';
          const StatusIcon = isFail ? XCircle : isFix ? Wrench : CheckCircle2;
          const colorClass = isFail ? 'text-red-400' : isFix ? 'text-violet-400' : 'text-emerald-400';
          const borderClass = isFail ? 'border-red-500/10' : isFix ? 'border-violet-500/10' : 'border-emerald-500/10';
          const bgClass = isFail ? 'bg-red-500/[0.02]' : isFix ? 'bg-violet-500/[0.02]' : 'bg-emerald-500/[0.02]';

          return (
            <div
              key={i}
              className={`animate-fade-in p-3 rounded-xl border ${borderClass} ${bgClass} text-[11px]`}
              style={{ animationDelay: `${i * 60}ms` }}
            >
              <div className="flex items-center justify-between mb-1">
                <span className={`font-semibold ${colorClass} flex items-center gap-1.5`}>
                  <StatusIcon size={12} strokeWidth={2} />
                  {entry.step}
                </span>
                <span className={`text-[9px] px-2 py-0.5 rounded border font-mono ${
                  isFail ? 'border-red-500/15 text-red-400/70' : isFix ? 'border-violet-500/15 text-violet-400/70' : 'border-emerald-500/15 text-emerald-400/70'
                }`}>{entry.status}</span>
              </div>

              <div className="text-zinc-500 space-y-0.5 pl-[18px]">
                {entry.reason && <p>Reason: {entry.reason}</p>}
                {entry.diagnosis && <p>Diagnosis: {entry.diagnosis}</p>}
                {entry.action_taken && <p className="text-zinc-300 font-medium">Action: {entry.action_taken}</p>}
                {entry.new_strategy && <p>Strategy: {entry.new_strategy}</p>}
                {entry.result && <p className="text-emerald-400 font-medium">{entry.result}</p>}
                {entry.confidence_score != null && (
                  <p className="text-zinc-600">Confidence: {(entry.confidence_score * 100).toFixed(0)}%</p>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
