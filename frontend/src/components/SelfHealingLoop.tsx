'use client';
import React, { useMemo } from 'react';
import { WorkflowLog } from '../hooks/useWebSocket';

// The 8 phases of the self-healing lifecycle in order
const PHASES = [
  { key: 'Match',     label: 'Match',     color: '#6366f1', steps: ['Retrieval'] },
  { key: 'Score',     label: 'Score',     color: '#3b82f6', steps: ['Decision'] },
  { key: 'Comply',    label: 'Comply',    color: '#06b6d4', steps: ['Compliance'] },
  { key: 'Execute',   label: 'Execute',   color: '#8b5cf6', steps: ['Execution'] },
  { key: 'Review',    label: 'Review',    color: '#f97316', steps: ['Critic'] },
  { key: 'Fix',       label: 'Fix',       color: '#ef4444', steps: ['Diagnosis', 'Strategy'] },
  { key: 'Verify',    label: 'Verify',    color: '#22c55e', steps: ['Verification'] },
  { key: 'Learn',     label: 'Learn',     color: '#a855f7', steps: ['Memory'] },
];

export function SelfHealingLoop({ logs }: { logs: WorkflowLog[] }) {
  const activePhase = useMemo(() => {
    if (logs.length === 0) return -1;
    const lastStep = logs[logs.length - 1].step;
    // Find matching phase
    for (let i = PHASES.length - 1; i >= 0; i--) {
      if (PHASES[i].steps.includes(lastStep)) return i;
    }
    return -1;
  }, [logs]);

  const visitedPhases = useMemo(() => {
    const visited = new Set<string>();
    logs.forEach((l) => {
      PHASES.forEach((p) => {
        if (p.steps.includes(l.step)) visited.add(p.key);
      });
    });
    return visited;
  }, [logs]);

  const hasFailure = logs.some((l) => l.step === 'Critic' && l.status === 'failure');
  const isFinished = logs.some((l) => l.step === 'Pipeline Finished' && l.status === 'success');
  const attemptCount = logs.filter((l) => l.step === 'Execution' && l.status === 'info' && l.data?.email_subject).length;

  // SVG layout constants
  const cx = 120, cy = 120, r = 85;
  const phaseCount = PHASES.length;

  return (
    <div className="glass-card rounded-2xl p-5">
      <div className="flex items-center justify-between mb-2">
        <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider">
          Self-Healing Loop
        </h2>
        {attemptCount > 0 && (
          <span className="text-[10px] font-mono text-zinc-600">
            Cycle {attemptCount}
          </span>
        )}
      </div>

      <div className="flex justify-center">
        <svg width="240" height="240" viewBox="0 0 240 240">
          {/* Background circle */}
          <circle cx={cx} cy={cy} r={r} fill="none" stroke="#27272a" strokeWidth="2" strokeDasharray="4 4" />

          {/* Center label */}
          <text x={cx} y={cy - 6} textAnchor="middle" className="fill-zinc-600 text-[9px] font-mono uppercase tracking-widest">
            {isFinished ? 'HEALED' : hasFailure ? 'HEALING' : 'READY'}
          </text>
          <text x={cx} y={cy + 10} textAnchor="middle" className="fill-zinc-500 text-[7px] font-mono">
            {isFinished ? `${attemptCount} attempt${attemptCount !== 1 ? 's' : ''}` : ''}
          </text>

          {/* Phase nodes around the circle */}
          {PHASES.map((phase, i) => {
            const angle = (i / phaseCount) * Math.PI * 2 - Math.PI / 2;
            const x = cx + r * Math.cos(angle);
            const y = cy + r * Math.sin(angle);
            const isActive = i === activePhase;
            const isVisited = visitedPhases.has(phase.key);

            // Connector line to next phase
            const nextI = (i + 1) % phaseCount;
            const nextAngle = (nextI / phaseCount) * Math.PI * 2 - Math.PI / 2;
            const nx = cx + r * Math.cos(nextAngle);
            const ny = cy + r * Math.sin(nextAngle);

            // Arc path between nodes
            const midAngle = ((i + 0.5) / phaseCount) * Math.PI * 2 - Math.PI / 2;
            const mx = cx + (r + 5) * Math.cos(midAngle);
            const my = cy + (r + 5) * Math.sin(midAngle);

            return (
              <g key={phase.key}>
                {/* Connector arc */}
                <path
                  d={`M ${x} ${y} Q ${mx} ${my} ${nx} ${ny}`}
                  fill="none"
                  stroke={isVisited ? phase.color + '40' : '#27272a'}
                  strokeWidth="1.5"
                  strokeDasharray={isVisited ? 'none' : '3 3'}
                />

                {/* Node background */}
                <circle
                  cx={x} cy={y} r={isActive ? 22 : 18}
                  fill={isActive ? phase.color + '15' : isVisited ? phase.color + '08' : '#0c0c0f'}
                  stroke={isActive ? phase.color : isVisited ? phase.color + '40' : '#27272a'}
                  strokeWidth={isActive ? 2 : 1}
                  className="transition-all duration-300"
                />

                {/* Active pulse */}
                {isActive && (
                  <circle
                    cx={x} cy={y} r={22}
                    fill="none"
                    stroke={phase.color}
                    strokeWidth="1"
                    opacity="0.4"
                  >
                    <animate attributeName="r" from="22" to="30" dur="1.5s" repeatCount="indefinite" />
                    <animate attributeName="opacity" from="0.4" to="0" dur="1.5s" repeatCount="indefinite" />
                  </circle>
                )}

                {/* Label */}
                <text
                  x={x} y={y + 1}
                  textAnchor="middle"
                  dominantBaseline="middle"
                  className={`text-[8px] font-semibold ${
                    isActive ? 'fill-white' : isVisited ? 'fill-zinc-300' : 'fill-zinc-600'
                  }`}
                >
                  {phase.label}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      {/* Status message */}
      <div className="text-center mt-1">
        {isFinished && (
          <p className="text-[11px] text-emerald-400 font-medium">
            Pipeline self-healed successfully
          </p>
        )}
        {!isFinished && hasFailure && (
          <p className="text-[11px] text-amber-400 font-medium animate-pulse">
            Autonomous healing in progress...
          </p>
        )}
        {!isFinished && !hasFailure && logs.length === 0 && (
          <p className="text-[11px] text-zinc-600">
            Start a workflow to observe the loop
          </p>
        )}
      </div>
    </div>
  );
}
