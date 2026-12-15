import React from 'react';
import { SectionCard } from '../layout/SectionCard';
import { useAIDecision } from '../../api/queries/useAIDecision';
import { Cpu, CheckCircle, ShieldCheck, ShieldAlert, AlertTriangle } from 'lucide-react';

export function AIDecisionPanel() {
  const { data: decision } = useAIDecision();

  const safetyValidation = decision?.safety_validation || null;
  const safetyStatus = decision?.safety_status || safetyValidation?.status || 'NOT_VERIFIABLE';
  const safetyMode = (decision?.safety_mode || 'enforced').toUpperCase();
  const safetyChecks = Array.isArray(safetyValidation?.safety_checks) ? safetyValidation.safety_checks : [];
  const passedCount = safetyChecks.filter((c) => c.passed).length;

  const isSafe = safetyStatus === 'SAFE_TO_EXECUTE';
  const isUnverifiable = safetyStatus === 'NOT_VERIFIABLE';

  const safetyBadgeClass = isSafe
    ? 'text-[#22C55E] border-[#22C55E]/30'
    : isUnverifiable
    ? 'text-[#F59E0B] border-[#F59E0B]/40'
    : 'text-[#EF4444] border-[#EF4444]/40';

  const SafetyIcon = isSafe ? ShieldCheck : isUnverifiable ? AlertTriangle : ShieldAlert;

  return (
    <SectionCard title="Active Supervisory Decision & Safety Audit" icon={Cpu}>
      <div className="bg-[#151F2D] p-4 rounded-xl border border-[#263548] space-y-3 select-none">
        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#263548] pb-2.5">
          <div className="flex items-center space-x-2">
            <span className="text-xs text-[#94A3B8]">Decision Ref:</span>
            <span className="font-mono text-xs text-[#22B8CF] font-bold">
              {decision?.decision_id ?? 'DEC-INIT-001'}
            </span>
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-[10px] text-[#94A3B8] bg-[#0F1720] px-2 py-0.5 rounded border border-[#263548] font-mono">
              {safetyMode === 'ENFORCED' ? 'HARD GATE' : 'SHADOW AUDIT'}
            </span>
            <span className={`text-[10px] bg-[#192536] px-2 py-0.5 rounded border font-mono font-medium flex items-center space-x-1 ${safetyBadgeClass}`}>
              <SafetyIcon className="w-3 h-3" />
              <span>{safetyStatus}</span>
            </span>
            <span className="text-[10px] text-[#22B8CF] bg-[#192536] px-2 py-0.5 rounded border border-[#22B8CF]/30 font-mono font-medium flex items-center space-x-1">
              <CheckCircle className="w-3 h-3" />
              <span>{decision?.supervisor_status ?? 'PENDING'}</span>
            </span>
          </div>
        </div>

        {/* Operational Readout Table */}
        <div className="space-y-1.5 text-xs">
          <div className="flex items-center justify-between py-1 border-b border-[#263548]/60">
            <span className="text-[#94A3B8]">Optimization Action:</span>
            <span className="text-[#E5E7EB] font-mono font-semibold">{decision?.action ?? 'CYCLE'}</span>
          </div>
          <div className="flex items-center justify-between py-1 border-b border-[#263548]/60">
            <span className="text-[#94A3B8]">Target Approach:</span>
            <span className="text-[#E5E7EB] font-medium">{decision?.target_approach ?? '—'}</span>
          </div>
          <div className="flex items-center justify-between py-1 border-b border-[#263548]/60">
            <span className="text-[#94A3B8]">Green Time Allocation:</span>
            <span className="text-[#22C55E] font-mono font-bold">
              {decision?.prev_green_time ?? '—'}s → {decision?.duration_seconds ?? '—'}s
            </span>
          </div>
          <div className="flex items-center justify-between py-1 border-b border-[#263548]/60">
            <span className="text-[#94A3B8]">Congestion Condition:</span>
            <span className="text-[#E5E7EB] font-medium">
              {decision?.congestion_level ?? '—'}{' '}
              {decision?.traffic_score != null ? `(Score: ${decision.traffic_score})` : ''}
            </span>
          </div>
          <div className="flex items-center justify-between py-1">
            <span className="text-[#94A3B8]">Hardware / MQTT Gate:</span>
            <span
              className={`font-mono font-medium ${
                decision?.mqtt_status === 'BLOCKED_BY_SAFETY'
                  ? 'text-[#EF4444]'
                  : decision?.mqtt_status === 'PUBLISHED'
                  ? 'text-[#22C55E]'
                  : 'text-[#22B8CF]'
              }`}
            >
              {decision?.mqtt_status ?? 'NOT_DISPATCHED'} • ESP32: {decision?.esp32_status ?? 'NOT_DISPATCHED'}
            </span>
          </div>
        </div>

        {/* Dynamic Live Safety Agent Checks */}
        <div className="pt-2 border-t border-[#263548] space-y-2">
          <div className="text-[10px] font-semibold text-[#94A3B8] uppercase tracking-wider flex items-center justify-between">
            <span>Agent 5 Physical Safety Validation Checks:</span>
            <span className={`font-mono ${isSafe ? 'text-[#22C55E]' : isUnverifiable ? 'text-[#F59E0B]' : 'text-[#EF4444]'}`}>
              {safetyChecks.length > 0
                ? isUnverifiable
                  ? 'NOT VERIFIABLE'
                  : `${passedCount}/${safetyChecks.length} PASSED`
                : 'AWAITING PIPELINE TICK'}
            </span>
          </div>

          {safetyChecks.length === 0 ? (
            <div className="bg-[#0F1720] px-2.5 py-2 rounded border border-[#263548] text-[10px] font-mono text-[#94A3B8]">
              No completed Agent 5 safety evaluation snapshot received yet.
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[10px] font-mono">
              {safetyChecks.map((chk, idx) => {
                const verifiable = chk.verifiable !== false;
                const badgeText = !verifiable ? 'NOT VERIFIABLE' : chk.passed ? 'PASSED' : 'HOLD';
                const badgeColor = !verifiable
                  ? 'text-[#F59E0B]'
                  : chk.passed
                  ? 'text-[#22C55E]'
                  : 'text-[#EF4444]';
                const label = String(chk.check_name || `CHECK_${idx + 1}`).replace(/_/g, ' ');
                return (
                  <div
                    key={chk.check_name || idx}
                    title={chk.detail || ''}
                    className="bg-[#0F1720] px-2.5 py-1.5 rounded border border-[#263548] flex items-center justify-between gap-2"
                  >
                    <span className="text-[#94A3B8] truncate">{label}</span>
                    <span className={`${badgeColor} font-bold shrink-0`}>{badgeText}</span>
                  </div>
                );
              })}
            </div>
          )}

          {safetyValidation?.safety_rationale && (
            <p className="text-[11px] text-[#94A3B8] leading-snug">
              {safetyValidation.safety_rationale}
            </p>
          )}
          <p className="text-[10px] text-[#64748B] leading-tight">
            {safetyValidation?.prototype_disclaimer ??
              'Analytical prototype safety model assumptions (t_r = 1.0s, a = 3.5 m/s^2); does not claim physical road safety certification.'}
          </p>
        </div>
      </div>
    </SectionCard>
  );
}
