import React, { useState } from 'react';
import { SectionCard } from '../layout/SectionCard';
import { AgentCard } from './AgentCard';
import { AgentInspectorModal } from './AgentInspectorModal';
import { AGENT_METADATA } from './agentConfig';
import { useAgentStatus } from '../../api/queries/useAgentStatus';
import { Cpu, ArrowRight } from 'lucide-react';

export function AgentPipelineFlow() {
  const { data: responseData } = useAgentStatus();
  const [selectedAgent, setSelectedAgent] = useState(null);

  const agents = responseData?.agents || (Array.isArray(responseData) ? responseData : []);
  const displayAgents = agents.length > 0 ? agents : [
    { id: 'agent-1', name: 'Traffic Monitoring Agent', role: 'Telemetry Ingestion', status: 'ACTIVE', latency_ms: 5, task: 'Reading SUMO & TraCI Sensors', stage: 'Monitoring' },
    { id: 'agent-2', name: 'Traffic Analysis Agent', role: 'Congestion Analytics', status: 'ACTIVE', latency_ms: 7, task: 'Calculating Density & HCM Delay', stage: 'Analysis' },
    { id: 'agent-3', name: 'Signal Optimization Agent', role: 'Timing Plan Generator', status: 'ACTIVE', latency_ms: 11, task: 'Webster Optimum Split Computation', stage: 'Optimization' },
    { id: 'agent-4', name: 'Supervisor Agent', role: 'Policy & Fairness', status: 'ACTIVE', latency_ms: 4, task: 'Validating Policy & Arterial Fairness', stage: 'Supervisor' },
    { id: 'agent-5', name: 'Traffic Safety Agent', role: 'Clearance Gatekeeper', status: 'ACTIVE', latency_ms: 3, task: 'Dilemma Zone & Mutual Exclusion Clearance', stage: 'Safety' },
  ];

  return (
    <>
      <SectionCard
        title="Multi-Agent Control System Pipeline"
        icon={Cpu}
        action={
          <div className="flex items-center space-x-2 text-[11px] font-mono bg-[#0F1720] text-[#94A3B8] px-2.5 py-1 rounded-md border border-[#263548]">
            <span className="w-1.5 h-1.5 rounded-full bg-[#22C55E]" />
            <span>5-Agent Pipeline Architecture</span>
          </div>
        }
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 relative">
          {displayAgents.map((agent, idx) => {
            const meta = AGENT_METADATA[agent.id] || {};
            return (
              <div key={agent.id || idx} className="relative">
                <AgentCard
                  {...agent}
                  alias={meta.alias}
                  icon={meta.icon}
                  description={meta.description}
                  onInspect={(ag) => setSelectedAgent(ag)}
                />
                {idx < displayAgents.length - 1 && (
                  <div className="hidden lg:flex absolute -right-2 top-1/2 -translate-y-1/2 z-20 p-0.5 rounded-full bg-[#0F1720] border border-[#263548] text-[#64748B]">
                    <ArrowRight className="w-3 h-3" />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </SectionCard>

      <AgentInspectorModal
        agent={selectedAgent}
        isOpen={!!selectedAgent}
        onClose={() => setSelectedAgent(null)}
      />
    </>
  );
}
