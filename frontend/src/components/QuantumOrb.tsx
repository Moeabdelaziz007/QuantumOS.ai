'use client';

import { useRef, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { Sphere, MeshDistortMaterial, OrbitControls, Environment } from '@react-three/drei';
import { Mesh } from 'three';

interface QuantumOrbProps {
  isThinking: boolean;
  hasResponse: boolean;
  messageCount: number;
}

function Orb({ isThinking, hasResponse, messageCount }: QuantumOrbProps) {
  const meshRef = useRef<Mesh>(null);
  const [pulse, setPulse] = useState(0);

  useFrame((state) => {
    if (meshRef.current) {
      // دوران مستمر
      meshRef.current.rotation.y += 0.01;
      meshRef.current.rotation.x += 0.005;

      // نبض عند التفكير
      if (isThinking) {
        const pulseIntensity = Math.sin(state.clock.elapsedTime * 3) * 0.1 + 1;
        meshRef.current.scale.setScalar(pulseIntensity);
        setPulse(pulseIntensity);
      } else {
        // عودة تدريجية للحجم الطبيعي
        meshRef.current.scale.lerp({ x: 1, y: 1, z: 1 }, 0.05);
        setPulse(1);
      }
    }
  });

  // تغيير اللون بناءً على الحالة
  const getColor = () => {
    if (isThinking) return '#3B82F6'; // أزرق عند التفكير
    if (hasResponse) return '#10B981'; // أخضر عند وجود إجابة
    return '#8B5CF6'; // بنفسجي افتراضي
  };

  return (
    <Sphere ref={meshRef} args={[1, 64, 64]}>
      <MeshDistortMaterial
        color={getColor()}
        attach="material"
        distort={0.3}
        speed={2}
        roughness={0.1}
        metalness={0.8}
        transparent
        opacity={0.9}
      />
    </Sphere>
  );
}

export default function QuantumOrb({ isThinking, hasResponse, messageCount }: QuantumOrbProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="w-full h-96 bg-gradient-to-br from-blue-50 to-purple-50 rounded-lg flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full animate-pulse mx-auto mb-4"></div>
          <p className="text-gray-600">جاري تحميل الكون الكمي...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full h-96 bg-gradient-to-br from-blue-50 to-purple-50 rounded-lg overflow-hidden">
      <Canvas camera={{ position: [0, 0, 5], fov: 50 }}>
        <ambientLight intensity={0.5} />
        <directionalLight position={[10, 10, 5]} intensity={1} />
        <pointLight position={[-10, -10, -5]} intensity={0.5} color="#3B82F6" />
        
        <QuantumOrb 
          isThinking={isThinking} 
          hasResponse={hasResponse} 
          messageCount={messageCount} 
        />
        
        <OrbitControls 
          enablePan={false} 
          enableZoom={true} 
          enableRotate={true}
          autoRotate={!isThinking}
          autoRotateSpeed={0.5}
        />
        
        <Environment preset="sunset" />
      </Canvas>
      
      {/* معلومات الحالة */}
      <div className="absolute bottom-4 left-4 right-4 bg-white/80 backdrop-blur-sm rounded-lg p-3">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${
              isThinking ? 'bg-blue-500 animate-pulse' : 
              hasResponse ? 'bg-green-500' : 'bg-purple-500'
            }`}></div>
            <span className="text-gray-700">
              {isThinking ? 'جاري التفكير...' : 
               hasResponse ? 'تمت الإجابة' : 'في انتظار السؤال'}
            </span>
          </div>
          <span className="text-gray-500">
            {messageCount} رسالة
          </span>
        </div>
      </div>
    </div>
  );
}
