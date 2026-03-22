'use client';
import React, { useRef, useEffect } from 'react';
import { WorkflowLog } from '../hooks/useWebSocket';
import {
  CheckCircle2,
  XCircle,
  AlertTriangle,
  ArrowRight,
  ChevronDown,
} from 'lucide-react';

const STATUS_CONFIG: Record<string, { icon: React.ElementType; border: string; badge: string; color: string }> = {
  success: { icon: CheckCircle2,   border: 'border-emerald-500/15', badge: 'text-emerald-400 bg-emerald-500/5 border-emerald-500/15', color: 'text-emerald-400' },
  failure: { icon: XCircle,        border: 'border-red-500/15',     badge: 'text-red-400 bg-red-500/5 border-red-500/15',             color: 'text-red-400' },
  warning: { icon: AlertTriangle,  border: 'border-amber-500/15',   badge: 'text-amber-400 bg-amber-500/5 border-amber-500/15',      color: 'text-amber-400' },
  info:    { icon: ArrowRight,     border: 'border-blue-500/15',    badge: 'text-blue-400 bg-blue-500/5 border-blue-500/15',          color: 'text-blue-400' },
};

export function WorkflowTimeline({ logs }: { logs: WorkflowLog[] }) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (el) {
      el.scrollTop = el.scrollHeight;
    }
  }, [logs.length]);

  return (
    <div className="glass-card rounded-2xl p-5 h-full flex flex-col">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider">Timeline</h2>
        <span className="text-[10px] font-mono text-zinc-600 tabular-nums">{logs.length} events</span>
      </div>

      <div ref={containerRef} className="flex-1 overflow-y-auto custom-scrollbar space-y-0.5 pr-1">
        {logs.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-zinc-700">
            <div className="w-8 h-8 rounded-full border border-zinc-800 flex items-center justify-center mb-3">
              <ArrowRight size={14} className="text-zinc-600" />
            </div>
            <p className="text-xs">Waiting for workflow</p>
          </div>
        )}

        {logs.map((log, index) => {
          const cfg = STATUS_CONFIG[log.status] || STATUS_CONFIG.info;
          const StatusIcon = cfg.icon;
          const showData = log.data && !['Pipeline Started'].includes(log.step);

          return (
            <div
              key={index}
              className={`animate-slide-in border-l ${cfg.border} pl-3 py-2`}
              style={{ animationDelay: `${Math.min(index * 20, 200)}ms` }}
            >
              <div className="flex items-center gap-1.5 mb-1">
                <StatusIcon size={12} className={cfg.color} strokeWidth={2} />
                <span className={`text-[10px] font-semibold px-1.5 py-0.5 rounded border ${cfg.badge}`}>
                  {log.step}
                </span>
                {log.timestamp && (
                  <span className="text-[9px] text-zinc-700 font-mono ml-auto tabular-nums">
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </span>
                )}
              </div>

              <p className="text-[12px] text-zinc-400 leading-relaxed whitespace-pre-line pl-[18px]">
                {typeof log.message === 'string' ? log.message : JSON.stringify(log.message)}
              </p>

              {showData && (
                <details className="mt-1 pl-[18px]">
                  <summary className="text-[10px] text-zinc-600 cursor-pointer hover:text-zinc-400 transition-colors select-none flex items-center gap-1">
                    <ChevronDown size={10} /> Details
                  </summary>
                  <pre className="mt-1 text-[10px] text-zinc-600 bg-zinc-950 p-2 rounded-lg overflow-x-auto border border-zinc-800/60 font-mono leading-relaxed">
                    {JSON.stringify(log.data, null, 2)}
                  </pre>
                </details>
              )}
            </div>
          );
        })}

      </div>
    </div>
  );
}
