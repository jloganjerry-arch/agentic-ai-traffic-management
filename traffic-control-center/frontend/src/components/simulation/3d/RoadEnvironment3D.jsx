import React, { useMemo, useEffect, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { computeRoadGeometry, DEFAULT_NETWORK_META } from './sumoCoordTransform';

function createAsphaltTexture(isWet = false) {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = isWet ? '#262D37' : '#3A424E';
  ctx.fillRect(0, 0, 256, 256);

  // Subtle mineral aggregate grain
  for (let i = 0; i < 3800; i++) {
    const x = Math.random() * 256;
    const y = Math.random() * 256;
    const shade = isWet
      ? Math.floor(32 + Math.random() * 24)
      : Math.floor(48 + Math.random() * 34);
    ctx.fillStyle = `rgb(${shade}, ${shade + 4}, ${shade + 9})`;
    ctx.fillRect(x, y, 1.5, 1.5);
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(16, 16);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createSidewalkTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#C9C3B8';
  ctx.fillRect(0, 0, 256, 256);
  ctx.strokeStyle = '#AEA79B';
  ctx.lineWidth = 2;
  for (let i = 0; i <= 256; i += 32) {
    ctx.beginPath();
    ctx.moveTo(i, 0);
    ctx.lineTo(i, 256);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, i);
    ctx.lineTo(256, i);
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(36, 36);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createSpeedSignTexture(text = '50') {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath();
  ctx.arc(64, 64, 60, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = '#DC2626';
  ctx.lineWidth = 14;
  ctx.beginPath();
  ctx.arc(64, 64, 51, 0, Math.PI * 2);
  ctx.stroke();
  ctx.fillStyle = '#0F172A';
  ctx.font = 'bold 50px Inter, Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 64, 67);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createGantrySignTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#0F5132'; // Authentic Indian NHAI / Urban highway green board
  ctx.fillRect(0, 0, 512, 128);
  ctx.strokeStyle = '#FFFFFF';
  ctx.lineWidth = 6;
  ctx.strokeRect(8, 8, 496, 112);
  ctx.fillStyle = '#FFFFFF';
  ctx.font = 'bold 28px Inter, Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('SMART CITY ITS CORRIDOR', 256, 52);
  ctx.fillStyle = '#5BAFF9';
  ctx.font = 'bold 20px monospace';
  ctx.fillText('KEEP LEFT  •  SPEED LIMIT 50 KM/H', 256, 90);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// Shared pooled geometries & materials for trees, streetlamps, and markings
const SHARED_TRUNK_GEOM = new THREE.CylinderGeometry(0.18, 0.28, 2.7, 7);
const SHARED_LEAF_MAIN_GEOM = new THREE.DodecahedronGeometry(1.65, 1);
const SHARED_LEAF_SUB_GEOM = new THREE.DodecahedronGeometry(1.08, 1);
const SHARED_TRUNK_MAT = new THREE.MeshStandardMaterial({ color: '#6D4C3D', roughness: 0.92 });
const SHARED_LEAF_MAT_A = new THREE.MeshStandardMaterial({ color: '#3B7A47', roughness: 0.85 });
const SHARED_LEAF_MAT_B = new THREE.MeshStandardMaterial({ color: '#4C8F55', roughness: 0.85 });
const SHARED_LEAF_MAT_C = new THREE.MeshStandardMaterial({ color: '#2F663A', roughness: 0.85 });

const SHARED_POLE_GEOM = new THREE.CylinderGeometry(0.07, 0.11, 5.6, 8);
const SHARED_LAMP_ARM_GEOM = new THREE.CylinderGeometry(0.045, 0.055, 1.5, 6);
const SHARED_LAMP_HEAD_GEOM = new THREE.BoxGeometry(0.55, 0.1, 0.28);
const SHARED_POLE_MAT = new THREE.MeshStandardMaterial({ color: '#64748B', metalness: 0.65, roughness: 0.35 });

const SHARED_ARROW_MAT = new THREE.MeshBasicMaterial({ color: '#F1F5F9', transparent: true, opacity: 0.88 });
const SHARED_ARROW_STEM_GEOM = new THREE.PlaneGeometry(0.24, 1.9);
const SHARED_ARROW_HEAD_GEOM = new THREE.CircleGeometry(0.45, 3);
const SHARED_ARROW_BRANCH_GEOM = new THREE.PlaneGeometry(0.2, 0.85);

function UrbanTree({ position, scale = 1, castShadow = true }) {
  return (
    <group position={position} scale={scale}>
      <mesh geometry={SHARED_TRUNK_GEOM} material={SHARED_TRUNK_MAT} position={[0, 1.35, 0]} castShadow={castShadow} />
      <mesh geometry={SHARED_LEAF_MAIN_GEOM} material={SHARED_LEAF_MAT_A} position={[0, 3.4, 0]} castShadow={castShadow} />
      <mesh geometry={SHARED_LEAF_SUB_GEOM} material={SHARED_LEAF_MAT_B} position={[0.8, 3.0, 0.45]} castShadow={castShadow} />
      <mesh geometry={SHARED_LEAF_SUB_GEOM} material={SHARED_LEAF_MAT_C} position={[-0.7, 3.1, -0.5]} castShadow={castShadow} />
    </group>
  );
}

function StreetLightPole({ position, rotY = 0, isNight = false, castShadow = false }) {
  return (
    <group position={position} rotation={[0, rotY, 0]}>
      <mesh geometry={SHARED_POLE_GEOM} material={SHARED_POLE_MAT} position={[0, 2.8, 0]} castShadow={castShadow} />
      <mesh
        geometry={SHARED_LAMP_ARM_GEOM}
        material={SHARED_POLE_MAT}
        position={[0.7, 5.55, 0]}
        rotation={[0, 0, -Math.PI / 2.2]}
      />
      <mesh geometry={SHARED_LAMP_HEAD_GEOM} position={[1.3, 5.62, 0]}>
        <meshStandardMaterial
          color="#E2E8F0"
          emissive={isNight ? '#FEF08A' : '#1E293B'}
          emissiveIntensity={isNight ? 2.4 : 0.1}
        />
      </mesh>
    </group>
  );
}

function LaneArrow({ position, rotY = 0, variant = 'straight' }) {
  return (
    <group position={position} rotation={[0, rotY, 0]}>
      <mesh geometry={SHARED_ARROW_STEM_GEOM} material={SHARED_ARROW_MAT} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.025, 0]} />
      <mesh geometry={SHARED_ARROW_HEAD_GEOM} material={SHARED_ARROW_MAT} rotation={[-Math.PI / 2, 0, Math.PI / 2]} position={[0, 0.025, -1.05]} />
      {variant === 'left' && (
        <mesh geometry={SHARED_ARROW_BRANCH_GEOM} material={SHARED_ARROW_MAT} rotation={[-Math.PI / 2, 0, Math.PI / 2]} position={[-0.45, 0.025, -0.15]} />
      )}
      {variant === 'right' && (
        <mesh geometry={SHARED_ARROW_BRANCH_GEOM} material={SHARED_ARROW_MAT} rotation={[-Math.PI / 2, 0, Math.PI / 2]} position={[0.45, 0.025, -0.15]} />
      )}
    </group>
  );
}

/**
 * RoadEnvironment3D - High-detail Indian Urban Smart City Intersection.
 * Geometrically synchronized 1:1 in metres with backend network_meta (LHD 4/6-lane or Sem 5 RHD).
 */
export function RoadEnvironment3D({
  networkMeta = DEFAULT_NETWORK_META,
  activeScenario = 'normal',
  scenarioApproach = 'North',
  emergencyActive = false,
  emergencyRoute = 'North-South',
  weather = 'clear',
  quality = 'high',
}) {
  const effectiveWeather = activeScenario === 'weather_hazard' ? 'rain' : weather;
  const isWet = effectiveWeather === 'rain';
  const isNight = effectiveWeather === 'night';
  const isEvening = effectiveWeather === 'evening';
  const showShadows = quality !== 'low';

  const geom = useMemo(() => computeRoadGeometry(networkMeta), [networkMeta]);
  const {
    lanesPerDir,
    laneWidth,
    sidewalkWidth,
    isLefthand,
    carriagewayHalf,
    roadWidth,
    totalHalfWidth,
    junctionExtent,
    stopBarOffset,
    crosswalkInnerOffset,
    crosswalkOuterOffset,
    armLength,
  } = geom;

  const asphaltTex = useMemo(() => createAsphaltTexture(isWet), [isWet]);
  const sidewalkTex = useMemo(() => createSidewalkTexture(), []);
  const speedSignTex = useMemo(() => createSpeedSignTexture('50'), []);
  const gantryTex = useMemo(() => createGantrySignTexture(), []);

  useEffect(() => {
    return () => {
      asphaltTex.dispose();
      sidewalkTex.dispose();
      speedSignTex.dispose();
      gantryTex.dispose();
    };
  }, [asphaltTex, sidewalkTex, speedSignTex, gantryTex]);

  const emergencyChevronRef = useRef();
  useFrame((state) => {
    if (emergencyChevronRef.current) {
      emergencyChevronRef.current.opacity = 0.45 + Math.sin(state.clock.elapsedTime * 5.0) * 0.35;
    }
  });

  const roadRoughness = isWet ? 0.16 : 0.86;
  const roadMetalness = isWet ? 0.32 : 0.04;
  const plotColor = isNight ? '#1E293B' : isEvening ? '#7E8C69' : '#8FA876';
  const blockGroundColor = isNight ? '#162033' : '#DCD7CD';

  const isEmergency = emergencyActive || activeScenario === 'emergency_corridor';
  const emergencyEW =
    isEmergency &&
    (emergencyRoute?.includes('East') ||
      emergencyRoute?.includes('West') ||
      scenarioApproach?.toLowerCase().includes('east') ||
      scenarioApproach?.toLowerCase().includes('west'));

  // Dashed lane divider segments along all 4 arms
  const dashOffsets = useMemo(() => {
    const arr = [];
    for (let d = junctionExtent + 5; d < armLength - 4; d += 7.5) {
      arr.push(d);
      arr.push(-d);
    }
    return arr;
  }, [junctionExtent, armLength]);

  // Lane divider lines per half carriageway (1 for 2 lanes, 2 for 3 lanes)
  const laneDividerOffsets = useMemo(() => {
    const offsets = [];
    for (let i = 1; i < lanesPerDir; i++) {
      offsets.push(i * laneWidth);
      offsets.push(-i * laneWidth);
    }
    return offsets;
  }, [lanesPerDir, laneWidth]);

  // Zebra stripes across carriageway [-carriagewayHalf + 0.8 .. carriagewayHalf - 0.8]
  const zebraCoords = useMemo(() => {
    const list = [];
    for (let p = -carriagewayHalf + 0.85; p <= carriagewayHalf - 0.85; p += 1.45) {
      list.push(p);
    }
    return list;
  }, [carriagewayHalf]);

  // Accident / roadworks placement on incoming left lane
  const accidentCoords = useMemo(() => {
    const clean = (scenarioApproach || 'North').toLowerCase();
    const laneOffset = (isLefthand ? 1 : -1) * (carriagewayHalf - laneWidth * 0.5);
    const armDist = junctionExtent + 15;
    if (clean.includes('south')) return [-laneOffset, armDist];
    if (clean.includes('east')) return [armDist, laneOffset];
    if (clean.includes('west')) return [-armDist, -laneOffset];
    return [laneOffset, -armDist];
  }, [scenarioApproach, isLefthand, carriagewayHalf, laneWidth, junctionExtent]);

  // Quadrant Urban Blocks positioned neatly outside totalHalfWidth + margin
  const blockOffset = totalHalfWidth + 14;
  const urbanBlocks = useMemo(
    () => [
      // NW Quadrant (IT Plaza + Cafe/Shopfront + Annex)
      { id: 'nw-1', x: -(totalHalfWidth + 12.5), z: -(totalHalfWidth + 12.5), w: 15, d: 14, h: 17, color: '#E2E8F0', accent: '#1579E6', type: 'glass_tower' },
      { id: 'nw-2', x: -(totalHalfWidth + 32), z: -(totalHalfWidth + 13), w: 14, d: 14, h: 10.5, color: '#EDE4D3', accent: '#C2410C', type: 'plaster' },
      // NE Quadrant (Commercial Complex + Bus Bay Shopfront)
      { id: 'ne-1', x: totalHalfWidth + 13, z: -(totalHalfWidth + 13), w: 16, d: 15, h: 13.5, color: '#E7DDD0', accent: '#00B3A6', type: 'plaster' },
      { id: 'ne-2', x: totalHalfWidth + 34, z: -(totalHalfWidth + 12), w: 14, d: 13, h: 9, color: '#D6C7B2', accent: '#0F766E', type: 'shop' },
      // SW Quadrant (Residential Apartments + Showroom)
      { id: 'sw-1', x: -(totalHalfWidth + 13), z: totalHalfWidth + 13, w: 15, d: 15, h: 15, color: '#E6D4C3', accent: '#D97706', type: 'plaster' },
      { id: 'sw-2', x: -(totalHalfWidth + 33), z: totalHalfWidth + 14, w: 15, d: 13, h: 11, color: '#CBD5E1', accent: '#1D4ED8', type: 'glass_tower' },
      // SE Quadrant (Smart City Command Center + Corner Mart)
      { id: 'se-1', x: totalHalfWidth + 12.5, z: totalHalfWidth + 13, w: 15, d: 15, h: 19, color: '#DCE7F3', accent: '#00B3A6', type: 'glass_tower' },
      { id: 'se-2', x: totalHalfWidth + 32, z: totalHalfWidth + 12.5, w: 13, d: 13, h: 8.5, color: '#F0E4D7', accent: '#B45309', type: 'shop' },
    ],
    [totalHalfWidth]
  );

  // Roadside trees & streetlamps
  const swEdge = totalHalfWidth - 0.85;
  const trees = useMemo(() => {
    const tPos = [junctionExtent + 7, junctionExtent + 19, junctionExtent + 32, junctionExtent + 46];
    const items = [];
    tPos.forEach((d, idx) => {
      items.push({ k: `tnw-${idx}`, p: [-(totalHalfWidth + 2.1), 0, -d], s: 0.95 + (idx % 2) * 0.18 });
      items.push({ k: `tne-${idx}`, p: [totalHalfWidth + 2.1, 0, -d], s: 1.0 + ((idx + 1) % 2) * 0.15 });
      items.push({ k: `tsw-${idx}`, p: [-(totalHalfWidth + 2.1), 0, d], s: 0.92 + (idx % 2) * 0.2 });
      items.push({ k: `tse-${idx}`, p: [totalHalfWidth + 2.1, 0, d], s: 1.05 + (idx % 2) * 0.14 });
      items.push({ k: `twn-${idx}`, p: [-d, 0, -(totalHalfWidth + 2.1)], s: 0.98 });
      items.push({ k: `tws-${idx}`, p: [-d, 0, totalHalfWidth + 2.1], s: 1.08 });
      items.push({ k: `ten-${idx}`, p: [d, 0, -(totalHalfWidth + 2.1)], s: 1.02 });
      items.push({ k: `tes-${idx}`, p: [d, 0, totalHalfWidth + 2.1], s: 0.95 });
    });
    return items;
  }, [totalHalfWidth, junctionExtent]);

  const streetLamps = useMemo(() => {
    const lPos = [junctionExtent + 11, junctionExtent + 28, junctionExtent + 48];
    const list = [];
    lPos.forEach((d, i) => {
      list.push({ k: `ln1-${i}`, p: [-swEdge, 0, -d], r: 0 });
      list.push({ k: `ln2-${i}`, p: [swEdge, 0, -d], r: Math.PI });
      list.push({ k: `ls1-${i}`, p: [-swEdge, 0, d], r: 0 });
      list.push({ k: `ls2-${i}`, p: [swEdge, 0, d], r: Math.PI });
      list.push({ k: `lw1-${i}`, p: [-d, 0, -swEdge], r: -Math.PI / 2 });
      list.push({ k: `le1-${i}`, p: [d, 0, swEdge], r: Math.PI / 2 });
    });
    return list;
  }, [swEdge, junctionExtent]);

  const windowGlow = isNight || isEvening;

  return (
    <group>
      {/* Surrounding Urban Terrain Base */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.08, 0]} receiveShadow={showShadows}>
        <planeGeometry args={[360, 360]} />
        <meshStandardMaterial color={plotColor} roughness={0.96} />
      </mesh>

      {/* Four Raised Urban Concrete Quadrant Plazas around the Intersection */}
      {[
        [-1, -1],
        [1, -1],
        [-1, 1],
        [1, 1],
      ].map(([sx, sz]) => (
        <mesh
          key={`quad-${sx}-${sz}`}
          position={[sx * (totalHalfWidth + 55), 0.02, sz * (totalHalfWidth + 55)]}
          receiveShadow={showShadows}
        >
          <boxGeometry args={[110, 0.14, 110]} />
          <meshStandardMaterial color={blockGroundColor} roughness={0.9} />
        </mesh>
      ))}

      {/* Sidewalk Strips along N-S and E-W Carriageways */}
      {[
        // Left & Right sidewalks for N and S arms
        { p: [-(carriagewayHalf + sidewalkWidth * 0.5), 0.05, -(junctionExtent + (armLength - junctionExtent) * 0.5)], s: [sidewalkWidth, 0.14, armLength - junctionExtent] },
        { p: [carriagewayHalf + sidewalkWidth * 0.5, 0.05, -(junctionExtent + (armLength - junctionExtent) * 0.5)], s: [sidewalkWidth, 0.14, armLength - junctionExtent] },
        { p: [-(carriagewayHalf + sidewalkWidth * 0.5), 0.05, junctionExtent + (armLength - junctionExtent) * 0.5], s: [sidewalkWidth, 0.14, armLength - junctionExtent] },
        { p: [carriagewayHalf + sidewalkWidth * 0.5, 0.05, junctionExtent + (armLength - junctionExtent) * 0.5], s: [sidewalkWidth, 0.14, armLength - junctionExtent] },
        // Top & Bottom sidewalks for W and E arms
        { p: [-(junctionExtent + (armLength - junctionExtent) * 0.5), 0.05, -(carriagewayHalf + sidewalkWidth * 0.5)], s: [armLength - junctionExtent, 0.14, sidewalkWidth] },
        { p: [-(junctionExtent + (armLength - junctionExtent) * 0.5), 0.05, carriagewayHalf + sidewalkWidth * 0.5], s: [armLength - junctionExtent, 0.14, sidewalkWidth] },
        { p: [junctionExtent + (armLength - junctionExtent) * 0.5, 0.05, -(carriagewayHalf + sidewalkWidth * 0.5)], s: [armLength - junctionExtent, 0.14, sidewalkWidth] },
        { p: [junctionExtent + (armLength - junctionExtent) * 0.5, 0.05, carriagewayHalf + sidewalkWidth * 0.5], s: [armLength - junctionExtent, 0.14, sidewalkWidth] },
      ].map((sw, idx) => (
        <mesh key={`sw-${idx}`} position={sw.p} receiveShadow={showShadows}>
          <boxGeometry args={sw.s} />
          <meshStandardMaterial map={sidewalkTex} color={isNight ? '#475569' : '#D5D0C7'} roughness={0.85} />
        </mesh>
      ))}

      {/* Painted Indian Yellow-Black Roadside Kerbs */}
      {[
        { p: [-carriagewayHalf - 0.12, 0.09, -(junctionExtent + 75)], s: [0.24, 0.18, 150] },
        { p: [carriagewayHalf + 0.12, 0.09, -(junctionExtent + 75)], s: [0.24, 0.18, 150] },
        { p: [-carriagewayHalf - 0.12, 0.09, junctionExtent + 75], s: [0.24, 0.18, 150] },
        { p: [carriagewayHalf + 0.12, 0.09, junctionExtent + 75], s: [0.24, 0.18, 150] },
        { p: [-(junctionExtent + 75), 0.09, -carriagewayHalf - 0.12], s: [150, 0.18, 0.24] },
        { p: [-(junctionExtent + 75), 0.09, carriagewayHalf + 0.12], s: [150, 0.18, 0.24] },
        { p: [junctionExtent + 75, 0.09, -carriagewayHalf - 0.12], s: [150, 0.18, 0.24] },
        { p: [junctionExtent + 75, 0.09, carriagewayHalf + 0.12], s: [150, 0.18, 0.24] },
      ].map((kb, idx) => (
        <mesh key={`kerb-${idx}`} position={kb.p}>
          <boxGeometry args={kb.s} />
          <meshStandardMaterial color={idx % 2 === 0 ? '#EAB308' : '#334155'} roughness={0.75} />
        </mesh>
      ))}

      {/* North-South & East-West Asphalt Carriageways + Intersection Box */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow={showShadows}>
        <planeGeometry args={[roadWidth, armLength * 2]} />
        <meshStandardMaterial map={asphaltTex} roughness={roadRoughness} metalness={roadMetalness} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 0]} receiveShadow={showShadows}>
        <planeGeometry args={[armLength * 2, roadWidth]} />
        <meshStandardMaterial map={asphaltTex} roughness={roadRoughness} metalness={roadMetalness} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.008, 0]} receiveShadow={showShadows}>
        <planeGeometry args={[roadWidth + 1.5, roadWidth + 1.5]} />
        <meshStandardMaterial map={asphaltTex} color={isWet ? '#2D3642' : '#404854'} roughness={roadRoughness} metalness={roadMetalness} />
      </mesh>

      {/* Center Yellow Double Median Divider + Raised Road Stud Curb outside junction */}
      {[
        { p: [0, 0.05, -(junctionExtent + 4.5 + 65)], s: [0.36, 0.12, 130] },
        { p: [0, 0.05, junctionExtent + 4.5 + 65], s: [0.36, 0.12, 130] },
        { p: [-(junctionExtent + 4.5 + 65), 0.05, 0], s: [130, 0.12, 0.36] },
        { p: [junctionExtent + 4.5 + 65, 0.05, 0], s: [130, 0.12, 0.36] },
      ].map((med, i) => (
        <mesh key={`rmed-${i}`} position={med.p} receiveShadow={showShadows}>
          <boxGeometry args={med.s} />
          <meshStandardMaterial color="#EAB308" roughness={0.6} />
        </mesh>
      ))}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-0.22, 0.015, -(junctionExtent + 65)]}>
        <planeGeometry args={[0.12, 130]} />
        <meshBasicMaterial color="#FACC15" />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.22, 0.015, -(junctionExtent + 65)]}>
        <planeGeometry args={[0.12, 130]} />
        <meshBasicMaterial color="#FACC15" />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-0.22, 0.015, junctionExtent + 65]}>
        <planeGeometry args={[0.12, 130]} />
        <meshBasicMaterial color="#FACC15" />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.22, 0.015, junctionExtent + 65]}>
        <planeGeometry args={[0.12, 130]} />
        <meshBasicMaterial color="#FACC15" />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-(junctionExtent + 65), 0.015, -0.22]}>
        <planeGeometry args={[130, 0.12]} />
        <meshBasicMaterial color="#FACC15" />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-(junctionExtent + 65), 0.015, 0.22]}>
        <planeGeometry args={[130, 0.12]} />
        <meshBasicMaterial color="#FACC15" />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[junctionExtent + 65, 0.015, -0.22]}>
        <planeGeometry args={[130, 0.12]} />
        <meshBasicMaterial color="#FACC15" />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[junctionExtent + 65, 0.015, 0.22]}>
        <planeGeometry args={[130, 0.12]} />
        <meshBasicMaterial color="#FACC15" />
      </mesh>

      {/* Crisp White Dashed Lane Dividers matching 4-Lane or 6-Lane Topology */}
      {laneDividerOffsets.map((lat) =>
        dashOffsets.map((d) => (
          <React.Fragment key={`ld-${lat}-${d}`}>
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[lat, 0.016, d]}>
              <planeGeometry args={[0.14, 3.0]} />
              <meshBasicMaterial color="#F8FAFC" transparent opacity={0.88} />
            </mesh>
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[d, 0.016, lat]}>
              <planeGeometry args={[3.0, 0.14]} />
              <meshBasicMaterial color="#F8FAFC" transparent opacity={0.88} />
            </mesh>
          </React.Fragment>
        ))
      )}

      {/* White Stop Bars strictly aligned to incoming carriageway (LHD vs RHD adaptive) */}
      {(() => {
        const lhdSign = isLefthand ? 1 : -1;
        const halfCenter = carriagewayHalf * 0.5;
        return (
          <>
            {/* North Incoming Stop Bar */}
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[lhdSign * halfCenter, 0.02, -stopBarOffset]}>
              <planeGeometry args={[carriagewayHalf - 0.3, 0.55]} />
              <meshBasicMaterial color="#FFFFFF" />
            </mesh>
            {/* South Incoming Stop Bar */}
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-lhdSign * halfCenter, 0.02, stopBarOffset]}>
              <planeGeometry args={[carriagewayHalf - 0.3, 0.55]} />
              <meshBasicMaterial color="#FFFFFF" />
            </mesh>
            {/* West Incoming Stop Bar */}
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-stopBarOffset, 0.02, -lhdSign * halfCenter]}>
              <planeGeometry args={[0.55, carriagewayHalf - 0.3]} />
              <meshBasicMaterial color="#FFFFFF" />
            </mesh>
            {/* East Incoming Stop Bar */}
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[stopBarOffset, 0.02, lhdSign * halfCenter]}>
              <planeGeometry args={[0.55, carriagewayHalf - 0.3]} />
              <meshBasicMaterial color="#FFFFFF" />
            </mesh>
          </>
        );
      })()}

      {/* Zebra Crosswalk Stripes across all 4 pedestrian crossings */}
      {zebraCoords.map((p, idx) => {
        const zCenter = (crosswalkInnerOffset + crosswalkOuterOffset) * 0.5;
        return (
          <React.Fragment key={`zeb-${idx}`}>
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[p, 0.018, -zCenter]}>
              <planeGeometry args={[0.65, 2.7]} />
              <meshBasicMaterial color="#F8FAFC" transparent opacity={0.9} />
            </mesh>
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[p, 0.018, zCenter]}>
              <planeGeometry args={[0.65, 2.7]} />
              <meshBasicMaterial color="#F8FAFC" transparent opacity={0.9} />
            </mesh>
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-zCenter, 0.018, p]}>
              <planeGeometry args={[2.7, 0.65]} />
              <meshBasicMaterial color="#F8FAFC" transparent opacity={0.9} />
            </mesh>
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[zCenter, 0.018, p]}>
              <planeGeometry args={[2.7, 0.65]} />
              <meshBasicMaterial color="#F8FAFC" transparent opacity={0.9} />
            </mesh>
          </React.Fragment>
        );
      })}

      {/* LHD/RHD Directional Lane Arrows near stop bars */}
      {(() => {
        const s = isLefthand ? 1 : -1;
        const innerX = laneWidth * 0.5;
        const outerX = carriagewayHalf - laneWidth * 0.5;
        const arrDist = junctionExtent + 5.5;
        return (
          <>
            {/* North Incoming (heading +Z South, so rotY = Math.PI) */}
            <LaneArrow position={[s * innerX, 0, -arrDist]} rotY={Math.PI} variant={isLefthand ? 'right' : 'left'} />
            <LaneArrow position={[s * outerX, 0, -arrDist]} rotY={Math.PI} variant={isLefthand ? 'left' : 'right'} />
            {/* South Incoming (heading -Z North, so rotY = 0) */}
            <LaneArrow position={[-s * innerX, 0, arrDist]} rotY={0} variant={isLefthand ? 'right' : 'left'} />
            <LaneArrow position={[-s * outerX, 0, arrDist]} rotY={0} variant={isLefthand ? 'left' : 'right'} />
            {/* West Incoming (heading +X East, so rotY = -Math.PI/2) */}
            <LaneArrow position={[-arrDist, 0, -s * innerX]} rotY={-Math.PI / 2} variant={isLefthand ? 'right' : 'left'} />
            <LaneArrow position={[-arrDist, 0, -s * outerX]} rotY={-Math.PI / 2} variant={isLefthand ? 'left' : 'right'} />
            {/* East Incoming (heading -X West, so rotY = Math.PI/2) */}
            <LaneArrow position={[arrDist, 0, s * innerX]} rotY={Math.PI / 2} variant={isLefthand ? 'right' : 'left'} />
            <LaneArrow position={[arrDist, 0, s * outerX]} rotY={Math.PI / 2} variant={isLefthand ? 'left' : 'right'} />
          </>
        );
      })()}

      {/* Indian Roadside Highway Overhead Sign & Speed Limit Signs */}
      <group position={[carriagewayHalf + 0.9, 0, -(junctionExtent + 24)]}>
        <mesh position={[0, 2.4, 0]}>
          <cylinderGeometry args={[0.09, 0.11, 4.8, 8]} />
          <meshStandardMaterial color="#475569" metalness={0.6} roughness={0.4} />
        </mesh>
        <mesh position={[-carriagewayHalf * 0.45, 4.65, 0]}>
          <boxGeometry args={[carriagewayHalf * 0.95, 0.16, 0.16]} />
          <meshStandardMaterial color="#475569" metalness={0.6} roughness={0.4} />
        </mesh>
        <mesh position={[-carriagewayHalf * 0.45, 4.65, -0.14]} rotation={[0, Math.PI, 0]}>
          <planeGeometry args={[4.4, 1.1]} />
          <meshBasicMaterial map={gantryTex} side={THREE.DoubleSide} />
        </mesh>
      </group>

      {/* Speed Limit 50 Round Signboards on Incoming Left Curbs */}
      {[
        { p: [carriagewayHalf + 0.7, 0, -(junctionExtent + 14)], r: Math.PI },
        { p: [-(carriagewayHalf + 0.7), 0, junctionExtent + 14], r: 0 },
      ].map((sg, i) => (
        <group key={`sign-${i}`} position={sg.p} rotation={[0, sg.r, 0]}>
          <mesh position={[0, 1.35, 0]}>
            <cylinderGeometry args={[0.04, 0.05, 2.7, 6]} />
            <meshStandardMaterial color="#94A3B8" metalness={0.5} />
          </mesh>
          <mesh position={[0, 2.55, -0.05]} rotation={[0, Math.PI, 0]}>
            <circleGeometry args={[0.42, 20]} />
            <meshBasicMaterial map={speedSignTex} side={THREE.DoubleSide} />
          </mesh>
        </group>
      ))}

      {/* Indian Smart Bus Shelter on NE Incoming Sidewalk */}
      <group position={[carriagewayHalf + 1.5, 0.12, -(junctionExtent + 30)]}>
        <mesh position={[0, 1.4, 0]} castShadow={showShadows}>
          <boxGeometry args={[1.6, 2.7, 6.2]} />
          <meshStandardMaterial color="#1E293B" transparent opacity={0.18} />
        </mesh>
        <mesh position={[0, 2.75, 0]} castShadow={showShadows}>
          <boxGeometry args={[2.1, 0.14, 6.6]} />
          <meshStandardMaterial color="#00B3A6" roughness={0.4} metalness={0.3} />
        </mesh>
        <mesh position={[0.7, 1.35, 0]}>
          <boxGeometry args={[0.12, 2.6, 6.0]} />
          <meshStandardMaterial color="#334155" />
        </mesh>
        <mesh position={[0.25, 0.55, 0]}>
          <boxGeometry args={[0.55, 0.14, 4.8]} />
          <meshStandardMaterial color="#1579E6" />
        </mesh>
      </group>

      {/* Emergency Green Corridor Highlight Chevrons */}
      {isEmergency && (
        <group>
          <mesh
            rotation={[-Math.PI / 2, 0, emergencyEW ? Math.PI / 2 : 0]}
            position={[0, 0.032, 0]}
          >
            <planeGeometry args={[carriagewayHalf * 1.4, 110]} />
            <meshBasicMaterial
              ref={emergencyChevronRef}
              color="#00E5B8"
              transparent
              opacity={0.42}
            />
          </mesh>
        </group>
      )}

      {/* Rush Hour Demand Glow */}
      {activeScenario === 'rush_hour' && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.015, 0]}>
          <ringGeometry args={[junctionExtent + 2, junctionExtent + 4.5, 32]} />
          <meshBasicMaterial color="#F59E0B" transparent opacity={0.3} />
        </mesh>
      )}

      {/* Accident / Lane Blockage Cones + Barricade */}
      {activeScenario === 'accident_blockage' && (
        <group position={[accidentCoords[0], 0.05, accidentCoords[1]]}>
          {[-1.4, 0, 1.4].map((offset, idx) => (
            <group key={`cone-${idx}`} position={[offset, 0, idx * 0.9]}>
              <mesh position={[0, 0.04, 0]}>
                <boxGeometry args={[0.5, 0.08, 0.5]} />
                <meshStandardMaterial color="#0F172A" />
              </mesh>
              <mesh position={[0, 0.42, 0]} castShadow={showShadows}>
                <coneGeometry args={[0.22, 0.78, 10]} />
                <meshStandardMaterial color="#EA580C" emissive="#EA580C" emissiveIntensity={0.35} />
              </mesh>
            </group>
          ))}
          <mesh position={[0, 0.6, -1.6]} castShadow={showShadows}>
            <boxGeometry args={[2.8, 0.38, 0.18]} />
            <meshStandardMaterial color="#EF4444" />
          </mesh>
          <pointLight position={[0, 1.2, 0]} color="#F97316" intensity={1.8} distance={10} />
        </group>
      )}

      {/* Surrounding Indian Urban Buildings with Lit/Shaded Facades & Rooftop Tanks */}
      {urbanBlocks.map((b) => (
        <group key={b.id} position={[b.x, 0, b.z]}>
          {/* Main Building Mass */}
          <mesh position={[0, b.h * 0.5, 0]} castShadow={showShadows} receiveShadow={showShadows}>
            <boxGeometry args={[b.w, b.h, b.d]} />
            <meshStandardMaterial
              color={isNight ? '#334155' : b.color}
              roughness={b.type === 'glass_tower' ? 0.25 : 0.78}
              metalness={b.type === 'glass_tower' ? 0.45 : 0.05}
            />
          </mesh>

          {/* Ground-Floor Indian Commercial Awning & Fascia Band */}
          <mesh position={[0, 3.2, 0]}>
            <boxGeometry args={[b.w + 0.5, 0.45, b.d + 0.5]} />
            <meshStandardMaterial color={b.accent} roughness={0.45} />
          </mesh>

          {/* Horizontal Floor Window Bands */}
          {quality !== 'low' &&
            Array.from({ length: Math.max(1, Math.floor((b.h - 4) / 3.2)) }).map((_, fIdx) => (
              <mesh key={`win-${fIdx}`} position={[0, 5.2 + fIdx * 3.2, 0]}>
                <boxGeometry args={[b.w + 0.12, 1.35, b.d + 0.12]} />
                <meshStandardMaterial
                  color={windowGlow ? '#FDE047' : b.type === 'glass_tower' ? '#1E3A5F' : '#334155'}
                  emissive={windowGlow ? '#F59E0B' : '#000000'}
                  emissiveIntensity={windowGlow ? 0.65 : 0}
                  roughness={0.22}
                  metalness={0.4}
                />
              </mesh>
            ))}

          {/* Rooftop Parapet Rim & Authentic Indian Sintex Water Tank */}
          <mesh position={[0, b.h + 0.28, 0]}>
            <boxGeometry args={[b.w + 0.2, 0.55, b.d + 0.2]} />
            <meshStandardMaterial color="#94A3B8" roughness={0.85} />
          </mesh>
          <mesh position={[b.w * 0.22, b.h + 1.15, -b.d * 0.2]}>
            <cylinderGeometry args={[0.8, 0.8, 1.35, 10]} />
            <meshStandardMaterial color="#0F172A" roughness={0.7} />
          </mesh>
        </group>
      ))}

      {/* Roadside Deciduous Trees (hidden count reduced on Low quality) */}
      {(quality === 'low' ? trees.slice(0, 12) : trees).map((t) => (
        <UrbanTree key={t.k} position={t.p} scale={t.s} castShadow={showShadows} />
      ))}

      {/* Urban LED Streetlight Poles */}
      {(quality === 'low' ? streetLamps.slice(0, 8) : streetLamps).map((l) => (
        <StreetLightPole key={l.k} position={l.p} rotY={l.r} isNight={isNight} castShadow={false} />
      ))}
    </group>
  );
}
