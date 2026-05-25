"use client";

import { Float, Stars } from "@react-three/drei";
import { Canvas, useFrame } from "@react-three/fiber";
import { useRef } from "react";
import * as THREE from "three";

function Particles() {
  const group = useRef<THREE.Group>(null);
  useFrame((state) => {
    if (!group.current) return;
    group.current.rotation.y = state.clock.elapsedTime * 0.025;
    group.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.12) * 0.08;
  });

  return (
    <group ref={group}>
      {Array.from({ length: 70 }).map((_, index) => (
        <Float key={index} speed={0.8 + (index % 5) * 0.1} floatIntensity={0.8}>
          <mesh position={[
            ((index * 17) % 31) - 15,
            ((index * 23) % 19) - 8,
            -8 - ((index * 11) % 18)
          ]}>
            <sphereGeometry args={[0.025 + (index % 4) * 0.012, 12, 12]} />
            <meshStandardMaterial color={index % 3 === 0 ? "#35d9f3" : index % 3 === 1 ? "#55e6a5" : "#ff4f91"} emissiveIntensity={0.7} emissive="#35d9f3" />
          </mesh>
        </Float>
      ))}
    </group>
  );
}

export function SpaceBackground() {
  return (
    <div className="space-layer" aria-hidden="true">
      <Canvas camera={{ position: [0, 0, 7], fov: 70 }}>
        <color attach="background" args={["#070914"]} />
        <ambientLight intensity={0.7} />
        <pointLight position={[4, 4, 4]} intensity={2.2} color="#35d9f3" />
        <Stars radius={80} depth={45} count={4500} factor={4} saturation={0.5} fade speed={0.45} />
        <Particles />
      </Canvas>
    </div>
  );
}

