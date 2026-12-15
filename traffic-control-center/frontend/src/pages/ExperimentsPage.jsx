import React, { useState } from 'react';
import {
  FileBarChart2,
  Camera,
  Download,
  Trash2,
  Database,
  Terminal,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { useTrafficOverview } from '../api/queries/useTrafficOverview';
import { useDatasetPreview } from '../api/queries/useDatasetPreview';
import { useGlideSetup } from '../api/queries/useGlideSetup';
import { useSystemLogs } from '../api/queries/useSystemLogs';
import { useLogsWebSocket } from '../hooks/useLogsWebSocket';
import { useExperimentStore } from '../store/experimentStore';
import { SectionCard } from '../components/layout/SectionCard';
import { StatusBadge } from '../components/layout/StatusBadge';
import { soundEffects } from '../theme/soundEffects';

export function ExperimentsPage() {
  const { data: overview } = useTrafficOverview();
  const { data: dataset } = useDatasetPreview();
  const { data: glide } = useGlideSetup();
  const { data: initialLogs } = useSystemLogs();
  const liveLogs = useLogsWebSocket(Array.isArray(initialLogs) ? initialLogs : []);

  const { snapshots, captureSnapshot, removeSnapshot, clearSnapshots } = useExperimentStore();
  const [runName, setRunName] = useState('');

  const columns = dataset?.columns || [];
  const rows = dataset?.rows || [];
  const latestWaitTime = rows.length > 0 && rows[0]?.[8] !== undefined ? rows[0][8] : null;

  const handleCapture = () => {
    soundEffects.playClick();
    if (!overview) return;
    const label =
      runName.trim() ||
      `${(overview.active_scenario || 'normal').replace('_', ' ')} (${overview.ai_control_mode || 'Adaptive'})`;

    captureSnapshot({
      name: label,
      scenario: overview.active_scenario || 'normal',
      controlMode: overview.ai_control_mode || '—',
      signalMode: overview.signal_mode || 'paired_corridor',
      glideEnabled: glide?.glide_enabled ?? true,
      vehicles: overview.total_vehicle_count ?? 0,
      avgSpeed: overview.avg_speed_kmh ?? 0,
      queueLength: overview.total_queue_length_m ?? 0,
      density: overview.avg_density_veh_km ?? 0,
      throughput: overview.throughput_vph ?? 0,
      waitingTime: latestWaitTime ?? 0,
      los: overview.level_of_service || '—',
      status: 'CAPTURED',
    });
    setRunName('');
  };

  const handleExportCsv = () => {
    soundEffects.playClick();
    if (!rows.length) return;
    const csvLines = [
      columns.join(','),
      ...rows.map((r) => r.map((cell) => `"${String(cell).replace(/"/g, '""')}"`).join(',')),
    ];
    const blob = new Blob([csvLines.join('\n')], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `traffic_dataset_${Date.now()}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleExportJson = () => {
    soundEffects.playClick();
    const report = {
      exported_at: new Date().toISOString(),
      current_overview: overview || null,
      glide_configuration: glide || null,
      captured_snapshots: snapshots,
      dataset_preview: { columns, rows },
    };
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `its_experiment_report_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* 1. Active Experiment / Run State & Snapshot Recorder */}
      <SectionCard
        title="Live Experiment State & Run Comparison"
        subtitle="Capture actual backend telemetry snapshots across scenarios or control modes to compare performance"
        icon={FileBarChart2}
        action={
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleExportCsv}
              disabled={rows.length === 0}
              className="px-3.5 py-2 rounded-lg bg-[#11161D] hover:bg-[#1E2734] border border-[#273242] text-sm text-[#F3F4F6] flex items-center gap-1.5 disabled:opacity-40"
            >
              <Download className="w-4 h-4 text-[#60A5FA]" />
              <span>Export CSV</span>
            </button>
            <button
              type="button"
              onClick={handleExportJson}
              className="px-3.5 py-2 rounded-lg bg-[#11161D] hover:bg-[#1E2734] border border-[#273242] text-sm text-[#F3F4F6] flex items-center gap-1.5"
            >
              <Download className="w-4 h-4 text-[#60A5FA]" />
              <span>Export JSON Report</span>
            </button>
          </div>
        }
      >
        <div className="space-y-4">
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 text-sm">
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Scenario</span>
              <span className="font-mono font-semibold text-[#F3F4F6]">
                {overview?.active_scenario || '—'}
              </span>
            </div>
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Control Mode</span>
              <span className="font-mono font-semibold text-[#60A5FA] truncate block">
                {overview?.ai_control_mode || '—'}
              </span>
            </div>
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Phasing</span>
              <span className="font-mono font-semibold text-[#F3F4F6]">
                {overview?.signal_mode === 'one_by_one' ? '4-Phase' : '2-Phase'}
              </span>
            </div>
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Avg Speed</span>
              <span className="font-mono font-semibold text-[#22C55E]">
                {overview?.avg_speed_kmh ?? '—'} km/h
              </span>
            </div>
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Queue / Wait</span>
              <span className="font-mono font-semibold text-[#F59E0B]">
                {overview?.total_queue_length_m ?? '—'}m / {latestWaitTime ?? '—'}s
              </span>
            </div>
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-3.5">
              <span className="text-xs text-[#9CA3AF] block">Throughput</span>
              <span className="font-mono font-semibold text-[#F3F4F6]">
                {overview?.throughput_vph ?? '—'} vph
              </span>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row gap-2.5">
            <input
              type="text"
              value={runName}
              onChange={(e) => setRunName(e.target.value)}
              placeholder="Experiment label (e.g., Fixed Schedule Baseline or Adaptive Rush Hour)..."
              className="flex-1 bg-[#11161D] border border-[#273242] rounded-lg px-3.5 py-2.5 text-sm text-[#F3F4F6] placeholder-[#6B7280] focus:outline-none focus:border-[#3B82F6]"
            />
            <button
              type="button"
              onClick={handleCapture}
              disabled={!overview}
              className="px-4 py-2.5 rounded-lg bg-[#3B82F6] hover:bg-[#2563EB] text-white text-sm font-medium flex items-center justify-center gap-2 transition-colors disabled:opacity-50 shrink-0"
            >
              <Camera className="w-4 h-4" />
              <span>Capture Live Snapshot</span>
            </button>
          </div>

          {snapshots.length === 0 ? (
            <div className="bg-[#11161D] border border-[#273242] rounded-lg p-5 text-center text-sm text-[#9CA3AF]">
              No snapshots captured in this session yet. Click <strong>Capture Live Snapshot</strong> while running different scenarios or Fixed vs Adaptive timing to compare real observed results.
            </div>
          ) : (
            <div className="space-y-4">
              <div className="overflow-x-auto bg-[#11161D] border border-[#273242] rounded-lg">
                <table className="w-full text-left text-sm font-mono">
                  <thead className="text-[#9CA3AF] border-b border-[#273242]">
                    <tr>
                      <th className="p-3 font-medium">Experiment</th>
                      <th className="p-3 font-medium">Scenario / Mode</th>
                      <th className="p-3 font-medium">Vehicles</th>
                      <th className="p-3 font-medium">Speed</th>
                      <th className="p-3 font-medium">Queue</th>
                      <th className="p-3 font-medium">Wait</th>
                      <th className="p-3 font-medium">Throughput</th>
                      <th className="p-3 font-medium">LOS</th>
                      <th className="p-3 font-medium"></th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#273242]">
                    {snapshots.map((snap) => (
                      <tr key={snap.id} className="hover:bg-[#1E2734]/40">
                        <td className="p-3 font-sans">
                          <div className="font-medium text-[#F3F4F6]">{snap.name}</div>
                          <div className="text-xs font-mono text-[#6B7280]">
                            {snap.id} • {snap.capturedTimeLabel}
                          </div>
                        </td>
                        <td className="p-3">
                          <StatusBadge variant="neutral">{snap.scenario}</StatusBadge>
                          <div className="text-xs text-[#9CA3AF] mt-1">{snap.controlMode}</div>
                        </td>
                        <td className="p-3 text-[#F3F4F6]">{snap.vehicles}</td>
                        <td className="p-3 text-[#22C55E]">{snap.avgSpeed} km/h</td>
                        <td className="p-3 text-[#F59E0B]">{snap.queueLength} m</td>
                        <td className="p-3 text-[#F3F4F6]">{snap.waitingTime} s</td>
                        <td className="p-3 text-[#60A5FA]">{snap.throughput} vph</td>
                        <td className="p-3 text-[#F3F4F6]">LOS {snap.los}</td>
                        <td className="p-3 text-right">
                          <button
                            type="button"
                            onClick={() => removeSnapshot(snap.id)}
                            className="p-1 text-[#6B7280] hover:text-[#EF4444]"
                            title="Delete snapshot"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {snapshots.length >= 2 && (
                <div className="bg-[#11161D] border border-[#273242] rounded-lg p-4">
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-xs font-semibold text-[#F3F4F6]">
                      Captured Runs Comparison (Speed vs Queue vs Wait)
                    </span>
                    <button
                      type="button"
                      onClick={clearSnapshots}
                      className="text-[11px] text-[#9CA3AF] hover:text-[#EF4444]"
                    >
                      Clear All
                    </button>
                  </div>
                  <div className="h-[200px] w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={[...snapshots].reverse()}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#273242" vertical={false} />
                        <XAxis dataKey="name" stroke="#6B7280" fontSize={11} tickLine={false} />
                        <YAxis stroke="#6B7280" fontSize={11} tickLine={false} axisLine={false} />
                        <Tooltip
                          contentStyle={{
                            backgroundColor: '#171E28',
                            borderColor: '#273242',
                            borderRadius: '8px',
                            color: '#F3F4F6',
                            fontSize: '12px',
                          }}
                        />
                        <Bar dataKey="avgSpeed" name="Avg Speed (km/h)" fill="#22C55E" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="queueLength" name="Queue (m)" fill="#F59E0B" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="waitingTime" name="Wait (s)" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </SectionCard>

      <SectionCard
        title="Telemetry Dataset Stream"
        subtitle="Recent recorded intervals from GET /api/v1/dataset/preview"
        icon={Database}
      >
        <div className="overflow-x-auto rounded-lg border border-[#273242]">
          <table className="w-full text-left text-sm font-mono">
            <thead className="bg-[#11161D] text-[#9CA3AF] border-b border-[#273242]">
              <tr>
                {columns.map((col, idx) => (
                  <th key={idx} className="px-3.5 py-2.5 font-medium whitespace-nowrap">
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[#273242] bg-[#171E28]">
              {rows.length === 0 ? (
                <tr>
                  <td colSpan={Math.max(columns.length, 1)} className="px-4 py-6 text-center text-[#9CA3AF]">
                    Waiting for dataset telemetry rows...
                  </td>
                </tr>
              ) : (
                rows.map((row, rIdx) => (
                  <tr key={rIdx} className="hover:bg-[#1E2734]/50">
                    {row.map((cell, cIdx) => (
                      <td key={cIdx} className="px-3.5 py-2.5 text-[#F3F4F6] whitespace-nowrap">
                        {cell}
                      </td>
                    ))}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </SectionCard>

      <SectionCard
        title="System Event Audit Log"
        subtitle="Chronological execution records from /api/v1/logs & /ws/logs"
        icon={Terminal}
      >
        <div className="h-56 overflow-y-auto bg-[#11161D] border border-[#273242] rounded-lg p-3.5 font-mono text-xs space-y-2">
          {liveLogs.slice(0, 40).map((log, i) => (
            <div key={i} className="flex items-start gap-2">
              <span className="text-[#6B7280] shrink-0">[{log.timestamp}]</span>
              <span className="text-[#60A5FA] shrink-0">{log.source}:</span>
              <span className="text-[#D1D5DB] break-words">{log.message}</span>
            </div>
          ))}
        </div>
      </SectionCard>
    </div>
  );
}
