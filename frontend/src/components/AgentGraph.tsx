'use client';
import React, { useMemo } from 'react';
import { WorkflowLog } from '../hooks/useWebSocket';
import {
  Search,
  Target,
  Zap,
  ShieldCheck,
  Stethoscope,
  Wrench,
  Database,
  Scale,
  CheckCircle2,
  ChevronRight,
} from 'lucide-react';

const AGENTS_ROW_1 = [
  { id: 'Retrieval',  icon: Search,       label: 'Retrieval' },
  { id: 'Decision',   icon: Target,       label: 'Decision' },
  { id: 'Compliance', icon: Scale,        label: 'Compliance' },
  { id: 'Execution',  icon: Zap,          label: 'Execution' },
  { id: 'Critic',     icon: ShieldCheck,  label: 'Critic' },
];

const AGENTS_ROW_2 = [
  { id: 'Diagnosis',  icon: Stethoscope,  label: 'Diagnosis' },
  { id: 'Strategy',   icon: Wrench,       label: 'Strategy' },
  { id: 'Memory',     icon: Database,     label: 'Memory' },
  { id: 'Verification', icon: CheckCircle2, label: 'Verify' },
];

const ALL_AGENTS = [...AGENTS_ROW_1, ...AGENTS_ROW_2];

export function AgentGraph({ logs }: { logs: WorkflowLog[] }) {
  const activeStep = logs.length > 0 ? logs[logs.length - 1].step : null;
  const lastStatus = logs.length > 0 ? logs[logs.length - 1].status : null;
  const isFailed = lastStatus === 'failure';
  const isFinished = activeStep === 'Pipeline Finished' && lastStatus === 'success';

  const visitedAgents = useMemo(() => {
    const visited = new Set<string>();
    logs.forEach((l) => visited.add(l.step));
    return visited;
  }, [logs]);

  // Count total agents reached
  const agentCount = ALL_AGENTS.filter((a) => visitedAgents.has(a.id)).length;

  const renderAgent = (agent: typeof ALL_AGENTS[0], isActive: boolean, isVisited: boolean) => {
    const Icon = agent.icon;

    let borderColor = 'border-zinc-800';
    let textColor = 'text-zinc-600';
    let bgColor = 'bg-transparent';
    let glowClass = '';

    if (isActive && isFailed) {
      borderColor = 'border-red-500/50';
      textColor = 'text-red-400';
      bgColor = 'bg-red-500/5';
      glowClass = 'animate-pulse-glow-red';
    } else if (isActive) {
      borderColor = 'border-blue-500/50';
      textColor = 'text-blue-400';
      bgColor = 'bg-blue-500/5';
      glowClass = 'animate-pulse-glow';
    } else if (isVisited) {
      borderColor = 'border-emerald-500/20';
      textColor = 'text-emerald-500/60';
      bgColor = 'bg-emerald-500/[0.02]';
    }

    return (
      <div
        className={`
          agent-node relative flex flex-col items-center justify-center
          w-[78px] h-[66px] rounded-xl border ${borderColor} ${bgColor} ${glowClass}
          transition-all duration-300 ${isActive ? 'scale-105' : ''}
        `}
      >
        <Icon size={16} className={`mb-1 ${textColor}`} strokeWidth={1.5} />
        <span className={`text-[9px] font-medium tracking-wide ${textColor}`}>
          {agent.label}
        </span>
        {isActive && (
          <span className="absolute -top-1 -right-1 flex h-2 w-2">
            <span className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${isFailed ? 'bg-red-400' : 'bg-blue-400'}`} />
            <span className={`relative inline-flex rounded-full h-2 w-2 ${isFailed ? 'bg-red-500' : 'bg-blue-500'}`} />
          </span>
        )}
      </div>
    );
  };

  return (
    <div className="glass-card rounded-2xl p-5">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider">Agent Graph</h2>
        <div className="flex items-center gap-2">
          {agentCount > 0 && (
            <span className="text-[9px] font-mono text-zinc-600">
              {agentCount}/{ALL_AGENTS.length}
            </span>
          )}
          {activeStep && activeStep !== 'Pipeline Started' && activeStep !== 'Pipeline Finished' && (
            <span className={`text-[10px] font-mono px-2 py-0.5 rounded border ${
              isFailed
                ? 'border-red-500/20 text-red-400 bg-red-500/5'
                : 'border-blue-500/20 text-blue-400 bg-blue-500/5'
            }`}>
              {activeStep}
            </span>
          )}
          {isFinished && (
            <span className="text-[10px] font-mono px-2 py-0.5 rounded border border-emerald-500/20 text-emerald-400 bg-emerald-500/5">
              Complete
            </span>
          )}
        </div>
      </div>

      {/* Row 1: Main pipeline */}
      <div className="flex items-center justify-center gap-1 mb-2">
        {AGENTS_ROW_1.map((agent, i) => (
          <React.Fragment key={agent.id}>
            {renderAgent(agent, activeStep === agent.id, visitedAgents.has(agent.id))}
            {i < AGENTS_ROW_1.length - 1 && (
              <ChevronRight size={12} className="text-zinc-800 shrink-0" />
            )}
          </React.Fragment>
        ))}
      </div>

      {/* Row 2: Healing + verification pipeline */}
      <div className="flex items-center justify-center gap-1">
        {AGENTS_ROW_2.map((agent, i) => (
          <React.Fragment key={agent.id}>
            {renderAgent(agent, activeStep === agent.id, visitedAgents.has(agent.id))}
            {i < AGENTS_ROW_2.length - 1 && (
              <ChevronRight size={12} className="text-zinc-800 shrink-0" />
            )}
          </React.Fragment>
        ))}
      </div>
    </div>
  );
}
