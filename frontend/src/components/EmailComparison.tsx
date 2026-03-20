'use client';
import React from 'react';
import { WorkflowLog } from '../hooks/useWebSocket';
import { Mail, ArrowRight, CheckCircle2, XCircle } from 'lucide-react';

export function EmailComparison({ logs }: { logs: WorkflowLog[] }) {
  // Extract execution logs that contain email content
  const emailLogs = logs.filter(
    (l) => l.step === 'Execution' && l.status === 'info' && l.data?.email_subject
  );

  if (emailLogs.length < 1) return null;

  const beforeEmail = emailLogs[0];
  const afterEmail = emailLogs.length > 1 ? emailLogs[emailLogs.length - 1] : null;

  const beforeRate = beforeEmail?.data?.metrics?.response_rate;
  const afterRate = afterEmail?.data?.metrics?.response_rate;

  return (
    <div className="glass-card rounded-2xl p-5">
      <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider flex items-center gap-2 mb-4">
        <Mail size={14} />
        Email Comparison
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {/* Before */}
        <div className="relative">
          <div className="absolute -top-1 left-3 px-2 py-0.5 text-[9px] font-bold uppercase tracking-wider bg-red-500/10 text-red-400 border border-red-500/15 rounded">
            Before
          </div>
          <div className="p-4 pt-5 rounded-xl bg-red-500/[0.02] border border-red-500/10 h-full">
            <div className="flex items-start gap-2 mb-2">
              <XCircle size={14} className="text-red-400 mt-0.5 shrink-0" />
              <div>
                <p className="text-xs font-semibold text-zinc-200 mb-0.5">
                  {beforeEmail.data.email_subject}
                </p>
                <p className="text-[11px] text-zinc-500 leading-relaxed">
                  {beforeEmail.data.email_preview}
                </p>
              </div>
            </div>
            <div className="mt-3 pt-2 border-t border-zinc-800/50 flex items-center justify-between">
              <span className="text-[10px] text-zinc-600">
                Strategy: {beforeEmail.data.metrics?.strategy_used}
              </span>
              {beforeRate != null && (
                <span className="text-[10px] font-mono text-red-400">
                  {(beforeRate * 100).toFixed(0)}% response
                </span>
              )}
            </div>
          </div>
        </div>

        {/* After */}
        {afterEmail ? (
          <div className="relative">
            <div className="absolute -top-1 left-3 px-2 py-0.5 text-[9px] font-bold uppercase tracking-wider bg-emerald-500/10 text-emerald-400 border border-emerald-500/15 rounded">
              After
            </div>
            <div className="p-4 pt-5 rounded-xl bg-emerald-500/[0.02] border border-emerald-500/10 h-full">
              <div className="flex items-start gap-2 mb-2">
                <CheckCircle2 size={14} className="text-emerald-400 mt-0.5 shrink-0" />
                <div>
                  <p className="text-xs font-semibold text-zinc-200 mb-0.5">
                    {afterEmail.data.email_subject}
                  </p>
                  <p className="text-[11px] text-zinc-500 leading-relaxed">
                    {afterEmail.data.email_preview}
                  </p>
                </div>
              </div>
              <div className="mt-3 pt-2 border-t border-zinc-800/50 flex items-center justify-between">
                <span className="text-[10px] text-zinc-600">
                  Strategy: {afterEmail.data.metrics?.strategy_used}
                </span>
                {afterRate != null && (
                  <span className="text-[10px] font-mono text-emerald-400">
                    {(afterRate * 100).toFixed(0)}% response
                  </span>
                )}
              </div>
            </div>
          </div>
        ) : (
          <div className="p-4 rounded-xl border border-zinc-800/30 border-dashed flex items-center justify-center">
            <div className="flex items-center gap-2 text-zinc-700 text-xs">
              <ArrowRight size={12} />
              <span>Healing in progress...</span>
            </div>
          </div>
        )}
      </div>

      {afterEmail?.data?.outcome_reasoning && (
        <p className="mt-3 text-[11px] text-zinc-500 italic border-t border-zinc-800/30 pt-2">
          {afterEmail.data.outcome_reasoning}
        </p>
      )}
    </div>
  );
}
