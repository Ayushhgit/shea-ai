'use client';
import React from 'react';
import { WorkflowLog } from '../hooks/useWebSocket';
import { AlertOctagon, Microscope, Lightbulb, Tag, ArrowUpRight } from 'lucide-react';

export function WhyPanel({ logs }: { logs: WorkflowLog[] }) {
  const diagnosisLogs = logs.filter(l => l.step === 'Diagnosis' && l.data);
  const strategyLogs = logs.filter(l => l.step === 'Strategy' && l.data);
  const criticFailures = logs.filter(l => l.step === 'Critic' && l.status === 'failure');

  const hasDiagnosis = diagnosisLogs.length > 0;
  const hasStrategy = strategyLogs.length > 0;
  const hasFailure = criticFailures.length > 0;

  if (!hasDiagnosis && !hasStrategy && !hasFailure) {
    return (
      <div className="glass-card rounded-2xl p-6 flex flex-col items-center justify-center min-h-[200px]">
        <div className="w-10 h-10 rounded-full border border-zinc-800 flex items-center justify-center mb-3">
          <Microscope size={16} className="text-zinc-600" />
        </div>
        <h2 className="text-xs font-semibold text-zinc-500 mb-1">Reasoning</h2>
        <p className="text-[11px] text-zinc-700 text-center leading-relaxed">
          System reasoning will appear<br />when an issue is detected.
        </p>
      </div>
    );
  }

  return (
    <div className="glass-card rounded-2xl p-5 space-y-3">
      <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider flex items-center gap-2">
        <Microscope size={14} />
        Reasoning
      </h2>

      {/* Failure Signals */}
      {hasFailure && criticFailures.map((c, i) => (
        <div key={`crit-${i}`} className="animate-fade-in p-3 rounded-xl bg-red-500/[0.03] border border-red-500/10">
          <div className="flex items-center gap-1.5 mb-1.5">
            <AlertOctagon size={12} className="text-red-400" strokeWidth={2} />
            <span className="text-[10px] font-bold text-red-400 uppercase tracking-wide">Failure Signal</span>
            {c.data?.severity && (
              <span className={`text-[9px] px-1.5 py-0.5 rounded font-mono uppercase ml-auto ${
                c.data.severity === 'critical' ? 'bg-red-500/10 text-red-300 border border-red-500/15' : 'bg-amber-500/10 text-amber-300 border border-amber-500/15'
              }`}>{c.data.severity}</span>
            )}
          </div>
          <p className="text-[11px] text-zinc-400 leading-relaxed">
            {c.data?.failure_signals?.join(' · ') || c.message}
          </p>
        </div>
      ))}

      {/* Diagnosis */}
      {hasDiagnosis && diagnosisLogs.map((d, i) => (
        <div key={`diag-${i}`} className="animate-fade-in p-3 rounded-xl bg-amber-500/[0.03] border border-amber-500/10">
          <div className="flex items-center gap-1.5 mb-1.5">
            <Microscope size={12} className="text-amber-400" strokeWidth={2} />
            <span className="text-[10px] font-bold text-amber-400 uppercase tracking-wide">Root Cause</span>
          </div>
          <p className="text-xs font-semibold text-zinc-200 mb-1">{d.data?.root_cause}</p>
          <p className="text-[11px] text-zinc-500 leading-relaxed">{d.data?.explanation}</p>
          {d.data?.contributing_factors?.length > 0 && (
            <div className="mt-2 flex flex-wrap gap-1">
              {d.data.contributing_factors.map((f: string, fi: number) => (
                <span key={fi} className="text-[9px] px-2 py-0.5 rounded-md bg-zinc-900 text-zinc-500 border border-zinc-800 flex items-center gap-1">
                  <Tag size={8} /> {f}
                </span>
              ))}
            </div>
          )}
        </div>
      ))}

      {/* Strategy Fix */}
      {hasStrategy && strategyLogs.map((s, i) => (
        <div key={`strat-${i}`} className="animate-fade-in p-3 rounded-xl bg-violet-500/[0.03] border border-violet-500/10">
          <div className="flex items-center gap-1.5 mb-1.5">
            <Lightbulb size={12} className="text-violet-400" strokeWidth={2} />
            <span className="text-[10px] font-bold text-violet-400 uppercase tracking-wide">Fix Applied</span>
          </div>
          <p className="text-xs font-semibold text-zinc-200 mb-1.5">{s.data?.action_taken}</p>
          <div className="space-y-0.5">
            <p className="text-[11px] text-zinc-500">
              <span className="text-zinc-600">Strategy:</span> {s.data?.new_strategy}
            </p>
            {s.data?.expected_improvement && (
              <p className="text-[11px] text-zinc-500 flex items-center gap-1">
                <ArrowUpRight size={10} className="text-emerald-500" />
                {s.data.expected_improvement}
              </p>
            )}
            {s.data?.rationale && (
              <p className="text-[11px] text-zinc-600 italic mt-1">{s.data.rationale}</p>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
