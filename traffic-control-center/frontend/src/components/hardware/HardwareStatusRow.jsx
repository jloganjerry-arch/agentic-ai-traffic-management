import React from 'react';

export function HardwareStatusRow({ node_id, role, status, latency_ms, firmware, publish_topic, gpio_states, last_ack_time }) {
  return (
    <div className="bg-[#151F2D] p-3 rounded border border-[#263548] flex items-center justify-between text-xs">
      <div className="flex items-center space-x-3">
        <div className="w-2 h-2 rounded-full bg-[#22C55E]"></div>
        <div>
          <span className="font-mono font-bold text-[#E5E7EB]">{node_id}</span>
          <span className="text-[#94A3B8] block text-[10px]">{role} • <span className="text-[#22B8CF] font-mono">{gpio_states || 'GPIO 18: HIGH'}</span></span>
        </div>
      </div>

      <div className="flex items-center space-x-4 font-mono text-[11px]">
        <span className="text-[#64748B] hidden sm:inline">{publish_topic || 'traffic/signals'}</span>
        <span className="text-[#22B8CF]">{latency_ms}ms ACK</span>
        <span className="px-2 py-0.5 rounded bg-[#152D20] text-[#22C55E] text-[10px] border border-[#166534]">
          {status}
        </span>
      </div>
    </div>
  );
}
