import React, { memo } from 'react';

/**
 * SignalRenderer - Visualizes 4 Smart Signal Controllers precisely at corner stop bars (North, South, East, West).
 * Features realistic 3-lamp LED housing (Red, Yellow, Green), high-intensity optical glow halos,
 * and adaptive timing status badges showing real-time environmental adaptations (Platoon extensions, Gap-Out, Rush Hour, Emergency).
 */
export const SignalRenderer = memo(function SignalRenderer({
  signals = []
}) {
  const getSignalForDirection = (dir) => {
    const s = signals.find((s) => s.direction?.toLowerCase() === dir.toLowerCase());
    if (s && s.state) return s;
    const isNS = dir.toLowerCase() === 'north' || dir.toLowerCase() === 'south';
    return {
      state: isNS ? 'GREEN' : 'RED',
      timer_remaining: 30,
      adaptive_action: 'NOMINAL',
      adaptive_reason: ''
    };
  };

  // Indian LHD left-side curbside signal poles facing incoming traffic
  const signalConfigs = [
    { dir: 'North', label: 'NORTH', cx: 246, cy: 148, badgeSide: 'right' },
    { dir: 'South', label: 'SOUTH', cx: 154, cy: 252, badgeSide: 'left' },
    { dir: 'West',  label: 'WEST',  cx: 154, cy: 148, badgeSide: 'left' },
    { dir: 'East',  label: 'EAST',  cx: 246, cy: 252, badgeSide: 'right' },
  ];

  return (
    <g className="traffic-signals-layer select-none">
      {signalConfigs.map(({ dir, label, cx, cy, badgeSide }) => {
        const sig = getSignalForDirection(dir);
        const state = (sig.state || 'GREEN').toUpperCase();
        const isRed = state === 'RED';
        const isYellow = state === 'YELLOW';
        const isGreen = state === 'GREEN';

        const activeColor = isYellow ? '#F59E0B' : (isRed ? '#EF4444' : '#10B981');
        const remainingSeconds = sig.timer_remaining !== undefined ? sig.timer_remaining : (sig.remaining_time || 0);

        // Environmental adaptive status detection
        const adaptiveAction = sig.adaptive_action || 'NOMINAL';
        const isExtending = isGreen && (adaptiveAction.includes('EXTEND') || sig.is_extending);
        const isGapOut = adaptiveAction.includes('GAP-OUT') || sig.is_gap_out;
        const isEmergency = adaptiveAction.includes('EMERGENCY') || sig.is_emergency;

        // Dynamic badge label and medium-sized dimensions
        let badgeText = `${remainingSeconds}s`;
        let badgeWidth = 52;
        let badgeHeight = 24;
        let badgeStroke = activeColor;
        let badgeBg = isYellow
          ? 'rgba(245, 158, 11, 0.22)'
          : (isGreen ? 'rgba(16, 185, 129, 0.20)' : 'rgba(239, 68, 68, 0.20)');
        let textColor = isYellow ? '#FDE68A' : (isGreen ? '#6EE7B7' : '#FCA5A5');
        let fontSize = 13.5;

        if (isEmergency) {
          badgeText = isGreen ? 'PRIORITY' : 'HOLD';
          badgeWidth = 66;
          badgeStroke = isGreen ? '#10B981' : '#EF4444';
          textColor = isGreen ? '#6EE7B7' : '#FCA5A5';
          fontSize = 11;
        } else if (isGapOut) {
          badgeText = 'GAP-OUT';
          badgeWidth = 62;
          badgeStroke = '#F59E0B';
          badgeBg = 'rgba(245, 158, 11, 0.35)';
          textColor = '#FEF3C7';
          fontSize = 11;
        } else if (isExtending) {
          badgeText = `${remainingSeconds}s ⚡`;
          badgeWidth = 58;
          badgeStroke = '#06B6D4';
          badgeBg = 'rgba(6, 182, 212, 0.25)';
          textColor = '#67E8F9';
          fontSize = 13;
        } else if (isYellow) {
          badgeText = `${remainingSeconds}s YEL`;
          badgeWidth = 62;
          fontSize = 11.5;
        }

        // Positioning: housing width is 24px (half-width 12px), clean 6px margin to badge
        const housingRadius = 12;
        const margin = 6;
        const badgeX = badgeSide === 'left'
          ? cx - housingRadius - margin - badgeWidth
          : cx + housingRadius + margin;
        const badgeCenterX = badgeX + badgeWidth / 2;
        const badgeY = cy - badgeHeight / 2;

        return (
          <g key={`sig-head-${dir}`} className="transition-all duration-300">
            {/* Signal Box Housing */}
            <rect
              x={cx - housingRadius}
              y={cy - housingRadius}
              width={housingRadius * 2}
              height={housingRadius * 2}
              rx="5"
              fill="#060A17"
              stroke={isExtending ? '#06B6D4' : (isYellow ? '#D97706' : (isRed ? '#991B1B' : '#065F46'))}
              strokeWidth={isExtending ? '1.8' : '1.4'}
              style={{
                filter: isExtending
                  ? 'drop-shadow(0 0 10px rgba(6,182,212,0.6))'
                  : isYellow
                  ? 'drop-shadow(0 0 8px rgba(245,158,11,0.5))'
                  : isGreen
                  ? 'drop-shadow(0 0 8px rgba(16,185,129,0.4))'
                  : 'drop-shadow(0 2px 6px rgba(0,0,0,0.9))'
              }}
            />

            {/* Glowing Active LED Indicator Circle */}
            <circle
              cx={cx}
              cy={cy}
              r="7.5"
              fill={activeColor}
              style={{ filter: `drop-shadow(0 0 ${isYellow ? '10px' : '8px'} ${activeColor})` }}
              className="transition-all duration-300"
            />

            {/* Specular Highlight dot on LED */}
            <circle cx={cx - 2.5} cy={cy - 2.5} r="2.2" fill="rgba(255,255,255,0.45)" />

            {/* Medium-Sized Signal State / Countdown Badge */}
            <rect
              x={badgeX}
              y={badgeY}
              width={badgeWidth}
              height={badgeHeight}
              rx="5"
              fill={badgeBg}
              stroke={badgeStroke}
              strokeWidth={isExtending || isGapOut ? '1.8' : (isYellow ? '1.5' : '1.2')}
              className={isExtending ? 'animate-pulse' : ''}
              opacity="0.98"
              style={{
                filter: isExtending
                  ? 'drop-shadow(0 0 8px rgba(6,182,212,0.5))'
                  : isGreen
                  ? 'drop-shadow(0 0 6px rgba(16,185,129,0.35))'
                  : isYellow
                  ? 'drop-shadow(0 0 6px rgba(245,158,11,0.4))'
                  : 'drop-shadow(0 0 6px rgba(239,68,68,0.35))'
              }}
            />
            <text
              x={badgeCenterX}
              y={cy}
              dominantBaseline="central"
              textAnchor="middle"
              fill={textColor}
              fontSize={fontSize}
              className="font-mono font-bold select-none uppercase tracking-tight"
            >
              {badgeText}
            </text>

            {/* Micro Adaptive Indicator Pill when extending or gap-out */}
            {isExtending && (
              <g transform={`translate(${badgeCenterX - 21}, ${badgeY - 11})`}>
                <rect width="42" height="9" rx="2.5" fill="#0E7490" stroke="#22D3EE" strokeWidth="0.6" />
                <text x="21" y="5" dominantBaseline="central" textAnchor="middle" fill="#CFFAFE" fontSize="6" className="font-mono font-bold">
                  +4s ADAPT
                </text>
              </g>
            )}
            {isGapOut && (
              <g transform={`translate(${badgeCenterX - 21}, ${badgeY - 11})`}>
                <rect width="42" height="9" rx="2.5" fill="#78350F" stroke="#F59E0B" strokeWidth="0.6" />
                <text x="21" y="5" dominantBaseline="central" textAnchor="middle" fill="#FEF3C7" fontSize="6" className="font-mono font-bold">
                  CLEARED
                </text>
              </g>
            )}
          </g>
        );
      })}
    </g>
  );
});
