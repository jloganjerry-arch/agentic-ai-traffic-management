import React, { useState } from 'react';
import {
  Radio,
  Cpu,
  CheckCircle2,
  Send,
  Terminal,
  Wifi,
  Activity,
} from 'lucide-react';
import { useHardwareStatus } from '../api/queries/useHardwareStatus';
import { useHardwareOverride } from '../api/queries/useHardwareOverride';
import { useSystemLogs } from '../api/queries/useSystemLogs';
import { useLogsWebSocket } from '../hooks/useLogsWebSocket';
import { useConnectionStore } from '../store/connectionStore';
import { SectionCard } from '../components/layout/SectionCard';
import { StatusBadge } from '../components/layout/StatusBadge';
import { soundEffects } from '../theme/soundEffects';

export function HardwarePage() {
  const { data: hardware } = useHardwareStatus();
  const hardwareOverride = useHardwareOverride();
  const { data: initialLogs } = useSystemLogs();
  const liveLogs = useLogsWebSocket(Array.isArray(initialLogs) ? initialLogs : []);
  const { lastHeartbeatAt, latencyMs } = useConnectionStore();

  const [testDirection, setTestDirection] = useState('North');
  const [testState, setTestState] = useState('GREEN');
  const [testDuration, setTestDuration] = useState(30);
  const [testFeedback, setTestFeedback] = useState('');

  const mqttStatus = hardware?.mqtt_broker_status || 'UNKNOWN';
  const esp32Status = hardware?.esp32_status || 'UNKNOWN';
  const latestAck = hardware?.latest_ack || {};
  const nodes = hardware?.hardware_status || [];

  const isMqttConnected = mqttStatus === 'CONNECTED';
  const isEsp32Online = esp32Status === 'ONLINE';

  const hwLogs = liveLogs
    .filter(
      (l) =>
        l.source?.toLowerCase().includes('mqtt') ||
        l.source?.toLowerCase().includes('esp32') ||
        l.message?.toLowerCase().includes('mqtt') ||
        l.message?.toLowerCase().includes('esp32')
    )
    .slice(0, 20);

  const handleDispatchTest = () => {
    soundEffects.playClick();
    setTestFeedback('');
    hardwareOverride.mutate(
      { direction: testDirection, state: testState, duration: Number(testDuration) },
      {
        onSuccess: (res) => {
          setTestFeedback(res?.message || `Dispatched ${testDirection} ${testState}`);
          setTimeout(() => setTestFeedback(''), 4000);
        },
      }
    );
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <SectionCard
          title="MQTT Broker Delivery"
          subtitle="Backend publish pipeline to Mosquitto broker topics"
          icon={Send}
          action={
            <StatusBadge variant={isMqttConnected ? 'success' : 'warning'} dot>
              {mqttStatus}
            </StatusBadge>
          }
        >
          <div className="space-y-3.5 text-sm">
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
                <span className="text-xs text-[#9CA3AF] block">Broker Delivery Mode</span>
                <span className="font-mono font-semibold text-[#F3F4F6] mt-1 block">
                  {isMqttConnected ? 'Live Broker (Port 1883)' : mqttStatus}
                </span>
              </div>
              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
                <span className="text-xs text-[#9CA3AF] block">Last Command Published</span>
                <span className="font-mono font-semibold text-[#60A5FA] mt-1 block">
                  {hardware?.last_publish_time || '—'}
                </span>
              </div>
            </div>

            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 space-y-1.5">
              <span className="text-xs text-[#9CA3AF] block">Latest Published Node Command</span>
              <pre className="font-mono text-xs text-[#D1D5DB] overflow-x-auto whitespace-pre-wrap break-words">
                {nodes[0]?.latest_payload || 'Waiting for publish frame...'}
              </pre>
            </div>
          </div>
        </SectionCard>

        <SectionCard
          title="ESP32 Execution Acknowledgement"
          subtitle="Confirmed hardware latching & heartbeat from physical node"
          icon={CheckCircle2}
          action={
            <StatusBadge variant={isEsp32Online ? 'success' : 'danger'} dot>
              ESP32: {esp32Status}
            </StatusBadge>
          }
        >
          <div className="space-y-3.5 text-sm">
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
                <span className="text-xs text-[#9CA3AF] block">Last ACK Decision</span>
                <span className="font-mono font-semibold text-[#F3F4F6] mt-1 block truncate">
                  {latestAck.decision_id || '—'}
                </span>
              </div>
              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
                <span className="text-xs text-[#9CA3AF] block">Execution Status</span>
                <span className="font-mono font-semibold text-[#22C55E] mt-1 block">
                  {latestAck.status || '—'}
                </span>
              </div>
              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 col-span-2 sm:col-span-1">
                <span className="text-xs text-[#9CA3AF] block">Comm Latency</span>
                <span className="font-mono font-semibold text-[#60A5FA] mt-1 block">
                  {latestAck.latency_ms !== undefined ? `${latestAck.latency_ms} ms` : latencyMs !== null ? `${latencyMs} ms` : '—'}
                </span>
              </div>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
                <span className="text-xs text-[#9CA3AF] block">Applied Signal</span>
                <span className="font-mono font-semibold text-[#F3F4F6] mt-1 block">
                  {latestAck.applied_signal || '—'}
                </span>
              </div>
              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
                <span className="text-xs text-[#9CA3AF] block">Wi-Fi Signal</span>
                <span className="font-mono text-[#D1D5DB] mt-1 flex items-center gap-1.5">
                  <Wifi className="w-4 h-4 text-[#60A5FA]" />
                  <span>{hardware?.wifi_rssi || '—'}</span>
                </span>
              </div>
              <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5 col-span-2 sm:col-span-1">
                <span className="text-xs text-[#9CA3AF] block">Last Heartbeat</span>
                <span className="font-mono text-[#D1D5DB] mt-1 flex items-center gap-1.5">
                  <Activity className="w-4 h-4 text-[#22C55E]" />
                  <span>
                    {lastHeartbeatAt ? new Date(lastHeartbeatAt).toLocaleTimeString() : '—'}
                  </span>
                </span>
              </div>
            </div>
          </div>
        </SectionCard>
      </div>

      <SectionCard
        title="ESP32 Controller Nodes"
        subtitle="Per-approach GPIO pin state, MQTT topic binding, and ACK timing"
        icon={Cpu}
      >
        {nodes.length === 0 ? (
          <div className="text-sm text-[#9CA3AF] py-4 text-center">
            Waiting for hardware telemetry from `/api/v1/hardware`...
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm font-mono">
              <thead className="text-[#9CA3AF] border-b border-[#273242]">
                <tr>
                  <th className="py-2.5 pr-4 font-medium">Node ID</th>
                  <th className="py-2.5 pr-4 font-medium">Role</th>
                  <th className="py-2.5 pr-4 font-medium">MQTT Topic</th>
                  <th className="py-2.5 pr-4 font-medium">GPIO State</th>
                  <th className="py-2.5 pr-4 font-medium">Latency</th>
                  <th className="py-2.5 pr-4 font-medium">Last ACK</th>
                  <th className="py-2.5 font-medium">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#273242]">
                {nodes.map((node, idx) => (
                  <tr key={node.node_id || idx} className="hover:bg-[#1E2734]/40">
                    <td className="py-2.5 pr-4 font-semibold text-[#F3F4F6]">{node.node_id}</td>
                    <td className="py-2.5 pr-4 font-sans text-[#D1D5DB]">{node.role}</td>
                    <td className="py-2.5 pr-4 text-[#9CA3AF]">{node.publish_topic}</td>
                    <td className="py-2.5 pr-4 text-[#60A5FA]">{node.gpio_states}</td>
                    <td className="py-2.5 pr-4 text-[#F3F4F6]">{node.latency_ms} ms</td>
                    <td className="py-2.5 pr-4 text-[#9CA3AF]">{node.last_ack_time}</td>
                    <td className="py-2.5">
                      <StatusBadge variant={node.status === 'ONLINE' ? 'success' : 'danger'} dot>
                        {node.status}
                      </StatusBadge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </SectionCard>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <SectionCard
          title="ESP32 Manual Signal Test"
          subtitle="Dispatch direct test command via POST /api/v1/hardware/override"
          icon={Radio}
          className="lg:col-span-5"
        >
          <div className="space-y-3.5 text-sm">
            <div className="grid grid-cols-3 gap-2.5">
              <div>
                <label className="text-xs text-[#9CA3AF] block mb-1">Approach</label>
                <select
                  value={testDirection}
                  onChange={(e) => setTestDirection(e.target.value)}
                  className="w-full bg-[#11161D] border border-[#273242] rounded-lg px-2.5 py-2 text-[#F3F4F6] focus:outline-none focus:border-[#3B82F6]"
                >
                  <option value="North">North</option>
                  <option value="South">South</option>
                  <option value="East">East</option>
                  <option value="West">West</option>
                </select>
              </div>
              <div>
                <label className="text-xs text-[#9CA3AF] block mb-1">Signal State</label>
                <select
                  value={testState}
                  onChange={(e) => setTestState(e.target.value)}
                  className="w-full bg-[#11161D] border border-[#273242] rounded-lg px-2.5 py-2 text-[#F3F4F6] focus:outline-none focus:border-[#3B82F6]"
                >
                  <option value="GREEN">GREEN</option>
                  <option value="YELLOW">YELLOW</option>
                  <option value="RED">RED</option>
                </select>
              </div>
              <div>
                <label className="text-xs text-[#9CA3AF] block mb-1">Duration (s)</label>
                <input
                  type="number"
                  min="5"
                  max="120"
                  value={testDuration}
                  onChange={(e) => setTestDuration(e.target.value)}
                  className="w-full bg-[#11161D] border border-[#273242] rounded-lg px-2.5 py-2 font-mono text-[#F3F4F6] focus:outline-none focus:border-[#3B82F6]"
                />
              </div>
            </div>

            <button
              type="button"
              onClick={handleDispatchTest}
              disabled={hardwareOverride.isPending}
              className="w-full py-2.5 px-4 rounded-lg bg-[#3B82F6] hover:bg-[#2563EB] text-white font-medium transition-colors disabled:opacity-50"
            >
              {hardwareOverride.isPending ? 'Dispatching...' : 'Send Test Command to ESP32'}
            </button>

            {testFeedback && (
              <div className="text-sm text-[#22C55E] bg-[#22C55E]/10 border border-[#22C55E]/25 rounded-lg p-3">
                {testFeedback}
              </div>
            )}
          </div>
        </SectionCard>

        <SectionCard
          title="MQTT & Hardware Log Feed"
          subtitle="Filtered real-time hardware communication events"
          icon={Terminal}
          className="lg:col-span-7"
        >
          <div className="h-48 overflow-y-auto bg-[#11161D] border border-[#273242] rounded-lg p-3.5 font-mono text-xs space-y-2">
            {hwLogs.length === 0 ? (
              <div className="text-[#6B7280] py-6 text-center text-sm">
                No MQTT/ESP32 log frames captured yet.
              </div>
            ) : (
              hwLogs.map((log, i) => (
                <div key={i} className="flex items-start gap-2">
                  <span className="text-[#6B7280] shrink-0">[{log.timestamp}]</span>
                  <span className="text-[#60A5FA] shrink-0">{log.source}:</span>
                  <span className="text-[#D1D5DB] break-words">{log.message}</span>
                </div>
              ))
            )}
          </div>
        </SectionCard>
      </div>
    </div>
  );
}
