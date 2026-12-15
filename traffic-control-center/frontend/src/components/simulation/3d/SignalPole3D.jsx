import React, { useMemo } from 'react';
import { Html } from '@react-three/drei';
import { computeRoadGeometry, DEFAULT_NETWORK_META } from './sumoCoordTransform';

function SignalHeadBox({ position, isRed, isYellow, isGreen, doubleSided = false }) {
  return (
    <group position={position}>
      {/* Matte Black Weatherproof Polycarbonate Housing */}
      <mesh castShadow>
        <boxGeometry args={[0.56, 1.48, 0.44]} />
        <meshStandardMaterial color="#0F172A" roughness={0.55} metalness={0.2} />
      </mesh>
      {/* Yellow Hi-Vis Border Backplate (Authentic Indian Smart Signal) */}
      <mesh position={[0, 0, 0.2]}>
        <boxGeometry args={[0.72, 1.64, 0.05]} />
        <meshStandardMaterial color="#EAB308" roughness={0.45} />
      </mesh>

      {/* Visor Hoods + Emissive Lenses facing incoming (-Z) */}
      {[
        { y: 0.46, active: isRed, onCol: '#EF4444', offCol: '#450A0A' },
        { y: 0, active: isYellow, onCol: '#F59E0B', offCol: '#451A03' },
        { y: -0.46, active: isGreen, onCol: '#22C55E', offCol: '#052E16' },
      ].map((lens, idx) => (
        <group key={idx} position={[0, lens.y, 0]}>
          {/* Top Hood Visor */}
          <mesh position={[0, 0.14, -0.31]}>
            <boxGeometry args={[0.34, 0.05, 0.24]} />
            <meshStandardMaterial color="#090D16" roughness={0.7} />
          </mesh>
          <mesh position={[0, 0, -0.23]}>
            <sphereGeometry args={[0.14, 14, 14]} />
            <meshStandardMaterial
              color={lens.active ? lens.onCol : lens.offCol}
              emissive={lens.active ? lens.onCol : '#000000'}
              emissiveIntensity={lens.active ? 2.8 : 0}
              roughness={0.2}
            />
          </mesh>
          {doubleSided && (
            <mesh position={[0, 0, 0.24]}>
              <sphereGeometry args={[0.12, 12, 12]} />
              <meshStandardMaterial
                color={lens.active ? lens.onCol : lens.offCol}
                emissive={lens.active ? lens.onCol : '#000000'}
                emissiveIntensity={lens.active ? 2.2 : 0}
                roughness={0.2}
              />
            </mesh>
          )}
        </group>
      ))}
    </group>
  );
}

/**
 * SignalPole3D - Steel cantilevered Indian ITS signal gantries aligned 1:1 with road stop lines.
 */
export function SignalPole3D({ signals = [], networkMeta = DEFAULT_NETWORK_META, quality = 'high' }) {
  const geom = useMemo(() => computeRoadGeometry(networkMeta), [networkMeta]);
  const { carriagewayHalf, junctionExtent, isLefthand } = geom;

  const getSignal = (dir) => {
    const found = signals.find((s) => s.direction?.toLowerCase() === dir.toLowerCase());
    if (found) return found;
    const isNS = dir === 'North' || dir === 'South';
    return { direction: dir, state: isNS ? 'GREEN' : 'RED', timer_remaining: 30, adaptive_action: 'NOMINAL' };
  };

  const lhd = isLefthand ? 1 : -1;
  const armSign = isLefthand ? -1 : 1; // Inward cantilever direction in local X
  const poleSide = carriagewayHalf + 0.78;
  const armDist = junctionExtent + 0.85;
  const reach = Math.max(4.6, carriagewayHalf * 0.68);
  const castShadow = quality !== 'low';

  const configs = [
    { dir: 'North', short: 'N', pos: [lhd * poleSide, 0, -armDist], rotY: 0 },
    { dir: 'South', short: 'S', pos: [-lhd * poleSide, 0, armDist], rotY: Math.PI },
    { dir: 'West', short: 'W', pos: [-armDist, 0, -lhd * poleSide], rotY: Math.PI / 2 },
    { dir: 'East', short: 'E', pos: [armDist, 0, lhd * poleSide], rotY: -Math.PI / 2 },
  ];

  return (
    <group>
      {configs.map(({ dir, short, pos, rotY }) => {
        const sig = getSignal(dir);
        const state = (sig.state || 'RED').toUpperCase();
        const rem = sig.remaining_time ?? sig.timer_remaining ?? 0;
        const isRed = state === 'RED';
        const isYellow = state === 'YELLOW';
        const isGreen = state === 'GREEN';

        const badgeBg = isYellow
          ? 'bg-[#0A1F44]/95 border-[#F59E0B] text-[#FDE68A]'
          : isGreen
          ? 'bg-[#0A1F44]/95 border-[#00B3A6] text-[#5EEAD4]'
          : 'bg-[#0A1F44]/95 border-[#EF4444] text-[#FCA5A5]';

        return (
          <group key={dir} position={pos} rotation={[0, rotY, 0]}>
            {/* Reinforced Concrete & Steel Base Flanges */}
            <mesh position={[0, 0.25, 0]}>
              <cylinderGeometry args={[0.28, 0.34, 0.5, 10]} />
              <meshStandardMaterial color="#475569" roughness={0.65} />
            </mesh>

            {/* Primary Galvanized Steel Mast Column */}
            <mesh position={[0, 2.85, 0]} castShadow={castShadow}>
              <cylinderGeometry args={[0.14, 0.2, 5.2, 12]} />
              <meshStandardMaterial color="#334155" metalness={0.65} roughness={0.35} />
            </mesh>

            {/* Overhead Cantilevered Mast Arm */}
            <mesh
              position={[armSign * (reach * 0.5), 5.28, 0]}
              rotation={[0, 0, Math.PI / 2]}
              castShadow={castShadow}
            >
              <cylinderGeometry args={[0.09, 0.13, reach, 10]} />
              <meshStandardMaterial color="#334155" metalness={0.65} roughness={0.35} />
            </mesh>

            {/* Diagonal Corner Gusset Brace */}
            <mesh
              position={[armSign * 0.75, 4.78, 0]}
              rotation={[0, 0, armSign * 0.78]}
            >
              <cylinderGeometry args={[0.05, 0.05, 1.6, 8]} />
              <meshStandardMaterial color="#475569" metalness={0.6} roughness={0.4} />
            </mesh>

            {/* Primary Overhead Signal Aspect Head (above middle incoming lanes) */}
            <SignalHeadBox
              position={[armSign * (reach * 0.78), 4.72, 0]}
              isRed={isRed}
              isYellow={isYellow}
              isGreen={isGreen}
              doubleSided
            />

            {/* Secondary Pole-Mounted Curbside Signal Aspect Head (driver eye-level) */}
            <SignalHeadBox
              position={[armSign * 0.36, 2.65, 0]}
              isRed={isRed}
              isYellow={isYellow}
              isGreen={isGreen}
            />

            {/* Arm Direction Plaque */}
            <mesh position={[armSign * (reach * 0.32), 5.28, -0.14]}>
              <boxGeometry args={[1.55, 0.44, 0.08]} />
              <meshStandardMaterial color="#0A1F44" roughness={0.4} />
            </mesh>

            {/* Authoritative Backend-Synced Signal State + Real Countdown */}
            <Html position={[armSign * (reach * 0.78), 6.15, 0]} center distanceFactor={58}>
              <div
                className={`px-2.5 py-0.5 rounded-md border text-[11px] font-mono font-bold whitespace-nowrap shadow-md select-none pointer-events-none flex items-center gap-1.5 ${badgeBg}`}
              >
                <span className="text-[#5BAFF9]">{short}</span>
                <span>•</span>
                <span>{isYellow ? 'YEL' : state}</span>
                <span className="text-white">{rem}s</span>
              </div>
            </Html>
          </group>
        );
      })}
    </group>
  );
}
