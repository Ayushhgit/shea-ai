'use client';
import { useState } from 'react';
import { useWebSocket } from '../hooks/useWebSocket';
import { AgentGraph } from '../components/AgentGraph';
import { SelfHealingLoop } from '../components/SelfHealingLoop';
import { WorkflowTimeline } from '../components/WorkflowTimeline';
import { WhyPanel } from '../components/WhyPanel';
import { MetricsDashboard } from '../components/MetricsDashboard';
import { EmailComparison } from '../components/EmailComparison';
import { CandidateCards } from '../components/CandidateCards';
import { AuditTrail } from '../components/AuditTrail';
import { Play, Loader2, Wifi, WifiOff, Cpu, ArrowRight, RotateCcw, Shield } from 'lucide-react';

export default function Home() {
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const { messages, isConnected, clearMessages } = useWebSocket('ws://localhost:8000/ws');
  const [isStarting, setIsStarting] = useState(false);
  const hasStarted = messages.length > 0;
  const isFinished = messages.some((m) => m.step === 'Pipeline Finished');

  const startWorkflow = async () => {
    setIsStarting(true);
    clearMessages();
    setWorkflowId(null);
    try {
      const res = await fetch('http://localhost:8000/start-workflow', { method: 'POST' });
      const data = await res.json();
      setWorkflowId(data.workflow_id);
    } catch (e) {
      console.error('Failed to start workflow:', e);
    } finally {
      setIsStarting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#09090b]">
      {/* ── Header ──────────────────────────────────────────────── */}
      <header className="sticky top-0 z-50 border-b border-zinc-800/40 bg-[#09090b]/80 backdrop-blur-xl">
        <div className="max-w-[1440px] mx-auto px-4 md:px-8 py-3 flex justify-between items-center">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-white/[0.04] border border-white/[0.06] flex items-center justify-center">
              <Shield size={16} className="text-zinc-300" />
            </div>
            <div>
              <div className="flex items-baseline gap-2">
                <h1 className="text-base font-bold text-white tracking-tight">SHEA</h1>
                <span className="text-[8px] font-mono uppercase tracking-[0.2em] text-zinc-600">v1.0</span>
              </div>
              <p className="text-[10px] text-zinc-600 -mt-0.5 hidden sm:block">
                Self-Healing Enterprise Agent
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="flex items-center gap-1.5 text-[10px] text-zinc-500 mr-1">
              {isConnected ? (
                <><Wifi size={11} className="text-emerald-500" /><span className="text-emerald-500/70 hidden sm:inline">Live</span></>
              ) : (
                <><WifiOff size={11} className="text-red-500" /><span className="text-red-500/70 hidden sm:inline">Offline</span></>
              )}
            </div>

            <button
              onClick={startWorkflow}
              disabled={!isConnected || isStarting}
              className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg text-[11px] font-semibold transition-all duration-150 disabled:opacity-30 disabled:cursor-not-allowed bg-white text-zinc-900 hover:bg-zinc-200 active:scale-[0.97]"
            >
              {isStarting ? (
                <><Loader2 size={12} className="animate-spin" /> Starting</>
              ) : (
                <><Play size={12} /> Run Pipeline</>
              )}
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-[1440px] mx-auto px-4 md:px-8 py-6">
        {/* ── Hero (only when no workflow) ───────────────────────── */}
        {!hasStarted && (
          <div className="animate-fade-in mb-8">
            <div className="text-center py-16 max-w-2xl mx-auto">
              <div className="w-16 h-16 rounded-2xl bg-white/[0.02] border border-white/[0.06] flex items-center justify-center mx-auto mb-6">
                <Cpu size={28} className="text-zinc-400" />
              </div>
              <h2 className="text-2xl font-bold text-white mb-3 tracking-tight">
                Autonomous Self-Healing Pipeline
              </h2>
              <p className="text-sm text-zinc-500 leading-relaxed mb-8 max-w-lg mx-auto">
                SHEA executes a multi-agent hiring workflow, detects failures in real-time,
                diagnoses root causes using LLM reasoning, generates corrective strategies,
                and autonomously re-executes until success.
              </p>

              <div className="flex items-center justify-center gap-6 text-zinc-600 text-[11px]">
                {['Execute', 'Evaluate', 'Diagnose', 'Fix', 'Re-Execute'].map((step, i) => (
                  <div key={step} className="flex items-center gap-2">
                    <span className="w-5 h-5 rounded-full border border-zinc-700 flex items-center justify-center text-[9px] font-mono text-zinc-500">
                      {i + 1}
                    </span>
                    <span>{step}</span>
                    {i < 4 && <ArrowRight size={10} className="text-zinc-800 ml-1" />}
                  </div>
                ))}
              </div>

              <div className="mt-10 flex justify-center gap-4 text-[10px]">
                <div className="px-3 py-1.5 rounded-md bg-zinc-900 border border-zinc-800 text-zinc-400 flex items-center gap-1.5">
                  <Cpu size={10} /> 7 Autonomous Agents
                </div>
                <div className="px-3 py-1.5 rounded-md bg-zinc-900 border border-zinc-800 text-zinc-400 flex items-center gap-1.5">
                  <RotateCcw size={10} /> Self-Healing Loop
                </div>
                <div className="px-3 py-1.5 rounded-md bg-zinc-900 border border-zinc-800 text-zinc-400 flex items-center gap-1.5">
                  <Shield size={10} /> LLM-Powered Reasoning
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ── Main Dashboard Grid ───────────────────────────────── */}
        {hasStarted && (
          <div className="animate-fade-in">
            {/* Top row: Agent Graph + Self-Healing Loop */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 mb-5">
              <div className="lg:col-span-8">
                <AgentGraph logs={messages} />
              </div>
              <div className="lg:col-span-4">
                <SelfHealingLoop logs={messages} />
              </div>
            </div>

            {/* Candidates row */}
            <div className="mb-5">
              <CandidateCards logs={messages} />
            </div>

            {/* Email comparison */}
            <div className="mb-5">
              <EmailComparison logs={messages} />
            </div>

            {/* Middle row: Reasoning + Metrics */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 mb-5">
              <div className="lg:col-span-4">
                <WhyPanel logs={messages} />
              </div>
              <div className="lg:col-span-4">
                <MetricsDashboard workflowId={workflowId} logs={messages} />
              </div>
              <div className="lg:col-span-4">
                <AuditTrail workflowId={workflowId} />
              </div>
            </div>

            {/* Full-width Timeline */}
            <div className="h-[400px]">
              <WorkflowTimeline logs={messages} />
            </div>
          </div>
        )}
      </main>

      {/* ── Footer ──────────────────────────────────────────────── */}
      <footer className="max-w-[1440px] mx-auto px-4 md:px-8 py-4 border-t border-zinc-800/20 flex justify-between items-center text-[9px] text-zinc-700">
        <span>SHEA · Self-Healing Enterprise Agent</span>
        <span className="font-mono tabular-nums">
          {workflowId ? workflowId.slice(0, 8) : 'No active pipeline'}
        </span>
      </footer>
    </div>
  );
}
