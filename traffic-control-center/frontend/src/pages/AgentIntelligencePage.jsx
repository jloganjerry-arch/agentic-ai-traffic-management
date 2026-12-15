import React, { useState, useMemo } from 'react';
import {
  Eye,
  LineChart,
  Sliders,
  ShieldAlert,
  ShieldCheck,
  ArrowRight,
  Cpu,
  Terminal,
  GitBranch,
} from 'lucide-react';
import { useAgentStatus } from '../api/queries/useAgentStatus';
import { useAIDecision } from '../api/queries/useAIDecision';
import { useTrafficOverview } from '../api/queries/useTrafficOverview';
import { useApproachData } from '../api/queries/useApproachData';
import { useSignalStatus } from '../api/queries/useSignalStatus';
import { useSystemLogs } from '../api/queries/useSystemLogs';
import { useLogsWebSocket } from '../hooks/useLogsWebSocket';
import { SectionCard } from '../components/layout/SectionCard';
import { StatusBadge } from '../components/layout/StatusBadge';
import { soundEffects } from '../theme/soundEffects';

const AGENT_META = {
  'agent-1': {
    label: 'Monitoring Agent',
    icon: Eye,
    nextAgentId: 'agent-2',
    nextLabel: 'Analysis Agent',
    logSourceMatch: 'Monitoring',
  },
  'agent-2': {
    label: 'Analysis Agent',
    icon: LineChart,
    nextAgentId: 'agent-3',
    nextLabel: 'Optimization Agent',
    logSourceMatch: 'Analysis',
  },
  'agent-3': {
    label: 'Optimization Agent',
    icon: Sliders,
    nextAgentId: 'agent-4',
    nextLabel: 'Supervisor Agent',
    logSourceMatch: 'Optimization',
  },
  'agent-4': {
    label: 'Supervisor Agent',
    icon: ShieldAlert,
    nextAgentId: 'agent-5',
    nextLabel: 'Safety Agent',
    logSourceMatch: 'Supervisor',
  },
  'agent-5': {
    label: 'Safety Agent',
    icon: ShieldCheck,
    nextAgentId: null,
    nextLabel: 'Signal Controller & MQTT Bridge',
    logSourceMatch: 'Safety',
  },
};

export function AgentIntelligencePage() {
  const { data: agentResponse } = useAgentStatus();
  const { data: decision } = useAIDecision();
  const { data: overview } = useTrafficOverview();
  const { data: approachResponse } = useApproachData();
  const { data: signalResponse } = useSignalStatus();
  const { data: initialLogs } = useSystemLogs();
  const liveLogs = useLogsWebSocket(Array.isArray(initialLogs) ? initialLogs : []);

  const [selectedId, setSelectedId] = useState('agent-1');

  const agents = agentResponse?.agents || [];
  const approaches = approachResponse?.approaches || [];
  const signals = signalResponse?.signals || [];
  const plan = decision?.plan || {};

  const selectedAgent = agents.find((a) => a.id === selectedId) || agents[0] || {
    id: selectedId,
    name: AGENT_META[selectedId]?.label || 'Agent',
    status: 'UNKNOWN',
  };

  const meta = AGENT_META[selectedAgent.id] || AGENT_META['agent-1'];

  // Construct strictly real input / processing / output / next-agent data from live backend responses
  const inspectorData = useMemo(() => {
    const id = selectedAgent.id;

    if (id === 'agent-1') {
      return {
        input: {
          source: overview?.source || approachResponse?.source || 'sumo_simulation',
          confidence: overview?.confidence || 'exact',
          approaches_count: approaches.length,
          raw_approach_counts: approaches.reduce((acc, a) => {
            acc[a.approach] = `${a.vehicle_count} veh`;
            return acc;
          }, {}),
        },
        processing: [
          selectedAgent.task || 'Reading SUMO Telemetry',
          `Aggregates active vehicle counts (${overview?.total_vehicle_count ?? '—'}), queue lengths (${overview?.total_queue_length_m ?? '—'}m), and emergency flags (${overview?.emergency_vehicle_count ?? 0}).`,
        ],
        output: {
          total_vehicle_count: overview?.total_vehicle_count ?? '—',
          avg_speed_kmh: overview?.avg_speed_kmh ?? '—',
          total_queue_length_m: overview?.total_queue_length_m ?? '—',
          avg_density_veh_km: overview?.avg_density_veh_km ?? '—',
          emergency_vehicle_count: overview?.emergency_vehicle_count ?? 0,
        },
      };
    }

    if (id === 'agent-2') {
      const sorted = [...approaches].sort((a, b) => (b.density || 0) - (a.density || 0));
      const busiest = sorted[0];
      return {
        input: {
          total_vehicles: overview?.total_vehicle_count ?? '—',
          total_queue_m: overview?.total_queue_length_m ?? '—',
          avg_density_veh_km: overview?.avg_density_veh_km ?? '—',
          approach_metrics: approaches.map((a) => ({
            approach: a.approach,
            density: a.density,
            queue_len: a.queue_len,
            status: a.status,
          })),
        },
        processing: [
          selectedAgent.task || 'Calculating Approach Density',
          'Ranks approaches by density & queue length and classifies junction Level of Service (LOS).',
        ],
        output: {
          congestion_level: overview?.current_congestion || '—',
          level_of_service: overview?.level_of_service ? `LOS ${overview.level_of_service}` : '—',
          busiest_approach: busiest ? `${busiest.approach} (${busiest.density} v/km)` : '—',
          throughput_vph: overview?.throughput_vph ?? '—',
        },
      };
    }

    if (id === 'agent-3') {
      return {
        input: {
          congestion_level: overview?.current_congestion || '—',
          signal_mode: plan.signal_mode || overview?.signal_mode || '—',
          approaches: approaches.map((a) => ({
            approach: a.approach,
            vehicles: a.vehicle_count,
            queue_m: a.queue_len,
            density: a.density,
          })),
        },
        processing: [
          selectedAgent.task || 'Computing Green Duration',
          plan.reasoning || 'Weighted multi-factor scoring (Density, Queue, Wait, Count) across approaches.',
        ],
        output: {
          target_approach: decision?.target_approach || plan.target_approach || '—',
          highest_score: plan.highest_score ?? '—',
          approach_scores: plan.approach_scores || {},
          phase_durations: plan.phase_durations || {},
          green_durations: plan.green_durations || {},
        },
      };
    }

    if (id === 'agent-4') {
      return {
        input: {
          proposed_target: decision?.target_approach || plan.target_approach || '—',
          proposed_phase_durations: plan.phase_durations || {},
          proposed_green_durations: plan.green_durations || {},
          active_scenario: overview?.active_scenario || 'normal',
          emergency_count: overview?.emergency_vehicle_count ?? 0,
        },
        processing: [
          selectedAgent.task || 'Validating Policy Constraints',
          'Evaluates regulatory min/max green bounds (10s–90s), starvation prevention, and emergency overrides.',
        ],
        output: {
          decision_id: decision?.decision_id || selectedAgent.decision_id || '—',
          supervisor_status: decision?.supervisor_status || '—',
          action: decision?.action || '—',
          executed_on_hardware: decision?.executed_on_hardware ?? '—',
        },
      };
    }

    // agent-5: Safety Agent
    return {
      input: {
        decision_id: decision?.decision_id || selectedAgent.decision_id || '—',
        safety_mode: decision?.safety_mode || overview?.safety_mode || 'enforced',
        supervisor_status: decision?.supervisor_status || '—',
        target_approach: decision?.target_approach || '—',
        junction_occupancy: overview?.junction_occupancy ?? null,
        ns_internal_count: overview?.ns_internal_count ?? 0,
        ew_internal_count: overview?.ew_internal_count ?? 0,
        current_signal_states: signals.map((s) => `${s.direction}: ${s.state} (${s.remaining_time ?? s.timer_remaining ?? 0}s)`),
      },
      processing: [
        selectedAgent.task || 'Validating Conflict Box & Stopping Clearance',
        decision?.safety_validation?.safety_rationale ||
          'Converts speed km/h -> m/s (t_r = 1.0s, a = 3.5 m/s^2 prototype model), checks opposing internal lanes, and enforces Yellow 3.0s -> All-Red 2.0s.',
        decision?.safety_validation?.prototype_disclaimer ||
          'Prototype analytical decision model; uncalibrated/standby feeds report NOT_VERIFIABLE.',
      ],
      output: {
        safety_status: decision?.safety_status || 'NOT_VERIFIABLE',
        safety_checks: decision?.safety_validation?.safety_checks || [],
        execution_sequence: decision?.safety_validation?.execution_sequence || [],
        executed_on_hardware: decision?.executed_on_hardware ?? false,
        mqtt_status: decision?.mqtt_status || 'NOT_DISPATCHED',
        current_signal_phase: overview?.current_signal_phase || '—',
      },
    };
  }, [selectedAgent, overview, approaches, decision, plan, signals]);

  const matchingLogs = liveLogs
    .filter(
      (l) =>
        l.source?.toLowerCase().includes(meta.logSourceMatch.toLowerCase()) ||
        l.message?.toLowerCase().includes(meta.logSourceMatch.toLowerCase())
    )
    .slice(0, 8);

  return (
    <div className="space-y-6">
      {/* 1. 5-Agent Sequential Pipeline Flow */}
      <SectionCard
        title="Multi-Agent Control Pipeline"
        subtitle={`Current Pipeline Stage: ${agentResponse?.pipeline_stage || '—'} • Click any agent to inspect live inputs, reasoning, and outputs`}
        icon={GitBranch}
        action={
          decision?.decision_id && (
            <StatusBadge variant="info">Latest Decision: {decision.decision_id}</StatusBadge>
          )
        }
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
          {agents.map((agent, idx) => {
            const agMeta = AGENT_META[agent.id] || {};
            const Icon = agMeta.icon || Cpu;
            const isSelected = selectedAgent.id === agent.id;
            const isActive = (agent.status || '').toUpperCase() === 'ACTIVE';

            return (
              <div key={agent.id || idx} className="relative flex items-stretch">
                <button
                  type="button"
                  onClick={() => {
                    soundEffects.playClick();
                    setSelectedId(agent.id);
                  }}
                  className={`w-full text-left p-3.5 rounded-xl border transition-colors flex flex-col justify-between gap-2.5 ${
                    isSelected
                      ? 'bg-[#3B82F6]/12 border-[#3B82F6]/50'
                      : 'bg-[#11161D] border-[#273242] hover:border-[#35445A]'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-2 min-w-0">
                      <div className="p-1.5 rounded-lg bg-[#171E28] border border-[#273242] text-[#60A5FA] shrink-0">
                        <Icon className="w-3.5 h-3.5" />
                      </div>
                      <div className="min-w-0">
                        <div className="text-sm font-semibold text-[#F3F4F6] truncate">
                          {idx + 1}. {agMeta.label || agent.name}
                        </div>
                        <div className="text-xs text-[#9CA3AF] truncate">{agent.role}</div>
                      </div>
                    </div>
                    <StatusBadge
                      variant={
                        isActive
                          ? 'success'
                          : (agent.status || '').toUpperCase() === 'HOLD'
                          ? 'danger'
                          : 'warning'
                      }
                    >
                      {agent.status}
                    </StatusBadge>
                  </div>

                  <p className="text-xs text-[#9CA3AF] line-clamp-2">{agent.task}</p>

                  <div className="flex items-center justify-between pt-2 border-t border-[#273242] text-xs font-mono text-[#6B7280]">
                    <span>{agent.decision_id || '—'}</span>
                    <span className="text-[#60A5FA]">{agent.latency_ms ?? '—'} ms</span>
                  </div>
                </button>

                {idx < agents.length - 1 && (
                  <div className="hidden lg:flex items-center justify-center -mr-2.5 ml-0.5 z-10 text-[#6B7280]">
                    <ArrowRight className="w-3.5 h-3.5" />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </SectionCard>

      {/* 2. Selected Agent Inspector */}
      <SectionCard
        title={`Inspector: ${selectedAgent.name || meta.label}`}
        subtitle={`${selectedAgent.role || ''} • Stage: ${selectedAgent.stage || '—'}`}
        icon={meta.icon || Cpu}
        action={
          <div className="flex flex-wrap items-center gap-2">
            <StatusBadge
              variant={
                selectedAgent.status === 'ACTIVE'
                  ? 'success'
                  : selectedAgent.status === 'HOLD'
                  ? 'danger'
                  : 'warning'
              }
              dot
            >
              {selectedAgent.status || 'UNKNOWN'}
            </StatusBadge>
            <StatusBadge variant="neutral">
              Latency: {selectedAgent.latency_ms ?? '—'} ms
            </StatusBadge>
            <StatusBadge variant="info">
              {selectedAgent.decision_id || decision?.decision_id || '—'}
            </StatusBadge>
          </div>
        }
      >
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Actual Input Received */}
          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-4 space-y-2.5">
            <div className="text-sm font-semibold text-[#F3F4F6] border-b border-[#273242] pb-2">
              Actual Input Received
            </div>
            <pre className="text-xs font-mono text-[#D1D5DB] overflow-x-auto whitespace-pre-wrap break-words leading-relaxed">
              {JSON.stringify(inspectorData.input, null, 2)}
            </pre>
          </div>

          {/* Processing / Reasoning Steps */}
          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-4 space-y-3">
            <div className="text-sm font-semibold text-[#F3F4F6] border-b border-[#273242] pb-2">
              Processing & Decision Logic
            </div>
            <ul className="space-y-2.5 text-sm text-[#D1D5DB]">
              {inspectorData.processing.map((step, i) => (
                <li key={i} className="flex items-start gap-2.5 leading-relaxed">
                  <span className="font-mono text-xs text-[#60A5FA] mt-0.5">0{i + 1}</span>
                  <span>{step}</span>
                </li>
              ))}
            </ul>

            {matchingLogs.length > 0 && (
              <div className="pt-2.5 border-t border-[#273242] space-y-2">
                <span className="text-xs uppercase tracking-wider text-[#6B7280] font-semibold block">
                  Recent Stage Events
                </span>
                {matchingLogs.slice(0, 3).map((log, i) => (
                  <div key={i} className="text-xs font-mono text-[#9CA3AF] leading-snug">
                    <span className="text-[#6B7280]">[{log.timestamp}]</span> {log.message}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Actual Output Generated & Downstream Recipient */}
          <div className="bg-[#11161D] border border-[#273242] rounded-lg p-4 flex flex-col justify-between gap-3">
            <div className="space-y-2.5">
              <div className="text-sm font-semibold text-[#F3F4F6] border-b border-[#273242] pb-2">
                Actual Output Generated
              </div>
              <pre className="text-xs font-mono text-[#D1D5DB] overflow-x-auto whitespace-pre-wrap break-words leading-relaxed">
                {JSON.stringify(inspectorData.output, null, 2)}
              </pre>
            </div>

            <div className="pt-3 border-t border-[#273242] flex items-center justify-between text-sm">
              <span className="text-[#9CA3AF]">Next Recipient:</span>
              {meta.nextAgentId ? (
                <button
                  type="button"
                  onClick={() => setSelectedId(meta.nextAgentId)}
                  className="inline-flex items-center gap-1.5 text-[#60A5FA] hover:text-[#93C5FD] font-medium"
                >
                  <span>{meta.nextLabel}</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              ) : (
                <span className="font-mono text-[#22C55E] text-xs">{meta.nextLabel}</span>
              )}
            </div>
          </div>
        </div>
      </SectionCard>

      {/* 3. Live Pipeline Event Log */}
      <SectionCard
        title="Agent Pipeline Event Stream"
        subtitle="Real-time logs from /ws/logs and /api/v1/logs"
        icon={Terminal}
      >
        <div className="h-60 overflow-y-auto bg-[#11161D] border border-[#273242] rounded-lg p-3.5 font-mono text-xs space-y-2">
          {liveLogs.length === 0 ? (
            <div className="text-[#6B7280] py-6 text-center text-sm">Waiting for pipeline log events...</div>
          ) : (
            liveLogs.slice(0, 40).map((log, i) => (
              <div key={i} className="flex items-start gap-2 leading-relaxed">
                <span className="text-[#6B7280] shrink-0">[{log.timestamp}]</span>
                <span className="text-[#60A5FA] shrink-0">{log.source}:</span>
                <span className="text-[#D1D5DB] break-words">{log.message}</span>
              </div>
            ))
          )}
        </div>
      </SectionCard>
    </div>
  );
}
