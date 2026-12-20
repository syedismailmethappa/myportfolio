import { useEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'

function Sculpture() {
  const crystal = useRef(null)
  const halo = useRef(null)
  const motes = useRef(null)

  const motePositions = useMemo(
    () =>
      Array.from({ length: 18 }, (_, index) => {
        const angle = (index / 18) * Math.PI * 2
        const radius = 1.75 + (index % 3) * 0.2
        return [Math.cos(angle) * radius, ((index % 5) - 2) * 0.32, Math.sin(angle) * radius]
      }),
    [],
  )

  useFrame((state) => {
    const time = state.clock.elapsedTime
    if (crystal.current) {
      crystal.current.rotation.y = time * 0.35
      crystal.current.rotation.x = Math.sin(time * 0.4) * 0.18
    }
    if (halo.current) {
      halo.current.rotation.z = time * 0.18
      halo.current.rotation.x = 1.15
    }
    if (motes.current) {
      motes.current.rotation.y = -time * 0.1
    }
  })

  return (
    <>
      <group ref={crystal}>
        <mesh>
          <icosahedronGeometry args={[1.05, 0]} />
          <meshStandardMaterial
            color="#1a0507"
            emissive="#ef4444"
            emissiveIntensity={0.45}
            metalness={0.78}
            roughness={0.22}
          />
        </mesh>
        <mesh>
          <icosahedronGeometry args={[1.34, 1]} />
          <meshBasicMaterial color="#fb7185" wireframe transparent opacity={0.42} />
        </mesh>
      </group>
      <mesh ref={halo}>
        <torusGeometry args={[1.92, 0.012, 12, 100]} />
        <meshBasicMaterial color="#fecaca" transparent opacity={0.9} />
      </mesh>
      <mesh rotation={[0.5, 0.2, 0.2]}>
        <torusGeometry args={[2.2, 0.008, 12, 100]} />
        <meshBasicMaterial color="#dc2626" transparent opacity={0.75} />
      </mesh>
      <group ref={motes}>
        {motePositions.map((position, index) => (
          <mesh key={position.join('-')} position={position}>
            <sphereGeometry args={[index % 2 === 0 ? 0.035 : 0.02, 8, 8]} />
            <meshBasicMaterial color={index % 2 === 0 ? '#f87171' : '#fee2e2'} />
          </mesh>
        ))}
      </group>
    </>
  )
}

export default function HeroScene() {
  const wrapRef = useRef(null)
  const [active, setActive] = useState(true)

  useEffect(() => {
    const node = wrapRef.current
    if (!node) return undefined
    const observer = new IntersectionObserver(([entry]) => setActive(entry.isIntersecting), {
      threshold: 0.05,
    })
    observer.observe(node)
    return () => observer.disconnect()
  }, [])

  return (
    <div ref={wrapRef} className="h-full w-full" role="img" aria-label="Animated geometric crystal">
      <Canvas
        dpr={[1, 1.5]}
        frameloop={active ? 'always' : 'never'}
        camera={{ position: [0, 0, 4.8], fov: 42 }}
        gl={{ alpha: true, antialias: true, powerPreference: 'default' }}
        style={{ pointerEvents: 'none', width: '100%', height: '100%' }}
        onCreated={({ gl }) => {
          gl.setClearColor(0x000000, 0)
        }}
      >
        <ambientLight intensity={0.85} />
        <pointLight position={[4, 3, 4]} intensity={50} color="#f87171" />
        <pointLight position={[-4, -2, 3]} intensity={36} color="#dc2626" />
        <Sculpture />
      </Canvas>
    </div>
  )
}
