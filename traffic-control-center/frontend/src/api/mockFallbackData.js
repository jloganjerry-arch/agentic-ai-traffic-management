/**
 * High-fidelity fallback telemetry data for offline / standalone preview mode.
 */

export const mockOverview = {
  total_vehicle_count: 148,
  avg_speed_kmh: 34.2,
  total_queue_length_m: 14.5,
  avg_density_veh_km: 26.8,
  throughput_vph: 1890,
  level_of_service: 'B',
  active_signals: 4,
  ai_control_mode: 'Supervisory Adaptive',
  current_signal_phase: 'NS GREEN',
  signal_mode: 'one_by_one',
  active_scenario: 'normal',
  confidence: 'exact',
};

export const mockApproaches = {
  approaches: [
    {
      approach_id: 'north',
      direction: 'North',
      vehicle_count: 42,
      avg_speed_kmh: 31.4,
      queue_length_m: 16.2,
      density_veh_km: 28.5,
      congestion_index: 38,
      level_of_service: 'B',
      lane_distribution: [14, 18, 10],
      green_duration_s: 35,
    },
    {
      approach_id: 'south',
      direction: 'South',
      vehicle_count: 36,
      avg_speed_kmh: 35.8,
      queue_length_m: 11.4,
      density_veh_km: 24.1,
      congestion_index: 28,
      level_of_service: 'A',
      lane_distribution: [12, 14, 10],
      green_duration_s: 30,
    },
    {
      approach_id: 'east',
      direction: 'East',
      vehicle_count: 38,
      avg_speed_kmh: 33.2,
      queue_length_m: 15.0,
      density_veh_km: 27.2,
      congestion_index: 34,
      level_of_service: 'B',
      lane_distribution: [15, 12, 11],
      green_duration_s: 25,
    },
    {
      approach_id: 'west',
      direction: 'West',
      vehicle_count: 32,
      avg_speed_kmh: 36.5,
      queue_length_m: 9.8,
      density_veh_km: 21.4,
      congestion_index: 22,
      level_of_service: 'A',
      lane_distribution: [10, 12, 10],
      green_duration_s: 25,
    },
  ],
  vehicles: [
    { id: 'veh-N01', direction: 'North', distance: 65, speed: 28, type: 'car', maneuver: 'straight', isStopped: false },
    { id: 'veh-N02', direction: 'North', distance: 120, speed: 32, type: 'suv', maneuver: 'right', isStopped: false },
    { id: 'veh-S01', direction: 'South', distance: 50, speed: 30, type: 'bus', maneuver: 'straight', isStopped: false },
    { id: 'veh-S02', direction: 'South', distance: 110, speed: 34, type: 'car', maneuver: 'left', isStopped: false },
    { id: 'veh-E01', direction: 'East', distance: 40, speed: 25, type: 'truck', maneuver: 'straight', isStopped: false },
    { id: 'veh-E02', direction: 'East', distance: 95, speed: 31, type: 'car', maneuver: 'left', isStopped: false },
    { id: 'veh-W01', direction: 'West', distance: 55, speed: 33, type: 'car', maneuver: 'straight', isStopped: false },
    { id: 'veh-W02', direction: 'West', distance: 130, speed: 35, type: 'motorcycle', maneuver: 'right', isStopped: false },
  ]
};

export const mockSignals = {
  signals: [
    { signal_id: 'SIG-N01', direction: 'North', state: 'GREEN', timer_remaining: 30, mode: 'AI-Adaptive', phase_id: 1, max_timer: 30, queue_length: 16 },
    { signal_id: 'SIG-S01', direction: 'South', state: 'GREEN', timer_remaining: 30, mode: 'AI-Adaptive', phase_id: 1, max_timer: 30, queue_length: 11 },
    { signal_id: 'SIG-E01', direction: 'East', state: 'RED', timer_remaining: 34, mode: 'AI-Adaptive', phase_id: 2, max_timer: 25, queue_length: 15 },
    { signal_id: 'SIG-W01', direction: 'West', state: 'RED', timer_remaining: 34, mode: 'AI-Adaptive', phase_id: 2, max_timer: 25, queue_length: 10 },
  ],
  current_phase: 1,
  cycle_length_s: 64,
  adaptive_status: 'NOMINAL',
};

export const mockAgents = {
  agents: [
    { id: 'agent-1', name: 'Traffic Monitoring Agent', role: 'Telemetry Ingestion', status: 'ACTIVE', latency_ms: 5, task: 'Reading SUMO & TraCI Sensors', stage: 'Monitoring' },
    { id: 'agent-2', name: 'Traffic Analysis Agent', role: 'Congestion Analytics', status: 'ACTIVE', latency_ms: 7, task: 'Calculating Density & HCM LOS', stage: 'Analysis' },
    { id: 'agent-3', name: 'Signal Optimization Agent', role: 'Timing Plan Generator', status: 'ACTIVE', latency_ms: 11, task: 'Webster Split Allocation', stage: 'Optimization' },
    { id: 'agent-4', name: 'Supervisor Agent', role: 'Policy & Fairness', status: 'ACTIVE', latency_ms: 4, task: 'Arbitrating Arterial Fairness', stage: 'Supervisor' },
    { id: 'agent-5', name: 'Traffic Safety Agent', role: 'Physical Clearance Gatekeeper', status: 'ACTIVE', latency_ms: 3, task: 'Dilemma Zone Mutual Exclusion Verified', stage: 'Safety' },
  ]
};

export const mockTrends = {
  source: 'traCI_realtime',
  confidence: 'exact',
  volume_over_time: [
    { time: '08:00', volume: 820, speed: 42.1 },
    { time: '08:05', volume: 940, speed: 40.5 },
    { time: '08:10', volume: 1120, speed: 38.2 },
    { time: '08:15', volume: 1380, speed: 35.4 },
    { time: '08:20', volume: 1520, speed: 33.1 },
    { time: '08:25', volume: 1680, speed: 31.8 },
    { time: '08:30', volume: 1840, speed: 34.2 },
  ]
};

export const mockPredictions = {
  horizons: {
    horizon_15m: {
      horizon_minutes: 15,
      target_time: '08:45:00',
      projected_vehicle_count: 158,
      projected_avg_speed_kmh: 32.8,
      projected_queue_length_m: 15.4,
      projected_density_veh_km: 27.5,
      projected_congestion_level: 'Optimal',
      projected_level_of_service: 'B',
      bottleneck_risk_score: 28,
      primary_risk_approach: 'North Corridor',
      confidence: 0.94,
      action_code: 'GLIDE_SPLIT_HOLD',
      ai_recommendation: 'Maintain green wave band on primary arterial with +4s platoon extension.'
    },
    horizon_30m: {
      horizon_minutes: 30,
      target_time: '09:00:00',
      projected_vehicle_count: 172,
      projected_avg_speed_kmh: 29.4,
      projected_queue_length_m: 19.8,
      projected_density_veh_km: 32.1,
      projected_congestion_level: 'Moderate',
      projected_level_of_service: 'C',
      bottleneck_risk_score: 44,
      primary_risk_approach: 'East Expressway',
      confidence: 0.91,
      action_code: 'ADAPTIVE_SPLIT_BALANCING',
      ai_recommendation: 'Pre-allocate +8s green split to Eastbound approach to clear morning rush peak.'
    },
    horizon_60m: {
      horizon_minutes: 60,
      target_time: '09:30:00',
      projected_vehicle_count: 135,
      projected_avg_speed_kmh: 36.2,
      projected_queue_length_m: 11.2,
      projected_density_veh_km: 23.8,
      projected_congestion_level: 'Optimal',
      projected_level_of_service: 'A',
      bottleneck_risk_score: 18,
      primary_risk_approach: 'North Corridor',
      confidence: 0.88,
      action_code: 'NOMINAL_COORDINATION',
      ai_recommendation: 'Traffic volume returning to steady state. Transition to standard arterial cycle.'
    }
  }
};
