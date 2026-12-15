import React, { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';

const LIGHTING_PRESETS = {
  clear: {
    skyColor: '#B8DCF8',
    fogColor: '#D6EBFC',
    fogNear: 95,
    fogFar: 230,
    ambientIntensity: 0.55,
    hemiSky: '#DBEAFE',
    hemiGround: '#8E8375',
    hemiIntensity: 0.95,
    sunColor: '#FFF7E8',
    sunIntensity: 1.75,
    sunPos: [52, 74, 38],
    fillColor: '#BAE6FD',
    fillIntensity: 0.4,
    fillPos: [-42, 34, -32],
  },
  day: null, // alias -> clear
  evening: {
    skyColor: '#E69F73',
    fogColor: '#F3B891',
    fogNear: 85,
    fogFar: 210,
    ambientIntensity: 0.42,
    hemiSky: '#FDE68A',
    hemiGround: '#5B4E5C',
    hemiIntensity: 0.72,
    sunColor: '#FB923C',
    sunIntensity: 1.45,
    sunPos: [68, 22, 42],
    fillColor: '#A78BFA',
    fillIntensity: 0.32,
    fillPos: [-45, 25, -35],
  },
  rain: {
    skyColor: '#5B6F84',
    fogColor: '#697D92',
    fogNear: 55,
    fogFar: 175,
    ambientIntensity: 0.55,
    hemiSky: '#94A3B8',
    hemiGround: '#475569',
    hemiIntensity: 0.85,
    sunColor: '#E2E8F0',
    sunIntensity: 0.8,
    sunPos: [30, 58, 24],
    fillColor: '#93C5FD',
    fillIntensity: 0.35,
    fillPos: [-30, 28, -25],
  },
  fog: {
    skyColor: '#B6C3D0',
    fogColor: '#C5D1DC',
    fogNear: 28,
    fogFar: 120,
    ambientIntensity: 0.65,
    hemiSky: '#E2E8F0',
    hemiGround: '#7C8590',
    hemiIntensity: 0.85,
    sunColor: '#F8FAFC',
    sunIntensity: 0.75,
    sunPos: [32, 52, 26],
    fillColor: '#CBD5E1',
    fillIntensity: 0.35,
    fillPos: [-32, 26, -24],
  },
  night: {
    skyColor: '#0A1324',
    fogColor: '#0E1A30',
    fogNear: 68,
    fogFar: 195,
    ambientIntensity: 0.32,
    hemiSky: '#3B5998',
    hemiGround: '#1E293B',
    hemiIntensity: 0.58,
    sunColor: '#93C5FD',
    sunIntensity: 0.55,
    sunPos: [-36, 56, -28],
    fillColor: '#F59E0B',
    fillIntensity: 0.25,
    fillPos: [28, 20, 28],
  },
};

export function WeatherEffects3D({ weather = 'clear', activeScenario = 'normal', quality = 'high' }) {
  const effectiveWeather = activeScenario === 'weather_hazard' ? 'rain' : weather;
  const preset = LIGHTING_PRESETS[effectiveWeather] || LIGHTING_PRESETS.clear;
  const isRain = effectiveWeather === 'rain';
  const isFog = effectiveWeather === 'fog';
  const isNight = effectiveWeather === 'night';

  const rainRef = useRef();
  const dropCount = quality === 'low' ? 180 : quality === 'medium' ? 380 : 620;
  const shadowSize = quality === 'low' ? 512 : quality === 'medium' ? 1024 : 2048;

  const rainData = useMemo(() => {
    const arr = new Float32Array(dropCount * 6); // line segment pairs for streak rendering
    for (let i = 0; i < dropCount; i++) {
      const x = (Math.random() - 0.5) * 110;
      const y = Math.random() * 34 + 1;
      const z = (Math.random() - 0.5) * 110;
      arr[i * 6 + 0] = x;
      arr[i * 6 + 1] = y;
      arr[i * 6 + 2] = z;
      arr[i * 6 + 3] = x - 0.14;
      arr[i * 6 + 4] = y - 1.15;
      arr[i * 6 + 5] = z;
    }
    return arr;
  }, [dropCount]);

  useFrame((_, delta) => {
    if (!isRain || !rainRef.current) return;
    const posAttr = rainRef.current.geometry.attributes.position;
    const fall = Math.min(delta, 0.05) * 38;
    const wind = fall * 0.11;
    for (let i = 0; i < dropCount; i++) {
      let x0 = posAttr.getX(i * 2) - wind;
      let y0 = posAttr.getY(i * 2) - fall;
      const z0 = posAttr.getZ(i * 2);
      if (y0 < 0) {
        y0 = 34;
        x0 = (Math.random() - 0.5) * 110;
      }
      posAttr.setXYZ(i * 2, x0, y0, z0);
      posAttr.setXYZ(i * 2 + 1, x0 - 0.14, y0 - 1.15, z0);
    }
    posAttr.needsUpdate = true;
  });

  return (
    <>
      <color attach="background" args={[preset.skyColor]} />
      {isFog ? (
        <fogExp2 attach="fog" args={[preset.fogColor, 0.015]} />
      ) : (
        <fog attach="fog" args={[preset.fogColor, preset.fogNear, preset.fogFar]} />
      )}

      <ambientLight intensity={preset.ambientIntensity} />
      <hemisphereLight args={[preset.hemiSky, preset.hemiGround, preset.hemiIntensity]} />

      <directionalLight
        position={preset.sunPos}
        color={preset.sunColor}
        intensity={preset.sunIntensity}
        castShadow={quality !== 'low'}
        shadow-mapSize-width={shadowSize}
        shadow-mapSize-height={shadowSize}
        shadow-bias={-0.0004}
        shadow-camera-near={5}
        shadow-camera-far={185}
        shadow-camera-left={-68}
        shadow-camera-right={68}
        shadow-camera-top={68}
        shadow-camera-bottom={-68}
      />

      <directionalLight
        position={preset.fillPos}
        color={preset.fillColor}
        intensity={preset.fillIntensity}
      />

      {/* Warm sodium/LED ambient street pools at night */}
      {isNight && (
        <pointLight position={[0, 14, 0]} color="#FDE68A" intensity={1.8} distance={72} decay={1.6} />
      )}

      {isRain && (
        <lineSegments ref={rainRef}>
          <bufferGeometry>
            <bufferAttribute
              attach="attributes-position"
              count={dropCount * 2}
              array={rainData}
              itemSize={3}
            />
          </bufferGeometry>
          <lineBasicMaterial
            color={new THREE.Color('#BAE6FD')}
            transparent
            opacity={0.48}
            depthWrite={false}
          />
        </lineSegments>
      )}
    </>
  );
}
