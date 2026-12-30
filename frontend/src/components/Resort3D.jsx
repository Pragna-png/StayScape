import { Canvas } from "@react-three/fiber";
import { OrbitControls, Environment, Float } from "@react-three/drei";

function Villa() {
  return (
    <group>
      {/* Villa main building */}
      <mesh position={[0, 0, 0]}>
        <boxGeometry args={[2.5, 1.2, 1.8]} />
        <meshStandardMaterial color="#d6c4a1" />
      </mesh>

      {/* Villa roof */}
      <mesh position={[0, 0.8, 0]}>
        <coneGeometry args={[1.9, 0.9, 4]} />
        <meshStandardMaterial color="#3b3026" />
      </mesh>

      {/* Infinity pool */}
      <mesh position={[0, -0.8, 1.5]}>
        <boxGeometry args={[3.5, 0.15, 1.4]} />
        <meshStandardMaterial color="#43c6d9" metalness={0.3} roughness={0.15} />
      </mesh>

      {/* Trees */}
      {[-3, 3].map((x) => (
        <group key={x} position={[x, 0, -1]}>
          <mesh position={[0, 0.8, 0]}>
            <cylinderGeometry args={[0.12, 0.2, 1.5, 8]} />
            <meshStandardMaterial color="#60432b" />
          </mesh>
          <mesh position={[0, 1.8, 0]}>
            <coneGeometry args={[1, 2, 8]} />
            <meshStandardMaterial color="#1c5136" />
          </mesh>
        </group>
      ))}
    </group>
  );
}

function Resort3D() {
  return (
    <div style={{ width: "100%", height: "550px" }}>
      <Canvas camera={{ position: [5, 4, 7], fov: 45 }}>
        <ambientLight intensity={1.5} />
        <directionalLight position={[5, 8, 5]} intensity={2} />

        <Environment preset="forest" />

        <Float speed={1} rotationIntensity={0.05} floatIntensity={0.1}>
          <Villa />
        </Float>

        <OrbitControls enableZoom={false} autoRotate autoRotateSpeed={0.5} />
      </Canvas>
    </div>
  );
}

export default Resort3D;