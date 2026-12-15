import React, { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import {
  BookOpen,
  X,
  ArrowRightLeft,
  Activity,
  Siren,
  Sparkles,
  Cpu,
} from 'lucide-react';

export function SystemGuideModal({ isOpen, onClose }) {
  const [activeTab, setActiveTab] = useState('agents');

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    if (isOpen) {
      window.addEventListener('keydown', handleKeyDown);
      document.body.style.overflow = 'hidden';
    }
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      document.body.style.overflow = 'auto';
    };
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const tabs = [
    { id: 'agents', label: '1. 5-Agent Pipeline', icon: Activity },
    { id: 'adaptive', label: '2. Adaptive GLIDE', icon: Sparkles },
    { id: 'modes', label: '3. Phasing & Clearance', icon: ArrowRightLeft },
    { id: 'emergency', label: '4. Emergency Preemption', icon: Siren },
    { id: 'scenarios', label: '5. Scenarios & MQTT', icon: Cpu },
  ];

  return createPortal(
    <div
      className="fixed inset-0 z-[9999] bg-black/75 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto"
      onClick={onClose}
    >
      <div
        className="relative w-full max-w-4xl max-h-[86vh] my-auto flex flex-col bg-[#11161D] border border-[#273242] rounded-xl shadow-2xl overflow-hidden font-sans"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between px-5 py-4 border-b border-[#273242] bg-[#171E28] shrink-0">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-[#1E2734] border border-[#273242] text-[#60A5FA]">
              <BookOpen className="w-4 h-4" />
            </div>
            <div>
              <h2 className="text-sm sm:text-base font-semibold text-[#F3F4F6]">
                Agentic AI Traffic Management — System Guide
              </h2>
              <p className="text-xs text-[#9CA3AF]">
                Architecture reference for multi-agent control, GLIDE timing, SUMO TraCI, and ESP32 MQTT actuation
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            type="button"
            className="p-1.5 rounded-lg text-[#9CA3AF] hover:text-[#F3F4F6] hover:bg-[#1E2734] border border-[#273242] transition-colors"
            title="Close Guide (Esc)"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="flex overflow-x-auto border-b border-[#273242] bg-[#11161D] px-4 py-2.5 gap-2 shrink-0">
          {tabs.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              type="button"
              onClick={() => setActiveTab(id)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
                activeTab === id
                  ? 'bg-[#3B82F6]/15 text-[#60A5FA] border border-[#3B82F6]/30'
                  : 'text-[#9CA3AF] hover:text-[#F3F4F6] hover:bg-[#171E28] border border-transparent'
              }`}
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{label}</span>
            </button>
          ))}
        </div>

        <div className="flex-1 overflow-y-auto p-5 space-y-4 text-[#D1D5DB] text-sm leading-relaxed">
          {activeTab === 'agents' && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
              {[
                {
                  name: '1. Traffic Monitoring Agent',
                  stage: 'Telemetry Ingestion',
                  desc: 'Ingests live SUMO TraCI approach counts, queue lengths, vehicle speeds, and emergency vehicle flags.',
                },
                {
                  name: '2. Traffic Analysis Agent',
                  stage: 'Congestion Analytics',
                  desc: 'Computes approach density (veh/km), ranks bottleneck severity, and classifies Level of Service (LOS A–F).',
                },
                {
                  name: '3. Signal Optimization Agent',
                  stage: 'Timing Plan Generator',
                  desc: 'Computes adaptive green allocations (15s–75s) using multi-factor demand scoring across density, queue, wait, and count.',
                },
                {
                  name: '4. Supervisor Agent',
                  stage: 'Policy & Fairness',
                  desc: 'Enforces minimum/maximum green bounds (10s–90s), starvation prevention, and emergency overrides.',
                },
                {
                  name: '5. Traffic Safety Agent',
                  stage: 'Clearance Gatekeeper',
                  desc: 'Verifies mutual exclusion (no conflicting greens) and mandatory 3.0s Yellow + All-Red clearance intervals.',
                },
              ].map((ag) => (
                <div
                  key={ag.name}
                  className="bg-[#171E28] border border-[#273242] rounded-lg p-4 space-y-1.5"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-[#F3F4F6]">{ag.name}</span>
                    <span className="text-[10px] font-mono text-[#60A5FA] bg-[#11161D] px-2 py-0.5 rounded border border-[#273242]">
                      {ag.stage}
                    </span>
                  </div>
                  <p className="text-[#9CA3AF]">{ag.desc}</p>
                </div>
              ))}
            </div>
          )}

          {activeTab === 'adaptive' && (
            <div className="space-y-3">
              <div className="bg-[#171E28] border border-[#273242] rounded-lg p-4 space-y-2">
                <h3 className="font-semibold text-[#F3F4F6]">AI Adaptive Timing & GLIDE</h3>
                <p className="text-[#9CA3AF]">
                  Adaptive timing scales green phase durations based on real-time approach demand. GLIDE dynamically extends active greens when vehicle platoons are approaching near phase end and yields early via gap-out when traffic clears.
                </p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div className="bg-[#171E28] border border-[#273242] rounded-lg p-4">
                  <div className="font-mono text-[#60A5FA] font-semibold mb-1">
                    Platoon Extension (+2s to +8s)
                  </div>
                  <p className="text-[#9CA3AF]">
                    Extends active green when trailing vehicles are within the dilemma/platoon window.
                  </p>
                </div>
                <div className="bg-[#171E28] border border-[#273242] rounded-lg p-4">
                  <div className="font-mono text-[#22C55E] font-semibold mb-1">
                    Gap-Out Threshold (1.8s to 3.5s)
                  </div>
                  <p className="text-[#9CA3AF]">
                    Triggers early phase switch when vehicle headway exceeds the gap-out threshold.
                  </p>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'modes' && (
            <div className="space-y-3">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div className="bg-[#171E28] border border-[#273242] rounded-lg p-4 space-y-2">
                  <div className="font-semibold text-[#F3F4F6]">Paired Corridors (2-Phase)</div>
                  <p className="text-[#9CA3AF]">
                    North + South run together, followed by East + West after yellow and all-red clearance.
                  </p>
                </div>
                <div className="bg-[#171E28] border border-[#273242] rounded-lg p-4 space-y-2">
                  <div className="font-semibold text-[#F3F4F6]">One-by-One (4-Phase Isolated)</div>
                  <p className="text-[#9CA3AF]">
                    Each approach (North → East → South → West) receives an isolated protected green phase.
                  </p>
                </div>
              </div>
              <div className="bg-[#171E28] border border-[#F59E0B]/30 rounded-lg p-4 space-y-1.5">
                <div className="font-semibold text-[#F59E0B]">Mandatory Clearance Sequence</div>
                <p className="text-[#9CA3AF]">
                  Transitions always pass through a 3.0s Yellow interval (5.0s under weather_hazard) and an All-Red interphase clearance before opening the next conflicting green.
                </p>
              </div>
            </div>
          )}

          {activeTab === 'emergency' && (
            <div className="bg-[#171E28] border border-[#273242] rounded-lg p-4 space-y-2">
              <h3 className="font-semibold text-[#F3F4F6]">Emergency Corridor Preemption</h3>
              <p className="text-[#9CA3AF]">
                Use the Scenario Management page to activate an Emergency Green Corridor for Ambulance, Fire Engine, or Police on either North-South or East-West corridors, locking conflicting approaches to RED until disengaged.
              </p>
            </div>
          )}

          {activeTab === 'scenarios' && (
            <div className="space-y-3">
              <div className="bg-[#171E28] border border-[#273242] rounded-lg p-4 space-y-2">
                <h3 className="font-semibold text-[#F3F4F6]">Backend-Supported Scenarios</h3>
                <ul className="list-disc list-inside text-[#9CA3AF] space-y-1">
                  <li><code className="font-mono text-[#F3F4F6]">normal</code> — Nominal baseline flow</li>
                  <li><code className="font-mono text-[#F3F4F6]">rush_hour</code> — Surge multiplier on target approach</li>
                  <li><code className="font-mono text-[#F3F4F6]">emergency_corridor</code> — Priority preemption wave</li>
                  <li><code className="font-mono text-[#F3F4F6]">accident_blockage</code> — Lane obstruction & throttling</li>
                  <li><code className="font-mono text-[#F3F4F6]">weather_hazard</code> — Reduced speed & extended clearance</li>
                </ul>
              </div>
              <div className="bg-[#171E28] border border-[#273242] rounded-lg p-4 space-y-1.5 font-mono text-[11px]">
                <div className="font-sans font-semibold text-xs text-[#F3F4F6] mb-1">MQTT Topics</div>
                <div><span className="text-[#60A5FA]">traffic/signal:</span> Live phase command</div>
                <div><span className="text-[#60A5FA]">traffic/signals/control:</span> Multi-approach state matrix</div>
                <div><span className="text-[#60A5FA]">traffic/system/decisions:</span> Supervisor decision records</div>
                <div><span className="text-[#60A5FA]">traffic/esp32/ack:</span> Physical ESP32 execution ACK</div>
              </div>
            </div>
          )}
        </div>

        <div className="flex items-center justify-end px-5 py-3.5 border-t border-[#273242] bg-[#171E28] shrink-0">
          <button
            onClick={onClose}
            type="button"
            className="px-4 py-2 rounded-lg bg-[#3B82F6] hover:bg-[#2563EB] text-white font-medium text-xs transition-colors"
          >
            Close Guide
          </button>
        </div>
      </div>
    </div>,
    document.body
  );
}
