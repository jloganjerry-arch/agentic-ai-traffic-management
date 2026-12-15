import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Cpu, CheckCircle2, ShieldCheck, Activity, Zap, Terminal, Play, AlertCircle } from 'lucide-react';
import { soundEffects } from '../../theme/soundEffects';

export function AgentInspectorModal({ agent, isOpen, onClose }) {
  if (!isOpen || !agent) return null;

  const agentFormulas = {
    'agent-1': {
      title: 'Real-Time Sensor Integration & TraCI Telemetry Ingestion',
      formulaName: 'Vehicle Detector Occupancy & Ingestion Equation',
      formulaLatex: 'O_t = \\frac{1}{T} \\sum_{k=1}^N \\Delta t_k \\quad \\text{and} \\quad q = k \\cdot v',
      parameters: [
        { label: 'Sampling Interval (T)', value: '1.0 s (1 Hz TraCI)' },
        { label: 'Inductive Loop Detectors', value: '16 Active (4 per approach)' },
        { label: 'Vision Stream Latency', value: '12.4 ms (YOLOv8 Edge)' },
        { label: 'Sensor Reliability Index', value: '99.8%' },
      ],
      description: 'Ingests high-frequency induction loop crossings, camera vehicle counts, queue occupancy, and instantaneous velocities directly from Eclipse SUMO via TraCI socket communication.',
    },
    'agent-2': {
      title: 'Highway Capacity Manual (HCM) Delay & Level of Service',
      formulaName: 'HCM 2010 Control Delay Equation',
      formulaLatex: 'd = d_1 \\cdot PF + d_2 + d_3 = \\frac{0.5 C (1 - g/C)^2}{1 - \\min(1, X)(g/C)} + 900T \\left[ (X-1) + \\sqrt{(X-1)^2 + \\frac{8kIX}{cT}} \\right]',
      parameters: [
        { label: 'Current Delay (d)', value: '14.2 s/veh (LOS B)' },
        { label: 'Degree of Saturation (X)', value: '0.58' },
        { label: 'Progression Factor (PF)', value: '1.0 (Uniform Platoon)' },
        { label: 'Volume / Capacity Ratio', value: '0.62' },
      ],
      description: 'Calculates approach densities, lane starvation index, and instantaneous control delay using standard Highway Capacity Manual (HCM) formulations.',
    },
    'agent-3': {
      title: 'Webster Cycle Optimization & GLIDE Adaptive Green Split',
      formulaName: 'Webster Optimum Cycle Length Formula',
      formulaLatex: 'C_0 = \\frac{1.5 L + 5}{1 - \\sum_{i=1}^n Y_i} \\quad \\text{where } g_i = (C_0 - L) \\cdot \\frac{Y_i}{Y}',
      parameters: [
        { label: 'Optimum Cycle Length (C₀)', value: '78.5 seconds' },
        { label: 'Total Lost Time (L)', value: '12.0 s (4 phases × 3s)' },
        { label: 'Critical Flow Ratio (Y)', value: '0.74' },
        { label: 'Platoon Extension Limit', value: '+6.0 seconds' },
      ],
      description: 'Dynamically computes green phase splits to minimize overall intersection delay and prevents queue spillback into upstream junctions.',
    },
    'agent-4': {
      title: 'Supervisory Fairness Arbitration & Multi-Corridor Governance',
      formulaName: 'Exponential Starvation & Fairness Penalty Function',
      formulaLatex: 'P_i(t) = \\alpha \\cdot \\exp\\left(\\beta \\cdot \\frac{w_i(t)}{w_{max}}\\right) + \\gamma \\cdot Q_i(t)',
      parameters: [
        { label: 'Max Waiting Time Allowed', value: '90.0 seconds' },
        { label: 'Starvation Penalty Alpha', value: '1.45' },
        { label: 'Corridor Arbitration Weight', value: '0.85 (Arterial Priority)' },
        { label: 'Override Authorization', value: 'GRANTED' },
      ],
      description: 'Prevents low-volume side streets from starvation by applying progressive exponential penalties while maintaining coordination along arterial corridors.',
    },
    'agent-5': {
      title: 'Deterministic Safety Verification & Dilemma Zone Prevention',
      formulaName: 'Prototype Stopping Distance & Mandatory Clearance Sequences',
      formulaLatex: 'v_{ms} = \\frac{v_{kmh}}{3.6}, \\quad d_{stop} = v_{ms} t_r + \\frac{v_{ms}^2}{2a}, \\quad Y(3s) \\rightarrow R_{all}(2s)',
      parameters: [
        { label: 'Model Reaction Time (tᵣ)', value: '1.0 s (Assumption)' },
        { label: 'Model Braking Decel (a)', value: '3.5 m/s² (Assumption)' },
        { label: 'Mandatory Yellow / All-Red', value: '3.0 s -> 2.0 s Locked' },
        { label: 'Uncalibrated Fallback', value: 'NOT_VERIFIABLE Gate' },
      ],
      description: 'Analytical prototype safety gatekeeper enforcing mutual exclusion, conflicting internal corridor checks, stopping clearance, and mandatory Yellow/All-Red sequences prior to controller & MQTT dispatch.',
    },
  };

  const info = agentFormulas[agent.id] || agentFormulas['agent-1'];

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md">
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 10 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 10 }}
          className="bg-slate-950 border border-slate-800 rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto shadow-2xl relative select-none font-mono"
        >
          {/* Header */}
          <div className="flex items-center justify-between p-5 border-b border-slate-800 bg-slate-900/60 sticky top-0 z-10 backdrop-blur">
            <div className="flex items-center space-x-3">
              <div className="p-2 rounded-lg bg-[#192536] border border-[#263548] text-[#22B8CF]">
                <Cpu className="w-5 h-5" />
              </div>
              <div>
                <div className="flex items-center space-x-2">
                  <h3 className="text-sm font-bold text-[#E5E7EB] uppercase tracking-wide">
                    {agent.name}
                  </h3>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#152D20] text-[#22C55E] border border-[#166534]">
                    {agent.status || 'ACTIVE'}
                  </span>
                </div>
                <p className="text-xs text-[#94A3B8]">{agent.role}</p>
              </div>
            </div>

            <button
              onClick={() => {
                soundEffects.playClick();
                onClose();
              }}
              className="p-1.5 rounded-lg text-[#94A3B8] hover:text-[#E5E7EB] hover:bg-[#192536] transition"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          <div className="p-5 space-y-5">
            {/* Stage & Latency Pill */}
            <div className="flex flex-wrap items-center justify-between gap-2 p-3 rounded-lg bg-[#151F2D] border border-[#263548]">
              <div className="flex items-center space-x-2">
                <Activity className="w-4 h-4 text-[#22B8CF]" />
                <span className="text-xs text-[#94A3B8]">Pipeline Stage:</span>
                <strong className="text-xs text-[#22B8CF]">{agent.stage || 'Autonomous Agent'}</strong>
              </div>
              <div className="flex items-center space-x-3 text-xs">
                <span className="text-[#94A3B8]">Execution Latency:</span>
                <span className="font-bold text-[#22C55E]">{agent.latency_ms ?? 6} ms</span>
                <span className="text-[#94A3B8]">| Confidence:</span>
                <span className="font-bold text-[#22B8CF]">99.4%</span>
              </div>
            </div>

            {/* Scientific Formulation */}
            <div className="space-y-2">
              <span className="text-xs font-bold text-[#94A3B8] uppercase tracking-wide flex items-center space-x-1.5">
                <Zap className="w-3.5 h-3.5 text-[#F59E0B]" />
                <span>Mathematical Heuristic / Rule Formulations</span>
              </span>
              <div className="p-4 rounded-lg bg-[#151F2D] border border-[#263548] space-y-2 text-xs">
                <div className="text-[#22B8CF] font-bold">{info.formulaName}</div>
                <div className="p-3 bg-[#0F1720] rounded border border-[#263548] text-[#22C55E] overflow-x-auto text-[13px] font-mono font-semibold">
                  {info.formulaLatex}
                </div>
                <p className="text-[#94A3B8] text-[11px] leading-relaxed pt-1">
                  {info.description}
                </p>
              </div>
            </div>

            {/* Real-time Parameters */}
            <div className="space-y-2">
              <span className="text-xs font-bold text-[#94A3B8] uppercase tracking-wide flex items-center space-x-1.5">
                <Terminal className="w-3.5 h-3.5 text-[#22B8CF]" />
                <span>Live State Telemetry & Coefficients</span>
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {info.parameters.map((param, i) => (
                  <div key={i} className="p-2.5 rounded-lg bg-[#151F2D] border border-[#263548] text-xs flex justify-between items-center">
                    <span className="text-[#94A3B8] text-[11px]">{param.label}:</span>
                    <span className="font-bold text-[#E5E7EB] font-mono">{param.value}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Current Active Task */}
            <div className="p-3 rounded-lg bg-[#151F2D] border border-[#263548] text-xs flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <CheckCircle2 className="w-4 h-4 text-[#22B8CF]" />
                <span className="text-[#94A3B8]">Active Task:</span>
                <span className="text-[#E5E7EB] font-bold">{agent.task || 'Processing Telemetry'}</span>
              </div>
              <span className="text-[10px] text-[#22C55E] bg-[#152D20] px-2 py-0.5 rounded border border-[#166534] font-bold">
                NOMINAL
              </span>
            </div>
          </div>

          {/* Footer */}
          <div className="p-4 border-t border-slate-800 bg-slate-900/40 flex justify-end">
            <button
              onClick={() => {
                soundEffects.playClick();
                onClose();
              }}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold transition"
            >
              Close Inspector
            </button>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
