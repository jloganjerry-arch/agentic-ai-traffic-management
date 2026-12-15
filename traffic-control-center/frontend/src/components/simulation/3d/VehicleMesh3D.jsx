import React, { useRef, useMemo, useEffect, useLayoutEffect } from 'react';
import { useFrame } from '@react-three/fiber';
import { Line } from '@react-three/drei';
import * as THREE from 'three';
import {
  DEFAULT_NETWORK_META,
  getVehicleDimensions,
  sumoToWorldTransform,
} from './sumoCoordTransform';

/**
 * Preserved hook signature; procedural PBR assemblies eliminate external .glb 404 requests.
 */
export function useAvailableBlenderModels() {
  return {};
}

// Color palettes calibrated to urban Indian vehicle liveries
const CAR_PALETTE = [
  '#F8FAFC', // Pearl White
  '#94A3B8', // Metallic Silver
  '#1D4ED8', // Royal Blue
  '#DC2626', // Crimson
  '#0F766E', // Deep Teal
  '#475569', // Graphite Grey
  '#D97706', // Burnt Amber
  '#3B82F6', // Glacier Sky
];

const TWO_WHEELER_PALETTE = ['#EA580C', '#0F172A', '#1D4ED8', '#059669', '#B91C1C', '#0284C7'];
const TRUCK_BODY_PALETTE = ['#0D9488', '#1E40AF', '#B45309', '#3F6212', '#475569'];

function hashIdIndex(id, modulo) {
  const s = String(id || 'veh');
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return Math.abs(h) % modulo;
}

// Shared static GPU resources for zero per-vehicle allocation overhead
const SHARED_TIRE_MAT = new THREE.MeshStandardMaterial({ color: '#171717', roughness: 0.9 });
const SHARED_RIM_MAT = new THREE.MeshStandardMaterial({ color: '#CBD5E1', metalness: 0.72, roughness: 0.25 });
const SHARED_GLASS_MAT = new THREE.MeshStandardMaterial({
  color: '#0F172A',
  roughness: 0.14,
  metalness: 0.45,
});
const SHARED_CHROME_MAT = new THREE.MeshStandardMaterial({
  color: '#E2E8F0',
  metalness: 0.85,
  roughness: 0.2,
});
const SHARED_DARK_TRIM_MAT = new THREE.MeshStandardMaterial({ color: '#1E293B', roughness: 0.85 });

function SpinningWheel({ position, radius = 0.3, width = 0.2, speedRef, castShadow = true }) {
  const wheelRef = useRef();
  useFrame((_, delta) => {
    if (wheelRef.current && speedRef.current > 0.4) {
      const mps = speedRef.current / 3.6;
      wheelRef.current.rotation.x -= (delta * mps) / Math.max(0.15, radius);
    }
  });
  return (
    <group position={position}>
      <group ref={wheelRef}>
        <mesh rotation={[0, 0, Math.PI / 2]} material={SHARED_TIRE_MAT} castShadow={castShadow}>
          <cylinderGeometry args={[radius, radius, width, 14]} />
        </mesh>
        <mesh rotation={[0, 0, Math.PI / 2]} material={SHARED_RIM_MAT}>
          <cylinderGeometry args={[radius * 0.56, radius * 0.56, width + 0.02, 10]} />
        </mesh>
      </group>
    </group>
  );
}

// Stylized Indian Rider + Helmet (for motorcycles & scooters)
function TwoWheelerRider({ jacketColor = '#1E293B', helmetColor = '#F8FAFC', isScooter = false }) {
  return (
    <group position={[0, isScooter ? 0.62 : 0.68, 0.12]}>
      {/* Torso */}
      <mesh position={[0, 0.28, 0.02]} rotation={[isScooter ? 0.08 : 0.28, 0, 0]} castShadow>
        <boxGeometry args={[0.32, 0.44, 0.22]} />
        <meshStandardMaterial color={jacketColor} roughness={0.8} />
      </mesh>
      {/* Helmet */}
      <mesh position={[0, 0.62, -0.05]} castShadow>
        <sphereGeometry args={[0.145, 12, 10]} />
        <meshStandardMaterial color={helmetColor} roughness={0.25} metalness={0.2} />
      </mesh>
      {/* Helmet Visor */}
      <mesh position={[0, 0.61, -0.14]}>
        <boxGeometry args={[0.2, 0.08, 0.08]} />
        <meshStandardMaterial color="#0F172A" roughness={0.15} metalness={0.6} />
      </mesh>
    </group>
  );
}

function LightCluster({
  w,
  l,
  yHead = 0.48,
  yTail = 0.52,
  isNight,
  isBraking,
  turnSignal,
  isMotorcycle = false,
}) {
  const leftBlinkerRef = useRef();
  const rightBlinkerRef = useRef();

  useFrame((state) => {
    const pulse = Math.sin(state.clock.elapsedTime * 11.0) > 0 ? 2.4 : 0.05;
    if (leftBlinkerRef.current) {
      leftBlinkerRef.current.material.emissiveIntensity =
        turnSignal === 'left' || turnSignal === 'hazard' ? pulse : 0;
    }
    if (rightBlinkerRef.current) {
      rightBlinkerRef.current.material.emissiveIntensity =
        turnSignal === 'right' || turnSignal === 'hazard' ? pulse : 0;
    }
  });

  const headX = isMotorcycle ? 0 : w * 0.34;
  const tailX = isMotorcycle ? 0 : w * 0.34;
  const headWidth = isMotorcycle ? 0.14 : 0.24;

  return (
    <group>
      {/* Headlamps (-Z front) */}
      {isMotorcycle ? (
        <mesh position={[0, yHead, -l * 0.43]}>
          <cylinderGeometry args={[0.09, 0.09, 0.08, 10]} rotation={[Math.PI / 2, 0, 0]} />
          <meshStandardMaterial
            color="#FFFBEB"
            emissive="#FEF3C7"
            emissiveIntensity={isNight ? 2.6 : 0.5}
          />
        </mesh>
      ) : (
        <>
          <mesh position={[-headX, yHead, -l * 0.495]}>
            <boxGeometry args={[headWidth, 0.14, 0.05]} />
            <meshStandardMaterial
              color="#FFFBEB"
              emissive="#FEF08A"
              emissiveIntensity={isNight ? 2.5 : 0.45}
            />
          </mesh>
          <mesh position={[headX, yHead, -l * 0.495]}>
            <boxGeometry args={[headWidth, 0.14, 0.05]} />
            <meshStandardMaterial
              color="#FFFBEB"
              emissive="#FEF08A"
              emissiveIntensity={isNight ? 2.5 : 0.45}
            />
          </mesh>
        </>
      )}

      {/* Night Road Light Pool */}
      {isNight && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.025, -l * 0.5 - 2.4]}>
          <coneGeometry args={[1.75, 4.6, 12]} />
          <meshBasicMaterial color="#FEF9C3" transparent opacity={0.14} depthWrite={false} />
        </mesh>
      )}

      {/* Brake / Tail Lights (+Z rear) */}
      {isMotorcycle ? (
        <mesh position={[0, yTail, l * 0.45]}>
          <boxGeometry args={[0.16, 0.09, 0.05]} />
          <meshStandardMaterial
            color="#EF4444"
            emissive="#EF4444"
            emissiveIntensity={isBraking ? 2.6 : 0.45}
          />
        </mesh>
      ) : (
        <>
          <mesh position={[-tailX, yTail, l * 0.495]}>
            <boxGeometry args={[0.26, 0.14, 0.05]} />
            <meshStandardMaterial
              color="#EF4444"
              emissive="#EF4444"
              emissiveIntensity={isBraking ? 2.8 : 0.45}
            />
          </mesh>
          <mesh position={[tailX, yTail, l * 0.495]}>
            <boxGeometry args={[0.26, 0.14, 0.05]} />
            <meshStandardMaterial
              color="#EF4444"
              emissive="#EF4444"
              emissiveIntensity={isBraking ? 2.8 : 0.45}
            />
          </mesh>
        </>
      )}

      {/* Directional Turn Blinkers */}
      <mesh ref={leftBlinkerRef} position={[-(isMotorcycle ? 0.22 : w * 0.47), yHead, -l * 0.46]}>
        <boxGeometry args={[0.08, 0.09, 0.08]} />
        <meshStandardMaterial color="#F59E0B" emissive="#F59E0B" emissiveIntensity={0} />
      </mesh>
      <mesh ref={rightBlinkerRef} position={[isMotorcycle ? 0.22 : w * 0.47, yHead, -l * 0.46]}>
        <boxGeometry args={[0.08, 0.09, 0.08]} />
        <meshStandardMaterial color="#F59E0B" emissive="#F59E0B" emissiveIntensity={0} />
      </mesh>
    </group>
  );
}

function EmergencyBeaconBar({ width = 1.1, y = 2.55, z = -0.9 }) {
  const redBeaconRef = useRef();
  const blueBeaconRef = useRef();
  const strobeLightRef = useRef();

  useFrame((state) => {
    const phase = Math.floor(state.clock.elapsedTime * 7) % 2 === 0;
    if (redBeaconRef.current) {
      redBeaconRef.current.material.emissiveIntensity = phase ? 3.5 : 0.25;
    }
    if (blueBeaconRef.current) {
      blueBeaconRef.current.material.emissiveIntensity = !phase ? 3.5 : 0.25;
    }
    if (strobeLightRef.current) {
      strobeLightRef.current.color.set(phase ? '#EF4444' : '#3B82F6');
    }
  });

  return (
    <group position={[0, y, z]}>
      <mesh material={SHARED_DARK_TRIM_MAT}>
        <boxGeometry args={[width, 0.1, 0.28]} />
      </mesh>
      <mesh ref={redBeaconRef} position={[-width * 0.28, 0.05, 0]}>
        <boxGeometry args={[width * 0.34, 0.14, 0.22]} />
        <meshStandardMaterial color="#EF4444" emissive="#EF4444" emissiveIntensity={3} />
      </mesh>
      <mesh ref={blueBeaconRef} position={[width * 0.28, 0.05, 0]}>
        <boxGeometry args={[width * 0.34, 0.14, 0.22]} />
        <meshStandardMaterial color="#3B82F6" emissive="#3B82F6" emissiveIntensity={3} />
      </mesh>
      <pointLight ref={strobeLightRef} position={[0, 0.45, 0]} intensity={1.8} distance={10} />
    </group>
  );
}

function DetailedIndianVehicle({ vehicle, dims, isNight, speedRef, castShadow }) {
  const { type, length: l, width: w } = dims;
  const isBraking = Boolean(vehicle.is_braking) || (vehicle.speed_kmh || 0) < 2.2;
  const turnSignal = vehicle.turn_signal || 'none';

  const bodyMat = useMemo(() => {
    const idx = hashIdIndex(vehicle.id, CAR_PALETTE.length);
    const bikeIdx = hashIdIndex(vehicle.id, TWO_WHEELER_PALETTE.length);
    const truckIdx = hashIdIndex(vehicle.id, TRUCK_BODY_PALETTE.length);

    if (type === 'motorcycle') {
      return new THREE.MeshStandardMaterial({ color: TWO_WHEELER_PALETTE[bikeIdx], metalness: 0.45, roughness: 0.32 });
    }
    if (type === 'scooter') {
      return new THREE.MeshStandardMaterial({ color: ['#00B3A6', '#E2E8F0', '#38BDF8', '#F59E0B'][bikeIdx % 4], metalness: 0.35, roughness: 0.35 });
    }
    if (type === 'truck') {
      return new THREE.MeshStandardMaterial({ color: TRUCK_BODY_PALETTE[truckIdx], roughness: 0.72 });
    }
    if (type === 'bus') {
      return new THREE.MeshStandardMaterial({ color: '#16A34A', roughness: 0.42, metalness: 0.15 });
    }
    if (type === 'ambulance') {
      return new THREE.MeshStandardMaterial({ color: '#F8FAFC', roughness: 0.32, metalness: 0.1 });
    }
    if (type === 'fire_engine') {
      return new THREE.MeshStandardMaterial({ color: '#DC2626', roughness: 0.3, metalness: 0.25 });
    }
    if (type === 'police') {
      return new THREE.MeshStandardMaterial({ color: '#1E293B', roughness: 0.32, metalness: 0.3 });
    }
    return new THREE.MeshStandardMaterial({
      color: CAR_PALETTE[idx],
      metalness: 0.5,
      roughness: 0.28,
    });
  }, [vehicle.id, type]);

  useEffect(() => {
    return () => bodyMat.dispose();
  }, [bodyMat]);

  // 1. MOTORCYCLE
  if (type === 'motorcycle') {
    return (
      <group>
        {/* Main Frame + Fuel Tank */}
        <mesh position={[0, 0.56, 0.05]} material={SHARED_DARK_TRIM_MAT} castShadow={castShadow}>
          <boxGeometry args={[0.2, 0.22, 1.08]} />
        </mesh>
        <mesh position={[0, 0.72, -0.25]} material={bodyMat} castShadow={castShadow}>
          <boxGeometry args={[0.28, 0.2, 0.48]} />
        </mesh>
        {/* Stepped Seat */}
        <mesh position={[0, 0.67, 0.24]} material={SHARED_DARK_TRIM_MAT}>
          <boxGeometry args={[0.24, 0.1, 0.58]} />
        </mesh>
        {/* Twin Front Telescopic Forks + Mudguard */}
        <mesh position={[0, 0.64, -0.54]} rotation={[-0.36, 0, 0]} material={SHARED_CHROME_MAT}>
          <cylinderGeometry args={[0.045, 0.045, 0.68, 8]} />
        </mesh>
        {/* Handlebars */}
        <mesh position={[0, 0.92, -0.45]} material={SHARED_DARK_TRIM_MAT}>
          <boxGeometry args={[0.64, 0.05, 0.06]} />
        </mesh>
        {/* Silver Side Muffler */}
        <mesh position={[0.14, 0.3, 0.32]} rotation={[Math.PI / 2, 0, 0]} material={SHARED_CHROME_MAT}>
          <cylinderGeometry args={[0.04, 0.045, 0.68, 8]} />
        </mesh>
        <TwoWheelerRider jacketColor="#1E293B" helmetColor="#F1F5F9" />
        <SpinningWheel position={[0, 0.3, -0.68]} radius={0.3} width={0.11} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[0, 0.3, 0.68]} radius={0.3} width={0.13} speedRef={speedRef} castShadow={castShadow} />
        <LightCluster w={w} l={l} yHead={0.78} yTail={0.68} isNight={isNight} isBraking={isBraking} turnSignal={turnSignal} isMotorcycle />
      </group>
    );
  }

  // 2. SCOOTER (Step-through apron + floorboard + compact wheels)
  if (type === 'scooter') {
    return (
      <group>
        {/* Flat Floorboard */}
        <mesh position={[0, 0.26, -0.1]} material={SHARED_DARK_TRIM_MAT} castShadow={castShadow}>
          <boxGeometry args={[0.38, 0.07, 0.65]} />
        </mesh>
        {/* Front Vertical Shield Apron */}
        <mesh position={[0, 0.56, -0.52]} rotation={[-0.18, 0, 0]} material={bodyMat} castShadow={castShadow}>
          <boxGeometry args={[0.36, 0.58, 0.16]} />
        </mesh>
        {/* Rounded Rear Engine Shell */}
        <mesh position={[0, 0.44, 0.32]} material={bodyMat} castShadow={castShadow}>
          <boxGeometry args={[0.42, 0.36, 0.72]} />
        </mesh>
        {/* Flat Seat */}
        <mesh position={[0, 0.64, 0.28]} material={SHARED_DARK_TRIM_MAT}>
          <boxGeometry args={[0.3, 0.09, 0.62]} />
        </mesh>
        {/* Handlebar Cowl */}
        <mesh position={[0, 0.88, -0.48]} material={bodyMat}>
          <boxGeometry args={[0.54, 0.1, 0.14]} />
        </mesh>
        <TwoWheelerRider jacketColor="#334155" helmetColor="#E0F2FE" isScooter />
        <SpinningWheel position={[0, 0.22, -0.62]} radius={0.22} width={0.1} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[0, 0.22, 0.6]} radius={0.22} width={0.11} speedRef={speedRef} castShadow={castShadow} />
        <LightCluster w={w} l={l} yHead={0.87} yTail={0.55} isNight={isNight} isBraking={isBraking} turnSignal={turnSignal} isMotorcycle />
      </group>
    );
  }

  // 3. INDIAN AUTO-RICKSHAW (Iconic Green Lower Body + Golden Yellow Canopy + 3 Wheels)
  if (type === 'auto_rickshaw') {
    return (
      <group>
        {/* Lower Green Body Tub */}
        <mesh position={[0, 0.5, 0.18]} castShadow={castShadow}>
          <boxGeometry args={[1.28, 0.56, 1.98]} />
          <meshStandardMaterial color="#15803D" roughness={0.45} metalness={0.2} />
        </mesh>
        {/* Sloped Front Cowl + Central Mudguard */}
        <mesh position={[0, 0.54, -0.92]} rotation={[0.22, 0, 0]} castShadow={castShadow}>
          <boxGeometry args={[0.82, 0.58, 0.52]} />
          <meshStandardMaterial color="#166534" roughness={0.45} />
        </mesh>
        {/* Front Windshield Frame & Glass */}
        <mesh position={[0, 1.15, -0.72]} rotation={[-0.2, 0, 0]} material={SHARED_GLASS_MAT}>
          <boxGeometry args={[0.92, 0.68, 0.06]} />
        </mesh>
        {/* Supporting Black Canopy Frame Posts */}
        <mesh position={[-0.56, 1.16, 0.96]} material={SHARED_DARK_TRIM_MAT}>
          <boxGeometry args={[0.07, 0.88, 0.07]} />
        </mesh>
        <mesh position={[0.56, 1.16, 0.96]} material={SHARED_DARK_TRIM_MAT}>
          <boxGeometry args={[0.07, 0.88, 0.07]} />
        </mesh>
        {/* Golden-Yellow Ragtop Canopy Roof */}
        <mesh position={[0, 1.62, 0.14]} castShadow={castShadow}>
          <boxGeometry args={[1.26, 0.24, 2.08]} />
          <meshStandardMaterial color="#FACC15" roughness={0.62} />
        </mesh>
        {/* Yellow Rear Upper Flap */}
        <mesh position={[0, 1.24, 1.12]}>
          <boxGeometry args={[1.18, 0.56, 0.1]} />
          <meshStandardMaterial color="#EAB308" roughness={0.68} />
        </mesh>
        {/* 3 Wheels: 1 centered front + 2 rear */}
        <SpinningWheel position={[0, 0.23, -1.04]} radius={0.23} width={0.14} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[-0.56, 0.23, 0.88]} radius={0.23} width={0.14} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[0.56, 0.23, 0.88]} radius={0.23} width={0.14} speedRef={speedRef} castShadow={castShadow} />
        <LightCluster w={w} l={l} yHead={0.56} yTail={0.48} isNight={isNight} isBraking={isBraking} turnSignal={turnSignal} isMotorcycle />
      </group>
    );
  }

  // 4. CITY TRANSIT BUS
  if (type === 'bus') {
    const wheelZ = l * 0.31;
    return (
      <group>
        {/* Main Coach Body */}
        <mesh position={[0, 1.68, 0]} material={bodyMat} castShadow={castShadow} receiveShadow>
          <boxGeometry args={[w, 2.55, l]} />
        </mesh>
        {/* Cream Window-Line Belt & Glacier Livery Accent */}
        <mesh position={[0, 2.15, 0]}>
          <boxGeometry args={[w + 0.02, 0.98, l - 0.15]} />
          <meshStandardMaterial color="#0F172A" roughness={0.14} metalness={0.5} />
        </mesh>
        <mesh position={[0, 0.92, 0]}>
          <boxGeometry args={[w + 0.02, 0.22, l + 0.01]} />
          <meshStandardMaterial color="#F8FAFC" roughness={0.4} />
        </mesh>
        {/* Front Panoramic Windshield + LED Destination Header */}
        <mesh position={[0, 2.02, -l * 0.501]} material={SHARED_GLASS_MAT}>
          <boxGeometry args={[w * 0.9, 1.15, 0.05]} />
        </mesh>
        <mesh position={[0, 2.75, -l * 0.502]}>
          <boxGeometry args={[w * 0.72, 0.24, 0.04]} />
          <meshStandardMaterial color="#090D16" emissive="#F59E0B" emissiveIntensity={0.85} />
        </mesh>
        {/* Dual Rooftop AC Pods */}
        <mesh position={[0, 3.05, -l * 0.16]} castShadow={castShadow}>
          <boxGeometry args={[w * 0.62, 0.24, 2.2]} />
          <meshStandardMaterial color="#E2E8F0" roughness={0.5} />
        </mesh>
        <mesh position={[0, 3.05, l * 0.2]} castShadow={castShadow}>
          <boxGeometry args={[w * 0.62, 0.24, 2.0]} />
          <meshStandardMaterial color="#E2E8F0" roughness={0.5} />
        </mesh>
        {/* Front & Rear Bumpers */}
        <mesh position={[0, 0.42, -l * 0.49]} material={SHARED_DARK_TRIM_MAT}>
          <boxGeometry args={[w + 0.04, 0.24, 0.16]} />
        </mesh>
        <mesh position={[0, 0.42, l * 0.49]} material={SHARED_DARK_TRIM_MAT}>
          <boxGeometry args={[w + 0.04, 0.24, 0.16]} />
        </mesh>
        <SpinningWheel position={[-w * 0.47, 0.48, -wheelZ]} radius={0.48} width={0.28} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[w * 0.47, 0.48, -wheelZ]} radius={0.48} width={0.28} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[-w * 0.47, 0.48, wheelZ]} radius={0.48} width={0.34} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[w * 0.47, 0.48, wheelZ]} radius={0.48} width={0.34} speedRef={speedRef} castShadow={castShadow} />
        <LightCluster w={w} l={l} yHead={0.72} yTail={0.75} isNight={isNight} isBraking={isBraking} turnSignal={turnSignal} />
      </group>
    );
  }

  // 5. INDIAN CARGO TRUCK
  if (type === 'truck') {
    const cabLen = 2.2;
    const cargoLen = l - cabLen - 0.3;
    const cabZ = -l * 0.5 + cabLen * 0.5;
    const cargoZ = l * 0.5 - cargoLen * 0.5;
    return (
      <group>
        {/* Chassis Frame */}
        <mesh position={[0, 0.62, 0]} material={SHARED_DARK_TRIM_MAT}>
          <boxGeometry args={[w * 0.82, 0.24, l * 0.94]} />
        </mesh>
        {/* Saffron-Orange Driver Cab */}
        <mesh position={[0, 1.65, cabZ]} castShadow={castShadow}>
          <boxGeometry args={[w * 0.94, 1.85, cabLen]} />
          <meshStandardMaterial color="#EA580C" roughness={0.4} metalness={0.2} />
        </mesh>
        {/* Cab Aerodynamic Wind Deflector */}
        <mesh position={[0, 2.75, cabZ + 0.25]} rotation={[0.35, 0, 0]}>
          <boxGeometry args={[w * 0.86, 0.35, 1.1]} />
          <meshStandardMaterial color="#C2410C" roughness={0.45} />
        </mesh>
        {/* Cab Windshield & Silver Grille */}
        <mesh position={[0, 1.98, cabZ - cabLen * 0.505]} material={SHARED_GLASS_MAT}>
          <boxGeometry args={[w * 0.84, 0.68, 0.05]} />
        </mesh>
        <mesh position={[0, 1.18, cabZ - cabLen * 0.505]} material={SHARED_CHROME_MAT}>
          <boxGeometry args={[w * 0.72, 0.42, 0.06]} />
        </mesh>
        {/* Cargo Box Body */}
        <mesh position={[0, 1.92, cargoZ]} material={bodyMat} castShadow={castShadow} receiveShadow>
          <boxGeometry args={[w, 2.25, cargoLen]} />
        </mesh>
        {/* Rear Hazard Trim */}
        <mesh position={[0, 0.82, l * 0.495]}>
          <boxGeometry args={[w * 0.92, 0.22, 0.06]} />
          <meshStandardMaterial color="#FACC15" />
        </mesh>
        <SpinningWheel position={[-w * 0.46, 0.48, cabZ - 0.1]} radius={0.48} width={0.28} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[w * 0.46, 0.48, cabZ - 0.1]} radius={0.48} width={0.28} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[-w * 0.46, 0.48, cargoZ + 0.75]} radius={0.48} width={0.34} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[w * 0.46, 0.48, cargoZ + 0.75]} radius={0.48} width={0.34} speedRef={speedRef} castShadow={castShadow} />
        <LightCluster w={w} l={l} yHead={0.82} yTail={0.82} isNight={isNight} isBraking={isBraking} turnSignal={turnSignal} />
      </group>
    );
  }

  // 6. FIRE ENGINE
  if (type === 'fire_engine') {
    return (
      <group>
        <mesh position={[0, 1.62, 0]} material={bodyMat} castShadow={castShadow}>
          <boxGeometry args={[w, 2.35, l]} />
        </mesh>
        {/* Silver Equipment Roll-Up Bays */}
        <mesh position={[0, 1.38, 0.45]} material={SHARED_CHROME_MAT}>
          <boxGeometry args={[w + 0.03, 1.1, l * 0.52]} />
        </mesh>
        {/* Front Crew Windshield */}
        <mesh position={[0, 2.05, -l * 0.502]} material={SHARED_GLASS_MAT}>
          <boxGeometry args={[w * 0.88, 0.82, 0.05]} />
        </mesh>
        {/* Chrome Extension Roof Ladder */}
        <mesh position={[0, 2.9, 0.55]} material={SHARED_CHROME_MAT} castShadow={castShadow}>
          <boxGeometry args={[0.72, 0.18, l * 0.65]} />
        </mesh>
        <EmergencyBeaconBar width={1.4} y={2.88} z={-l * 0.34} />
        <SpinningWheel position={[-w * 0.46, 0.48, -l * 0.31]} radius={0.48} width={0.28} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[w * 0.46, 0.48, -l * 0.31]} radius={0.48} width={0.28} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[-w * 0.46, 0.48, l * 0.3]} radius={0.48} width={0.32} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[w * 0.46, 0.48, l * 0.3]} radius={0.48} width={0.32} speedRef={speedRef} castShadow={castShadow} />
        <LightCluster w={w} l={l} yHead={0.82} yTail={0.82} isNight={isNight} isBraking={isBraking} turnSignal={turnSignal} />
      </group>
    );
  }

  // 7. AMBULANCE
  if (type === 'ambulance') {
    return (
      <group>
        {/* High-Roof Medical Van Chassis */}
        <mesh position={[0, 1.25, 0.1]} material={bodyMat} castShadow={castShadow}>
          <boxGeometry args={[w, 1.78, l * 0.88]} />
        </mesh>
        {/* Front Nose Hood */}
        <mesh position={[0, 0.82, -l * 0.38]} material={bodyMat} castShadow={castShadow}>
          <boxGeometry args={[w * 0.96, 0.9, l * 0.24]} />
        </mesh>
        {/* Sloped Windshield */}
        <mesh position={[0, 1.52, -l * 0.35]} rotation={[-0.36, 0, 0]} material={SHARED_GLASS_MAT}>
          <boxGeometry args={[w * 0.86, 0.68, 0.06]} />
        </mesh>
        {/* Crimson Red Emergency Livery Stripe & Cross Emblem */}
        <mesh position={[0, 0.95, 0.12]}>
          <boxGeometry args={[w + 0.02, 0.2, l * 0.86]} />
          <meshStandardMaterial color="#EF4444" />
        </mesh>
        <mesh position={[0, 1.52, 0.4]}>
          <boxGeometry args={[w + 0.03, 0.48, 0.16]} />
          <meshStandardMaterial color="#EF4444" />
        </mesh>
        <mesh position={[0, 1.52, 0.4]}>
          <boxGeometry args={[w + 0.03, 0.16, 0.48]} />
          <meshStandardMaterial color="#EF4444" />
        </mesh>
        <EmergencyBeaconBar width={1.25} y={2.22} z={-l * 0.2} />
        <SpinningWheel position={[-w * 0.45, 0.38, -l * 0.32]} radius={0.38} width={0.22} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[w * 0.45, 0.38, -l * 0.32]} radius={0.38} width={0.22} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[-w * 0.45, 0.38, l * 0.32]} radius={0.38} width={0.22} speedRef={speedRef} castShadow={castShadow} />
        <SpinningWheel position={[w * 0.45, 0.38, l * 0.32]} radius={0.38} width={0.22} speedRef={speedRef} castShadow={castShadow} />
        <LightCluster w={w} l={l} yHead={0.72} yTail={0.74} isNight={isNight} isBraking={isBraking} turnSignal={turnSignal} />
      </group>
    );
  }

  // 8. HATCHBACK / SEDAN / SUV / POLICE FOUR-WHEELERS
  const isSuv = type === 'suv';
  const isHatch = type === 'hatchback';
  const isPolice = type === 'police';
  const wheelRad = isSuv ? 0.36 : 0.31;
  const clearanceY = isSuv ? 0.42 : 0.33;
  const lowerH = isSuv ? 0.62 : 0.52;
  const cabinLen = isSuv ? l * 0.64 : isHatch ? l * 0.62 : l * 0.5;
  const cabinZ = isSuv ? 0.38 : isHatch ? 0.38 : 0.2;
  const cabinH = isSuv ? 0.66 : 0.52;

  return (
    <group>
      {/* Lower Sculpted Body */}
      <mesh position={[0, clearanceY + lowerH * 0.4, 0]} material={bodyMat} castShadow={castShadow} receiveShadow>
        <boxGeometry args={[w, lowerH, l]} />
      </mesh>
      {/* Dark Lower Sill / Wheel-Arch Cladding (prominent on SUV) */}
      <mesh position={[0, clearanceY - 0.04, 0]} material={SHARED_DARK_TRIM_MAT}>
        <boxGeometry args={[w + 0.03, isSuv ? 0.22 : 0.14, l + 0.02]} />
      </mesh>
      {/* Upper Cabin Roofline */}
      <mesh position={[0, clearanceY + lowerH + cabinH * 0.42, cabinZ]} material={bodyMat} castShadow={castShadow}>
        <boxGeometry args={[w * 0.85, cabinH, cabinLen]} />
      </mesh>
      {/* Tinted Window Greenhouse Band */}
      <mesh position={[0, clearanceY + lowerH + cabinH * 0.38, cabinZ]} material={SHARED_GLASS_MAT}>
        <boxGeometry args={[w * 0.865, cabinH * 0.66, cabinLen - 0.16]} />
      </mesh>
      {/* Sloped Front Windshield + Rear Window */}
      <mesh position={[0, clearanceY + lowerH + 0.16, cabinZ - cabinLen * 0.5 - 0.12]} rotation={[-0.45, 0, 0]} material={SHARED_GLASS_MAT}>
        <boxGeometry args={[w * 0.82, cabinH * 0.88, 0.08]} />
      </mesh>
      {/* Front Grille Accent */}
      <mesh position={[0, clearanceY + lowerH * 0.26, -l * 0.502]} material={SHARED_CHROME_MAT}>
        <boxGeometry args={[w * 0.44, 0.16, 0.04]} />
      </mesh>
      {/* Side Wing Mirrors */}
      <mesh position={[-w * 0.51, clearanceY + lowerH * 0.85, cabinZ - cabinLen * 0.42]} material={bodyMat}>
        <boxGeometry args={[0.14, 0.1, 0.12]} />
      </mesh>
      <mesh position={[w * 0.51, clearanceY + lowerH * 0.85, cabinZ - cabinLen * 0.42]} material={bodyMat}>
        <boxGeometry args={[0.14, 0.1, 0.12]} />
      </mesh>
      {/* Police Livery Stripe + Lightbar */}
      {isPolice && (
        <>
          <mesh position={[0, clearanceY + lowerH * 0.42, 0.1]}>
            <boxGeometry args={[w + 0.03, 0.2, l * 0.48]} />
            <meshStandardMaterial color="#F8FAFC" />
          </mesh>
          <EmergencyBeaconBar width={1.05} y={clearanceY + lowerH + cabinH + 0.02} z={cabinZ - 0.1} />
        </>
      )}

      <SpinningWheel position={[-w * 0.46, wheelRad, -l * 0.31]} radius={wheelRad} width={0.21} speedRef={speedRef} castShadow={castShadow} />
      <SpinningWheel position={[w * 0.46, wheelRad, -l * 0.31]} radius={wheelRad} width={0.21} speedRef={speedRef} castShadow={castShadow} />
      <SpinningWheel position={[-w * 0.46, wheelRad, l * 0.31]} radius={wheelRad} width={0.21} speedRef={speedRef} castShadow={castShadow} />
      <SpinningWheel position={[w * 0.46, wheelRad, l * 0.31]} radius={wheelRad} width={0.21} speedRef={speedRef} castShadow={castShadow} />
      <LightCluster
        w={w}
        l={l}
        yHead={clearanceY + lowerH * 0.44}
        yTail={clearanceY + lowerH * 0.48}
        isNight={isNight}
        isBraking={isBraking}
        turnSignal={turnSignal}
      />
    </group>
  );
}

export function VehicleMesh3D({
  vehicle,
  networkMeta = DEFAULT_NETWORK_META,
  isSelected,
  isHovered,
  isDimmed = false,
  isNight = false,
  quality = 'high',
  onHover,
  onLeave,
  onClick,
  onPositionReport,
}) {
  const groupRef = useRef();
  const bodyTiltRef = useRef();
  const speedRef = useRef(vehicle.speed_kmh || 0);
  speedRef.current = vehicle.speed_kmh || 0;

  const dims = useMemo(
    () => getVehicleDimensions(vehicle.vehicle_type || vehicle.type, vehicle),
    [vehicle.vehicle_type, vehicle.type, vehicle.length_m, vehicle.width_m]
  );

  const worldTarget = useMemo(
    () => sumoToWorldTransform(vehicle, networkMeta, true),
    [
      vehicle.x,
      vehicle.y,
      vehicle.angle,
      networkMeta?.center_x,
      networkMeta?.center_y,
      dims.length,
    ]
  );

  // Buffered interpolation window between previous and latest SUMO step targets
  const interpRef = useRef({
    initialized: false,
    prevX: worldTarget.x,
    prevZ: worldTarget.z,
    prevRot: worldTarget.rotY,
    nextX: worldTarget.x,
    nextZ: worldTarget.z,
    nextRot: worldTarget.rotY,
    stepStartMs: performance.now(),
    stepDurationMs: 1000,
    prevYawForRoll: worldTarget.rotY,
    yawRate: 0,
  });

  // Snap immediately onto actual coordinate at initial spawn so newly spawned SUMO cars never glide from (0,0,0)
  useLayoutEffect(() => {
    if (groupRef.current && !interpRef.current.initialized) {
      groupRef.current.position.set(worldTarget.x, 0, worldTarget.z);
      groupRef.current.rotation.y = worldTarget.rotY;
      interpRef.current.initialized = true;
      interpRef.current.prevX = worldTarget.x;
      interpRef.current.prevZ = worldTarget.z;
      interpRef.current.nextX = worldTarget.x;
      interpRef.current.nextZ = worldTarget.z;
      interpRef.current.prevRot = worldTarget.rotY;
      interpRef.current.nextRot = worldTarget.rotY;
    }
  }, [worldTarget]);

  // Enqueue new trajectory sample when SUMO position/angle advances
  useEffect(() => {
    const st = interpRef.current;
    const now = performance.now();
    const movedSq = (worldTarget.x - st.nextX) ** 2 + (worldTarget.z - st.nextZ) ** 2;
    if (movedSq < 0.0001 && Math.abs(worldTarget.rotY - st.nextRot) < 0.001) {
      return;
    }

    // Current interpolated pose becomes new segment start for glitch-free continuity
    if (groupRef.current) {
      st.prevX = groupRef.current.position.x;
      st.prevZ = groupRef.current.position.z;
      st.prevRot = groupRef.current.rotation.y;
    } else {
      st.prevX = st.nextX;
      st.prevZ = st.nextZ;
      st.prevRot = st.nextRot;
    }

    // Large position jumps (> 28m, e.g., SUMO loop restart or teleport) snap instead of streaking across scene
    if ((worldTarget.x - st.prevX) ** 2 + (worldTarget.z - st.prevZ) ** 2 > 784) {
      st.prevX = worldTarget.x;
      st.prevZ = worldTarget.z;
      st.prevRot = worldTarget.rotY;
      if (groupRef.current) {
        groupRef.current.position.set(worldTarget.x, 0, worldTarget.z);
        groupRef.current.rotation.y = worldTarget.rotY;
      }
    }

    const elapsed = now - st.stepStartMs;
    const simSpeed = Number(networkMeta?.sim_speed ?? 1.0);
    const expectedMs = Math.max(120, Math.min(1250, 1000 / Math.max(0.25, simSpeed)));
    st.stepDurationMs = elapsed > 80 && elapsed < 1800 ? expectedMs * 0.92 : expectedMs;
    st.stepStartMs = now;
    st.nextX = worldTarget.x;
    st.nextZ = worldTarget.z;
    st.nextRot = worldTarget.rotY;

    let dYaw = worldTarget.rotY - st.prevYawForRoll;
    while (dYaw < -Math.PI) dYaw += Math.PI * 2;
    while (dYaw > Math.PI) dYaw -= Math.PI * 2;
    st.yawRate = dYaw;
    st.prevYawForRoll = worldTarget.rotY;
  }, [worldTarget, networkMeta?.sim_speed]);

  const isTwoWheeler = dims.type === 'motorcycle' || dims.type === 'scooter';
  const castShadow = quality !== 'low';

  useFrame((_, delta) => {
    if (!groupRef.current) return;
    const st = interpRef.current;

    // Interpolate across actual interval between previous and current TraCI frame
    const rawT = (performance.now() - st.stepStartMs) / Math.max(100, st.stepDurationMs);
    const t = Math.min(1, Math.max(0, rawT));

    const ix = THREE.MathUtils.lerp(st.prevX, st.nextX, t);
    const iz = THREE.MathUtils.lerp(st.prevZ, st.nextZ, t);

    // Extra damping blend eliminates tiny network jitter
    const smooth = Math.min(1, delta * 18);
    groupRef.current.position.x = THREE.MathUtils.lerp(groupRef.current.position.x, ix, smooth);
    groupRef.current.position.z = THREE.MathUtils.lerp(groupRef.current.position.z, iz, smooth);

    let dRot = st.nextRot - st.prevRot;
    while (dRot < -Math.PI) dRot += Math.PI * 2;
    while (dRot > Math.PI) dRot -= Math.PI * 2;
    const targetRot = st.prevRot + dRot * t;

    let curDiff = targetRot - groupRef.current.rotation.y;
    while (curDiff < -Math.PI) curDiff += Math.PI * 2;
    while (curDiff > Math.PI) curDiff -= Math.PI * 2;
    groupRef.current.rotation.y += curDiff * smooth;

    if (onPositionReport && isSelected) {
      onPositionReport(
        groupRef.current.position.x,
        groupRef.current.position.z,
        groupRef.current.rotation.y
      );
    }

    // Two-wheeler corner lean + subtle brake pitch
    if (bodyTiltRef.current) {
      const targetRoll = isTwoWheeler
        ? THREE.MathUtils.clamp(-st.yawRate * 0.45, -0.32, 0.32)
        : THREE.MathUtils.clamp(-st.yawRate * 0.08, -0.05, 0.05);
      const targetPitch =
        vehicle.is_braking && (vehicle.speed_kmh || 0) > 2.5 ? -0.035 : 0;

      bodyTiltRef.current.rotation.z = THREE.MathUtils.lerp(
        bodyTiltRef.current.rotation.z,
        targetRoll,
        Math.min(1, delta * 9)
      );
      bodyTiltRef.current.rotation.x = THREE.MathUtils.lerp(
        bodyTiltRef.current.rotation.x,
        targetPitch,
        Math.min(1, delta * 9)
      );
    }
  });

  const ringRadius = Math.max(dims.length, dims.width) * 0.62;
  const isEmergency = Boolean(vehicle.is_emergency) || dims.group === 'emergency';

  return (
    <group>
      {/* Selected Vehicle Trajectory Projection */}
      {isSelected && (vehicle.speed_kmh || 0) > 2 && (
        <Line
          points={[
            [worldTarget.x, 0.1, worldTarget.z],
            [
              worldTarget.x - Math.sin(worldTarget.rotY) * 14,
              0.1,
              worldTarget.z - Math.cos(worldTarget.rotY) * 14,
            ],
          ]}
          color="#00B3A6"
          lineWidth={2.5}
          dashed
          dashSize={0.9}
          gapSize={0.55}
        />
      )}

      <group
        ref={groupRef}
        onPointerOver={(e) => {
          e.stopPropagation();
          onHover?.(vehicle);
        }}
        onPointerOut={(e) => {
          e.stopPropagation();
          onLeave?.();
        }}
        onClick={(e) => {
          e.stopPropagation();
          onClick?.(vehicle);
        }}
      >
        <group ref={bodyTiltRef} scale={isHovered && !isSelected ? 1.04 : 1}>
          <DetailedIndianVehicle
            vehicle={vehicle}
            dims={dims}
            isNight={isNight}
            speedRef={speedRef}
            castShadow={castShadow}
          />
        </group>

        {/* Subtle Emergency Priority Halo */}
        {isEmergency && (
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.04, 0]}>
            <ringGeometry args={[ringRadius, ringRadius + 0.35, 28]} />
            <meshBasicMaterial color="#EF4444" transparent opacity={0.65} />
          </mesh>
        )}

        {/* Selected Highlight Ring */}
        {isSelected && (
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.055, 0]}>
            <ringGeometry args={[ringRadius + 0.15, ringRadius + 0.55, 32]} />
            <meshBasicMaterial color="#00B3A6" transparent opacity={0.9} />
          </mesh>
        )}

        {/* Dimmed Hover Hint */}
        {isHovered && !isSelected && (
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.045, 0]}>
            <ringGeometry args={[ringRadius + 0.1, ringRadius + 0.36, 28]} />
            <meshBasicMaterial color="#5BAFF9" transparent opacity={isDimmed ? 0.3 : 0.7} />
          </mesh>
        )}
      </group>
    </group>
  );
}
