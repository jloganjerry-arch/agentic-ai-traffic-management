/**
 * sumoCoordTransform.js
 * Shared coordinate mapping & network geometry constants (1 Three.js unit = 1 metre).
 * Synchronizes SUMO TraCI front-bumper coordinates accurately with Three.js (+X=East, -Z=North).
 */

export const DEFAULT_NETWORK_META = {
  config_id: 'four_lane_normal_urban',
  layout: 'four_lane',
  scenario_profile: 'normal_urban',
  label: 'Indian 4-Lane Urban (LHD) • Normal',
  center_x: 250.0,
  center_y: 250.0,
  is_lefthand: true,
  lanes_per_direction: 2,
  lane_width_m: 3.5,
  sidewalk_width_m: 2.2,
  road_half_width_m: 9.2,
  junction_half_extent_m: 11.0,
  sim_speed: 1.0,
  is_paused: false,
};

export const VEHICLE_CLASS_SPECS = {
  motorcycle: { label: 'Motorcycle', length: 2.0, width: 0.75, height: 1.15, group: 'two_wheeler' },
  scooter: { label: 'Scooter', length: 1.85, width: 0.7, height: 1.1, group: 'two_wheeler' },
  auto_rickshaw: { label: 'Auto-Rickshaw', length: 2.65, width: 1.35, height: 1.75, group: 'three_wheeler' },
  hatchback: { label: 'Hatchback', length: 3.95, width: 1.72, height: 1.52, group: 'four_wheeler' },
  sedan: { label: 'Sedan', length: 4.5, width: 1.78, height: 1.48, group: 'four_wheeler' },
  suv: { label: 'SUV / MUV', length: 4.75, width: 1.88, height: 1.78, group: 'four_wheeler' },
  bus: { label: 'City Bus', length: 10.8, width: 2.5, height: 3.15, group: 'heavy' },
  truck: { label: 'Truck', length: 7.8, width: 2.45, height: 3.2, group: 'heavy' },
  ambulance: { label: 'Ambulance', length: 5.6, width: 2.0, height: 2.45, group: 'emergency' },
  fire_engine: { label: 'Fire Engine', length: 8.4, width: 2.48, height: 3.3, group: 'emergency' },
  police: { label: 'Police', length: 4.55, width: 1.8, height: 1.55, group: 'emergency' },
};

export function normalizeVehicleType(rawType) {
  const vt = String(rawType || '').trim().toLowerCase();
  if (VEHICLE_CLASS_SPECS[vt]) return vt;
  if (vt.includes('motorcycle') || vt.includes('bike') || vt.includes('2w')) return 'motorcycle';
  if (vt.includes('scooter') || vt.includes('moped')) return 'scooter';
  if (vt.includes('auto') || vt.includes('rickshaw') || vt.includes('taxi')) return 'auto_rickshaw';
  if (vt.includes('hatchback')) return 'hatchback';
  if (vt.includes('suv') || vt.includes('wagon')) return 'suv';
  if (vt.includes('bus')) return 'bus';
  if (vt.includes('truck') || vt.includes('lorry')) return 'truck';
  if (vt.includes('fire')) return 'fire_engine';
  if (vt.includes('ambulance') || vt.includes('emergency')) return 'ambulance';
  if (vt.includes('police')) return 'police';
  return 'sedan';
}

export function getVehicleDimensions(vtype, vehicle) {
  const norm = normalizeVehicleType(vtype);
  const spec = VEHICLE_CLASS_SPECS[norm] || VEHICLE_CLASS_SPECS.sedan;
  return {
    type: norm,
    length: Number(vehicle?.length_m) || spec.length,
    width: Number(vehicle?.width_m) || spec.width,
    height: spec.height,
    group: spec.group,
    label: spec.label,
  };
}

/**
 * Converts SUMO front-bumper (x, y, angleDeg) to Three.js center-of-vehicle (x, z, rotY).
 * Local Three.js model forward points toward -Z; SUMO angle 0° is +Y (North = -Z), 90° is +X (East).
 */
export function sumoToWorldTransform(vehicle, networkMeta = DEFAULT_NETWORK_META, offsetFrontBumper = true) {
  const cx = Number(networkMeta?.center_x ?? 250.0);
  const cy = Number(networkMeta?.center_y ?? 250.0);
  const sx = Number(vehicle?.x ?? cx);
  const sy = Number(vehicle?.y ?? cy);
  const angleDeg = Number(vehicle?.angle ?? 0);
  const yawRad = -(angleDeg * Math.PI) / 180;

  let worldX = sx - cx;
  let worldZ = -(sy - cy);

  if (offsetFrontBumper) {
    const { length } = getVehicleDimensions(vehicle?.vehicle_type || vehicle?.type, vehicle);
    // Forward unit vector in Three.js for local -Z rotated around +Y by yawRad: (-sin(yaw), -cos(yaw))
    // Shift backward by length / 2 so SUMO front-bumper coordinate touches the stop line accurately.
    const halfLen = length * 0.5;
    worldX += Math.sin(yawRad) * halfLen;
    worldZ += Math.cos(yawRad) * halfLen;
  }

  return { x: worldX, z: worldZ, rotY: yawRad };
}

/**
 * Computes exact road/intersection geometry metrics from backend network_meta.
 */
export function computeRoadGeometry(networkMeta = DEFAULT_NETWORK_META) {
  const lanesPerDir = Number(networkMeta?.lanes_per_direction ?? 2);
  const laneWidth = Number(networkMeta?.lane_width_m ?? 3.5);
  const sidewalkWidth = Number(networkMeta?.sidewalk_width_m ?? (networkMeta?.is_lefthand ? 2.2 : 0.0));
  const isLefthand = Boolean(networkMeta?.is_lefthand ?? true);
  const carriagewayHalf = lanesPerDir * laneWidth; // Width of one-way inbound or outbound asphalt half
  const visualSidewalkW = sidewalkWidth > 0 ? sidewalkWidth : 2.0; // Always draw clean paved urban pedestrian shoulder
  const totalHalfWidth = carriagewayHalf + visualSidewalkW;
  const junctionExtent = Number(networkMeta?.junction_half_extent_m ?? (lanesPerDir >= 3 ? 14.5 : 11.0));
  const armLength = 175; // Extends outward 175m from center

  return {
    lanesPerDir,
    laneWidth,
    sidewalkWidth: visualSidewalkW,
    hasDedicatedSumoSidewalk: sidewalkWidth > 0,
    isLefthand,
    carriagewayHalf,
    roadWidth: carriagewayHalf * 2,
    totalHalfWidth,
    totalWidthWithSidewalks: totalHalfWidth * 2,
    junctionExtent,
    stopBarOffset: junctionExtent + 0.35,
    crosswalkInnerOffset: junctionExtent - 3.6,
    crosswalkOuterOffset: junctionExtent - 0.6,
    armLength,
  };
}
