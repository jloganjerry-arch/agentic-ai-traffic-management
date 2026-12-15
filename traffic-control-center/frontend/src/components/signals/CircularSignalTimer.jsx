import React from 'react';

/**
 * CircularSignalTimer - Clean, minimal SVG countdown gauge bound to backend timing.
 */
export function CircularSignalTimer({
  remaining = 0,
  total = 30,
  state = 'RED',
  size = 56,
  strokeWidth = 4,
}) {
  const radius = (size - strokeWidth * 2) / 2;
  const circumference = 2 * Math.PI * radius;

  const validTotal = Math.max(total, 1);
  const validRemaining = Math.max(0, remaining);
  const progress = Math.min(1, Math.max(0, validRemaining / validTotal));
  const strokeDashoffset = circumference - progress * circumference;

  const stateConfig = {
    GREEN: {
      stroke: '#22C55E',
      textColor: 'text-[#22C55E]',
      label: 'GO',
    },
    YELLOW: {
      stroke: '#F59E0B',
      textColor: 'text-[#F59E0B]',
      label: 'CLEAR',
    },
    RED: {
      stroke: '#EF4444',
      textColor: 'text-[#EF4444]',
      label: 'STOP',
    },
  };

  const config = stateConfig[state] || stateConfig.RED;

  return (
    <div className="flex flex-col items-center justify-center select-none">
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="transform -rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke="#273242"
            strokeWidth={strokeWidth}
            fill="transparent"
          />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke={config.stroke}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            fill="transparent"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            style={{ transition: 'stroke-dashoffset 0.5s ease-out' }}
          />
        </svg>

        <div className="absolute inset-0 flex items-center justify-center">
          <span className={`text-sm font-semibold font-mono ${config.textColor}`}>
            {validRemaining}s
          </span>
        </div>
      </div>

      <span className="mt-1 text-[11px] font-mono text-[#9CA3AF] uppercase">
        {config.label}
      </span>
    </div>
  );
}
