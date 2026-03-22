'use client';
import React from 'react';
import { WorkflowLog } from '../hooks/useWebSocket';
import { User, Star, Briefcase } from 'lucide-react';

export function CandidateCards({ logs }: { logs: WorkflowLog[] }) {
  // Get scored candidates from the Decision agent's success log
  const decisionLog = logs.find(
    (l) => l.step === 'Decision' && l.status === 'success' && l.data?.scored_candidates
  );

  if (!decisionLog) return null;

  const candidates = decisionLog.data.scored_candidates || [];
  if (candidates.length === 0) return null;

  return (
    <div className="glass-card rounded-2xl p-5">
      <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider flex items-center gap-2 mb-4">
        <User size={14} />
        Candidates Scored
        <span className="text-[10px] font-mono text-zinc-600 ml-auto">{candidates.length} matched</span>
      </h2>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-2">
        {candidates.map((c: any, i: number) => {
          const score = c.score ?? 0;
          const scoreColor =
            score >= 80 ? 'text-emerald-400 border-emerald-500/20 bg-emerald-500/5'
            : score >= 60 ? 'text-blue-400 border-blue-500/20 bg-blue-500/5'
            : 'text-zinc-400 border-zinc-700 bg-zinc-900/50';

          return (
            <div
              key={c.id || i}
              className="p-3 rounded-xl border border-zinc-800/50 bg-zinc-900/30 animate-fade-in"
              style={{ animationDelay: `${i * 80}ms` }}
            >
              <div className="flex items-center justify-between mb-2">
                <div className="w-7 h-7 rounded-full bg-zinc-800 flex items-center justify-center">
                  <User size={12} className="text-zinc-400" />
                </div>
                <div className={`text-sm font-bold px-1.5 py-0.5 rounded border ${scoreColor} tabular-nums`}>
                  {score}
                </div>
              </div>
              <p className="text-[11px] font-semibold text-zinc-200 truncate">
                {c.name || 'Unknown'}
              </p>
              <p className="text-[10px] text-zinc-600 truncate flex items-center gap-1 mt-0.5">
                <Briefcase size={9} />
                {c.current_role || 'N/A'}
              </p>
              {c.reasoning && (
                <p className="text-[9px] text-zinc-600 mt-1.5 leading-relaxed line-clamp-2">
                  {c.reasoning}
                </p>
              )}
              {c.skills && (
                <div className="flex flex-wrap gap-0.5 mt-1.5">
                  {(c.skills || []).slice(0, 3).map((s: string, si: number) => (
                    <span key={si} className="text-[8px] px-1 py-0.5 rounded bg-zinc-800 text-zinc-500">
                      {s}
                    </span>
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
