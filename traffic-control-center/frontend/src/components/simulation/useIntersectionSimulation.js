import { useCallback, useMemo, useRef } from 'react';
import { useScenarioStore } from '../../store/scenarioStore';
import { normalizeVehicleType, VEHICLE_CLASS_SPECS as COORD_VEHICLE_SPECS } from './3d/sumoCoordTransform';

/**
 * Class-specific physical parameters inspired by MovSim IDM heterogeneous traffic
 * and urban mixed-fleet dynamics (Car, Bike, Bus, Truck, Auto-Rickshaw).
 */
export const VEHICLE_CLASS_SPECS = {
  car: {
    label: 'Car',
    maxSpeedKmh: 42,
    accelRate: 2.8,
    brakeRate: 4.4,
    minGapPx: 32,
    desiredHeadwayS: 1.2,
  },
  bike: {
    label: 'Bike',
    maxSpeedKmh: 46,
    accelRate: 3.6,
    brakeRate: 5.0,
    minGapPx: 25,
    desiredHeadwayS: 0.9,
  },
  bus: {
    label: 'Bus',
    maxSpeedKmh: 30,
    accelRate: 1.5,
    brakeRate: 2.9,
    minGapPx: 42,
    desiredHeadwayS: 1.7,
  },
  truck: {
    label: 'Truck',
    maxSpeedKmh: 28,
    accelRate: 1.3,
    brakeRate: 2.6,
    minGapPx: 44,
    desiredHeadwayS: 1.8,
  },
  auto_rickshaw: {
    label: 'Auto',
    maxSpeedKmh: 34,
    accelRate: 2.3,
    brakeRate: 3.8,
    minGapPx: 28,
    desiredHeadwayS: 1.1,
  },
  ambulance: {
    label: 'Ambulance',
    maxSpeedKmh: 52,
    accelRate: 3.8,
    brakeRate: 5.2,
    minGapPx: 36,
    desiredHeadwayS: 1.0,
  },
  fire: {
    label: 'Fire Engine',
    maxSpeedKmh: 48,
    accelRate: 2.6,
    brakeRate: 4.0,
    minGapPx: 44,
    desiredHeadwayS: 1.2,
  },
  police: {
    label: 'Police',
    maxSpeedKmh: 54,
    accelRate: 4.0,
    brakeRate: 5.4,
    minGapPx: 34,
    desiredHeadwayS: 1.0,
  },
};

/**
 * Computes exact (x, y) coordinates, heading angle, turn blinkers, and metadata
 * using Indian Left-Hand Driving (LHD / Keep-Left) intersection geometry:
 * - Incoming Left Lanes: North x=215, South x=185, West y=185, East y=215
 * - Left Turn: Tight near-corner inner-curb arc (15px radius)
 * - Right Turn: Wide cross-junction Bezier curve (60px span)
 */
export function computeIndianLhdTrajectory(
  direction,
  maneuver,
  d,
  isStopped,
  isMerging = false
) {
  const cleanDir = (direction || 'North').toLowerCase();

  let x = 200;
  let y = 200;
  let angle = 0;
  let turnSignal = 'none';
  let destination = 'Unknown';
  let maneuverLabel = 'Straight';

  const laneOffset = isMerging ? 8 : 0;

  if (cleanDir.includes('north')) {
    if (maneuver === 'left') {
      destination = 'East';
      maneuverLabel = 'Left Turn ↰ (N → E)';
      turnSignal = 'left';
      if (d <= 170) {
        x = 215 - laneOffset;
        y = d;
        angle = 180;
      } else if (d <= 200) {
        const p = (d - 170) / 30;
        x = 230 - 15 * Math.cos((p * Math.PI) / 2);
        y = 170 + 15 * Math.sin((p * Math.PI) / 2);
        angle = 180 - p * 90;
      } else {
        y = 185;
        x = 230 + (d - 200);
        angle = 90;
        if (d > 240) turnSignal = 'none';
      }
    } else if (maneuver === 'right') {
      destination = 'West';
      maneuverLabel = 'Right Turn ↱ (N → W)';
      turnSignal = 'right';
      if (d <= 170) {
        x = 215 - laneOffset;
        y = d;
        angle = 180;
      } else if (d <= 230) {
        const p = (d - 170) / 60;
        x = 215 - 45 * (p * p);
        y = 170 + 45 * (2 * p - p * p);
        angle = 180 + p * 90;
      } else {
        y = 215;
        x = 170 - (d - 230);
        angle = 270;
        if (d > 270) turnSignal = 'none';
      }
    } else {
      destination = 'South';
      maneuverLabel = 'Straight ↓ (N → S)';
      x = 215 - laneOffset;
      y = d;
      angle = 180;
      turnSignal = 'none';
    }
  } else if (cleanDir.includes('south')) {
    if (maneuver === 'left') {
      destination = 'West';
      maneuverLabel = 'Left Turn ↰ (S → W)';
      turnSignal = 'left';
      if (d <= 170) {
        x = 185 + laneOffset;
        y = 400 - d;
        angle = 0;
      } else if (d <= 200) {
        const p = (d - 170) / 30;
        x = 170 + 15 * Math.cos((p * Math.PI) / 2);
        y = 230 - 15 * Math.sin((p * Math.PI) / 2);
        angle = 360 - p * 90;
      } else {
        y = 215;
        x = 170 - (d - 200);
        angle = 270;
        if (d > 240) turnSignal = 'none';
      }
    } else if (maneuver === 'right') {
      destination = 'East';
      maneuverLabel = 'Right Turn ↱ (S → E)';
      turnSignal = 'right';
      if (d <= 170) {
        x = 185 + laneOffset;
        y = 400 - d;
        angle = 0;
      } else if (d <= 230) {
        const p = (d - 170) / 60;
        x = 185 + 45 * (p * p);
        y = 230 - 45 * (2 * p - p * p);
        angle = p * 90;
      } else {
        y = 185;
        x = 230 + (d - 230);
        angle = 90;
        if (d > 270) turnSignal = 'none';
      }
    } else {
      destination = 'North';
      maneuverLabel = 'Straight ↑ (S → N)';
      x = 185 + laneOffset;
      y = 400 - d;
      angle = 0;
      turnSignal = 'none';
    }
  } else if (cleanDir.includes('west')) {
    if (maneuver === 'left') {
      destination = 'North';
      maneuverLabel = 'Left Turn ↰ (W → N)';
      turnSignal = 'left';
      if (d <= 170) {
        x = d;
        y = 185 + laneOffset;
        angle = 90;
      } else if (d <= 200) {
        const p = (d - 170) / 30;
        x = 170 + 15 * Math.sin((p * Math.PI) / 2);
        y = 170 + 15 * Math.cos((p * Math.PI) / 2);
        angle = 90 - p * 90;
      } else {
        x = 185;
        y = 170 - (d - 200);
        angle = 0;
        if (d > 240) turnSignal = 'none';
      }
    } else if (maneuver === 'right') {
      destination = 'South';
      maneuverLabel = 'Right Turn ↱ (W → S)';
      turnSignal = 'right';
      if (d <= 170) {
        x = d;
        y = 185 + laneOffset;
        angle = 90;
      } else if (d <= 230) {
        const p = (d - 170) / 60;
        x = 170 + 45 * (2 * p - p * p);
        y = 185 + 45 * (p * p);
        angle = 90 + p * 90;
      } else {
        x = 215;
        y = 230 + (d - 230);
        angle = 180;
        if (d > 270) turnSignal = 'none';
      }
    } else {
      destination = 'East';
      maneuverLabel = 'Straight → (W → E)';
      x = d;
      y = 185 + laneOffset;
      angle = 90;
      turnSignal = 'none';
    }
  } else {
    if (maneuver === 'left') {
      destination = 'South';
      maneuverLabel = 'Left Turn ↰ (E → S)';
      turnSignal = 'left';
      if (d <= 170) {
        x = 400 - d;
        y = 215 - laneOffset;
        angle = 270;
      } else if (d <= 200) {
        const p = (d - 170) / 30;
        x = 230 - 15 * Math.sin((p * Math.PI) / 2);
        y = 230 - 15 * Math.cos((p * Math.PI) / 2);
        angle = 270 - p * 90;
      } else {
        x = 215;
        y = 230 + (d - 200);
        angle = 180;
        if (d > 240) turnSignal = 'none';
      }
    } else if (maneuver === 'right') {
      destination = 'North';
      maneuverLabel = 'Right Turn ↱ (E → N)';
      turnSignal = 'right';
      if (d <= 170) {
        x = 400 - d;
        y = 215 - laneOffset;
        angle = 270;
      } else if (d <= 230) {
        const p = (d - 170) / 60;
        x = 230 - 45 * (2 * p - p * p);
        y = 215 - 45 * (p * p);
        angle = (270 + p * 90) % 360;
      } else {
        x = 185;
        y = 170 - (d - 230);
        angle = 0;
        if (d > 270) turnSignal = 'none';
      }
    } else {
      destination = 'West';
      maneuverLabel = 'Straight ← (E → W)';
      x = 400 - d;
      y = 215 - laneOffset;
      angle = 270;
      turnSignal = 'none';
    }
  }

  return {
    x: Math.max(8, Math.min(392, x)),
    y: Math.max(8, Math.min(392, y)),
    angle: Math.round((angle + 360) % 360),
    turn_signal: turnSignal,
    status: isStopped ? 'Queued' : 'Moving',
    destination,
    maneuver,
    maneuver_label: maneuverLabel,
  };
}

/**
 * Generates future path points along a vehicle's current Indian LHD trajectory
 * (inspired by lattice path visualization in rc-dukes/dash2).
 */
export function sampleFutureTrajectory(direction, maneuver, currentD, steps = 10) {
  const pts = [];
  for (let i = 0; i <= steps; i++) {
    const sampleD = Math.min(390, currentD + i * 9);
    const pt = computeIndianLhdTrajectory(direction, maneuver, sampleD, false, false);
    pts.push([(pt.x - 200) * 0.1, 0.03, (pt.y - 200) * 0.1]);
  }
  return pts;
}

// Balanced heterogeneous Indian fleet distribution guaranteeing Car, Bike, Bus, and Truck presence
const FLEET_SEQUENCE = ['car', 'bike', 'bus', 'car', 'truck', 'bike', 'auto_rickshaw'];

function pickVehicleType(idx, selectedFocusClass) {
  if (
    selectedFocusClass &&
    selectedFocusClass !== 'all' &&
    idx % 2 === 0
  ) {
    return selectedFocusClass;
  }
  return FLEET_SEQUENCE[idx % FLEET_SEQUENCE.length];
}

function pickManeuver(idx) {
  if (idx % 3 === 1) return 'left';
  if (idx % 3 === 2) return 'right';
  return 'straight';
}

/**
 * Shared heterogeneous IDM-inspired Indian LHD vehicle simulation hook.
 */
export function useIntersectionSimulation({
  telemetryVehicles = null,
  approaches = [],
  signals = [],
  simTick = 0,
  selectedVehicleId = null,
  hoveredVehicleId = null,
  activeScenario = 'normal',
  scenarioApproach = 'North',
  indianFreeLeft = true,
  selectedVehicleClass = 'all',
}) {
  const { emergencyVehicleType, emergencyActive, emergencyRoute, signalMode } = useScenarioStore();

  const simStateRef = useRef({
    vehicles: {},
    initialized: false,
    lastFocusClass: 'all',
  });

  const getSignalState = useCallback(
    (dir) => {
      const s = (signals || []).find((sig) => sig.direction?.toLowerCase() === dir.toLowerCase());
      if (s && s.state) return s.state.toUpperCase();
      return dir === 'North' || dir === 'South' ? 'GREEN' : 'RED';
    },
    [signals]
  );

  const allRedActive =
    signals.length > 0 && signals.every((s) => (s.state || '').toUpperCase() === 'RED');

  const isLiveSumoTelemetry = Array.isArray(telemetryVehicles);

  const vehicles = useMemo(() => {
    // Authoritative Live SUMO TraCI Path: preserve actual coordinates & kinematics verbatim (never fabricated)
    if (isLiveSumoTelemetry) {
      return [...telemetryVehicles]
        .map((v) => {
          const vType = normalizeVehicleType(v.vehicle_type);
          const turnSig = v.turn_signal || 'none';
          const maneuver = turnSig === 'left' || turnSig === 'right' ? turnSig : 'straight';
          const maneuverLabel =
            turnSig === 'left'
              ? 'Left Turn'
              : turnSig === 'right'
              ? 'Right Turn'
              : v.edge_id?.includes('_out')
              ? 'Exiting Junction'
              : v.edge_id?.startsWith(':')
              ? 'Crossing Junction'
              : 'Straight Approach';

          return {
            ...v,
            vehicle_type: vType,
            maneuver,
            maneuver_label: v.maneuver_label || maneuverLabel,
            is_emergency: Boolean(v.is_emergency) || ['ambulance', 'fire_engine', 'police'].includes(vType),
            is_braking: Boolean(v.is_braking) || Number(v.speed_kmh || 0) < 2.0,
          };
        })
        .sort((a, b) => {
          if (a.id === selectedVehicleId || a.id === hoveredVehicleId) return 1;
          if (b.id === selectedVehicleId || b.id === hoveredVehicleId) return -1;
          if (a.is_emergency && !b.is_emergency) return 1;
          if (!a.is_emergency && b.is_emergency) return -1;
          return 0;
        });
    }

    const state = simStateRef.current;
    const dirs = ['North', 'South', 'East', 'West'];

    const getTargetCount = (dir) => {
      const appData = (approaches || []).find((a) =>
        a.approach?.toLowerCase().includes(dir.toLowerCase())
      );
      if (appData && typeof appData.vehicle_count === 'number' && appData.vehicle_count > 0) {
        return Math.min(appData.vehicle_count, 6);
      }
      const isTarget = scenarioApproach?.toLowerCase().includes(dir.toLowerCase());
      if (activeScenario === 'rush_hour' && isTarget) return 6;
      if (activeScenario === 'accident_blockage' && isTarget) return 5;
      return 4;
    };

    if (!state.initialized) {
      state.vehicles = {};
      dirs.forEach((dir, dirIdx) => {
        const cnt = getTargetCount(dir);
        state.vehicles[dir] = [];
        for (let i = 0; i < cnt; i++) {
          const vType = pickVehicleType(i + dirIdx, selectedVehicleClass);
          const spec = VEHICLE_CLASS_SPECS[vType] || VEHICLE_CLASS_SPECS.car;
          state.vehicles[dir].push({
            id: `veh_${dir.toLowerCase()}_${i + 1}`,
            dir,
            d: 18 + i * 44,
            maneuver: pickManeuver(i + dirIdx),
            vehicleType: vType,
            currentSpeed: spec.maxSpeedKmh * 0.75,
            isBraking: false,
            prevAngle: null,
          });
        }
      });
      state.initialized = true;
      state.lastFocusClass = selectedVehicleClass;
    }

    // If user explicitly switched vehicle focus class, immediately ensure lead vehicles include that class
    if (state.lastFocusClass !== selectedVehicleClass) {
      state.lastFocusClass = selectedVehicleClass;
      dirs.forEach((dir, dirIdx) => {
        (state.vehicles[dir] || []).forEach((v, idx) => {
          v.vehicleType = pickVehicleType(idx + dirIdx, selectedVehicleClass);
        });
      });
    }

    const renderedVehicles = [];

    dirs.forEach((dir, dirIdx) => {
      const sigState = getSignalState(dir);
      const isRed = sigState === 'RED';
      const isYellow = sigState === 'YELLOW';

      const isEmergencyCorridorDir =
        (emergencyActive || activeScenario === 'emergency_corridor') &&
        (emergencyRoute?.toLowerCase().includes(dir.toLowerCase()) ||
          scenarioApproach?.toLowerCase().includes(dir.toLowerCase()));

      let vehList = state.vehicles[dir] || [];
      const targetCnt = getTargetCount(dir);

      while (vehList.length < targetCnt) {
        const idx = vehList.length;
        const lastCarD = vehList.length > 0 ? vehList[vehList.length - 1].d : 44;
        const vType = pickVehicleType(idx + dirIdx, selectedVehicleClass);
        const spec = VEHICLE_CLASS_SPECS[vType] || VEHICLE_CLASS_SPECS.car;
        vehList.push({
          id: `veh_${dir.toLowerCase()}_${idx + 1}`,
          dir,
          d: Math.max(10, lastCarD - 44),
          maneuver: pickManeuver(idx + dirIdx),
          vehicleType: vType,
          currentSpeed: spec.maxSpeedKmh * 0.7,
          isBraking: false,
          prevAngle: null,
        });
      }
      if (vehList.length > targetCnt) {
        vehList = vehList.slice(0, targetCnt);
      }
      state.vehicles[dir] = vehList;

      const weatherFactor = activeScenario === 'weather_hazard' ? 0.65 : 1.0;
      const isAccidentApproach =
        activeScenario === 'accident_blockage' &&
        scenarioApproach?.toLowerCase().includes(dir.toLowerCase());

      let prevDistance = 999;
      let prevSpeed = 50;

      vehList.forEach((v, index) => {
        let currentD = v.d;
        let vType = v.vehicleType;
        if (isEmergencyCorridorDir && index === 0) {
          vType = emergencyVehicleType || 'ambulance';
        }

        const spec = VEHICLE_CLASS_SPECS[vType] || VEHICLE_CLASS_SPECS.car;
        const targetMaxSpeed = spec.maxSpeedKmh * weatherFactor;
        const stopLine = 164;
        const minGap = spec.minGapPx;

        const allowFreeLeft =
          indianFreeLeft &&
          signalMode !== 'one_by_one' &&
          !allRedActive &&
          !(emergencyActive && !isEmergencyCorridorDir) &&
          v.maneuver === 'left';

        // Determine longitudinal target obstacle distance (IDM-style gap evaluation)
        let obstacleDist = prevDistance;
        let obstacleSpeed = prevSpeed;

        if (isRed && !allowFreeLeft && currentD < stopLine) {
          const stopTarget = stopLine - 4;
          if (stopTarget < obstacleDist) {
            obstacleDist = stopTarget;
            obstacleSpeed = 0;
          }
        } else if (isYellow && !allowFreeLeft && currentD < stopLine - 35) {
          const stopTarget = stopLine - 4;
          if (stopTarget < obstacleDist) {
            obstacleDist = stopTarget;
            obstacleSpeed = 0;
          }
        }

        const effectiveMaxSpeed =
          allowFreeLeft && isRed ? Math.min(targetMaxSpeed, 20) : targetMaxSpeed;

        // Compute IDM-inspired acceleration & speed update
        const netGap = Math.max(0.5, obstacleDist - currentD);
        const speedDiff = v.currentSpeed - obstacleSpeed;
        const desiredGap =
          minGap +
          Math.max(
            0,
            (v.currentSpeed * spec.desiredHeadwayS) / 2.2 +
              (v.currentSpeed * speedDiff) / (2 * Math.sqrt(spec.accelRate * spec.brakeRate) * 4)
          );

        const freeRatio = Math.pow(Math.max(0, v.currentSpeed) / Math.max(1, effectiveMaxSpeed), 4);
        const interactionRatio = Math.pow(desiredGap / netGap, 2);
        const acc = spec.accelRate * (1 - freeRatio - interactionRatio);

        let nextSpeed = Math.max(0, Math.min(effectiveMaxSpeed, v.currentSpeed + acc * 0.35));
        const isBraking = acc < -0.55 || nextSpeed < v.currentSpeed - 0.3;

        // Hard anti-collision clamp
        const maxAllowedD =
          obstacleSpeed === 0 && obstacleDist === stopLine - 4
            ? Math.min(stopLine - 4, prevDistance - minGap)
            : prevDistance - minGap;

        let nextD = currentD + nextSpeed * 0.048;
        let isStopped = false;

        if (nextD >= maxAllowedD - 0.4) {
          nextD = Math.max(10, maxAllowedD);
          if (obstacleSpeed === 0 || prevDistance - nextD <= minGap + 1) {
            nextSpeed = 0;
            isStopped = true;
          }
        }

        const isMerging = isAccidentApproach && nextD >= 65 && nextD <= 150;

        if (nextD > 390) {
          nextD = 10;
          v.maneuver = pickManeuver(index + dirIdx + Math.floor(simTick / 50));
          v.vehicleType = pickVehicleType(index + dirIdx, selectedVehicleClass);
          nextSpeed = (VEHICLE_CLASS_SPECS[v.vehicleType] || spec).maxSpeedKmh * 0.6;
        }

        v.d = nextD;
        v.currentSpeed = nextSpeed;
        v.isBraking = isBraking;
        prevDistance = nextD;
        prevSpeed = nextSpeed;

        const traj = computeIndianLhdTrajectory(dir, v.maneuver, nextD, isStopped, isMerging);

        // Compute angular turn rate for realistic 2-wheeler lean (bike) & body roll
        let turnDelta = 0;
        if (v.prevAngle !== null) {
          turnDelta = traj.angle - v.prevAngle;
          if (turnDelta > 180) turnDelta -= 360;
          if (turnDelta < -180) turnDelta += 360;
        }
        v.prevAngle = traj.angle;

        renderedVehicles.push({
          id: v.id,
          d: nextD,
          x: traj.x,
          y: traj.y,
          angle: traj.angle,
          turn_rate: turnDelta,
          turn_signal: traj.turn_signal,
          speed_kmh: isStopped ? 0 : Math.round(nextSpeed),
          is_braking: isBraking || isStopped,
          vehicle_type: vType,
          direction: dir,
          destination: traj.destination,
          maneuver: traj.maneuver,
          maneuver_label: traj.maneuver_label,
          status: traj.status,
          is_emergency: isEmergencyCorridorDir && index === 0,
          lane_id: `${dir.toLowerCase()}_lhd_${traj.maneuver}`,
          future_path: sampleFutureTrajectory(dir, v.maneuver, nextD, 9),
        });
      });
    });

    return [...renderedVehicles].sort((a, b) => {
      if (a.id === selectedVehicleId || a.id === hoveredVehicleId) return 1;
      if (b.id === selectedVehicleId || b.id === hoveredVehicleId) return -1;
      if (a.is_emergency && !b.is_emergency) return 1;
      if (!a.is_emergency && b.is_emergency) return -1;
      return 0;
    });
  }, [
    isLiveSumoTelemetry,
    telemetryVehicles,
    simTick,
    getSignalState,
    activeScenario,
    scenarioApproach,
    emergencyActive,
    emergencyRoute,
    emergencyVehicleType,
    signalMode,
    indianFreeLeft,
    allRedActive,
    approaches,
    selectedVehicleId,
    hoveredVehicleId,
    selectedVehicleClass,
  ]);

  const fleetCounts = useMemo(() => {
    const counts = {
      two_wheeler: 0,
      auto: 0,
      four_wheeler: 0,
      heavy: 0,
      emergency: 0,
      // Legacy aliases preserved for backward compatibility
      car: 0,
      bike: 0,
      bus: 0,
      truck: 0,
      auto_rickshaw: 0,
      other: 0,
    };
    vehicles.forEach((v) => {
      const t = normalizeVehicleType(v.vehicle_type);
      const spec = COORD_VEHICLE_SPECS[t];
      if (spec?.group === 'two_wheeler') {
        counts.two_wheeler += 1;
        counts.bike += 1;
      } else if (spec?.group === 'three_wheeler') {
        counts.auto += 1;
        counts.auto_rickshaw += 1;
      } else if (spec?.group === 'four_wheeler') {
        counts.four_wheeler += 1;
        counts.car += 1;
      } else if (spec?.group === 'heavy') {
        counts.heavy += 1;
        if (t === 'bus') counts.bus += 1;
        else counts.truck += 1;
      } else if (spec?.group === 'emergency') {
        counts.emergency += 1;
        counts.other += 1;
      } else {
        counts.other += 1;
      }
    });
    return counts;
  }, [vehicles]);

  return {
    vehicles,
    fleetCounts,
    isLiveSumoTelemetry,
    emergencyActive,
    emergencyRoute,
    emergencyVehicleType,
    signalMode,
  };
}
