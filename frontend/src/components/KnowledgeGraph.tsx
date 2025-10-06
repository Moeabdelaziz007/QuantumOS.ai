'use client';

import { useState, useEffect, useRef, Suspense } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { Sphere, Line, Html, OrbitControls, Environment, Text } from '@react-three/drei';
import { Mesh, Vector3 } from 'three';
import { Brain, Network, Loader2, MoreVertical, Sparkles } from 'lucide-react';

interface GraphNode {
  id: string;
  content: string;
  metadata: Record<string, any>;
  position: { x: number; y: number; z: number };
  size: number;
  color: string;
  created_at: string;
}

interface GraphEdge {
  from: string;
  to: string;
  strength: number;
}

interface KnowledgeGraphProps {
  identityId: string;
  onNodeClick?: (node: GraphNode) => void;
}

interface ProjectSynthesis {
  node_id: string;
  identity_id: string;
  synthesis_timestamp: string;
  project_summary: string;
  data_sources: string[];
  insights: string[];
  recommendations: string[];
}

interface NodeProps {
  node: GraphNode;
  onHover: (node: GraphNode | null) => void;
  onClick: (node: GraphNode) => void;
  onRightClick: (node: GraphNode, event: React.MouseEvent) => void;
  isHovered: boolean;
}

// مكون قائمة السياق
function ContextMenu({ node, onClose, onSynthesize }: { 
  node: GraphNode; 
  onClose: () => void; 
  onSynthesize: (node: GraphNode) => void;
}) {
  return (
    <div className="absolute top-0 left-0 w-full h-full bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl p-6 max-w-md w-full mx-4">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-800">قائمة السياق</h3>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700"
          >
            ✕
          </button>
        </div>
        
        <div className="mb-4">
          <p className="text-sm text-gray-600 mb-2">العقدة المحددة:</p>
          <p className="font-medium text-gray-800">{node.content}</p>
        </div>
        
        <div className="space-y-3">
          <button
            onClick={() => {
              onSynthesize(node);
              onClose();
            }}
            className="w-full flex items-center gap-3 p-3 bg-purple-50 hover:bg-purple-100 rounded-lg transition-colors"
          >
            <Sparkles className="h-5 w-5 text-purple-600" />
            <div className="text-left">
              <p className="font-medium text-purple-800">توليف تحديث الحالة</p>
              <p className="text-sm text-purple-600">تحليل ذكي للمشروع</p>
            </div>
          </button>
          
          <button
            onClick={onClose}
            className="w-full flex items-center gap-3 p-3 bg-gray-50 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <MoreVertical className="h-5 w-5 text-gray-600" />
            <div className="text-left">
              <p className="font-medium text-gray-800">خيارات أخرى</p>
              <p className="text-sm text-gray-600">قريباً...</p>
            </div>
          </button>
        </div>
      </div>
    </div>
  );
}

// مكون عرض نتائج التوليف
function SynthesisResults({ synthesis, onClose }: { 
  synthesis: ProjectSynthesis; 
  onClose: () => void;
}) {
  return (
    <div className="absolute top-0 left-0 w-full h-full bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl p-6 max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <Sparkles className="h-6 w-6 text-purple-600" />
            <h3 className="text-xl font-semibold text-gray-800">توليف حالة المشروع</h3>
          </div>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700 text-xl"
          >
            ✕
          </button>
        </div>
        
        <div className="space-y-6">
          {/* ملخص المشروع */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h4 className="font-semibold text-gray-800 mb-3">📊 ملخص المشروع</h4>
            <div className="whitespace-pre-wrap text-gray-700 text-sm leading-relaxed">
              {synthesis.project_summary}
            </div>
          </div>
          
          {/* الرؤى */}
          {synthesis.insights.length > 0 && (
            <div className="bg-blue-50 rounded-lg p-4">
              <h4 className="font-semibold text-blue-800 mb-3">💡 الرؤى المستخرجة</h4>
              <ul className="space-y-2">
                {synthesis.insights.map((insight, index) => (
                  <li key={index} className="flex items-start gap-2">
                    <span className="text-blue-600 mt-1">•</span>
                    <span className="text-blue-700 text-sm">{insight}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
          
          {/* التوصيات */}
          {synthesis.recommendations.length > 0 && (
            <div className="bg-green-50 rounded-lg p-4">
              <h4 className="font-semibold text-green-800 mb-3">🎯 التوصيات</h4>
              <ul className="space-y-2">
                {synthesis.recommendations.map((recommendation, index) => (
                  <li key={index} className="flex items-start gap-2">
                    <span className="text-green-600 mt-1">•</span>
                    <span className="text-green-700 text-sm">{recommendation}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
          
          {/* مصادر البيانات */}
          <div className="bg-purple-50 rounded-lg p-4">
            <h4 className="font-semibold text-purple-800 mb-3">📚 مصادر البيانات</h4>
            <div className="flex flex-wrap gap-2">
              {synthesis.data_sources.map((source, index) => (
                <span key={index} className="bg-purple-100 text-purple-700 px-3 py-1 rounded-full text-sm">
                  {source === 'tasks' ? 'المهام' : 
                   source === 'knowledge' ? 'المعرفة' : 
                   source === 'conversations' ? 'المحادثات' : source}
                </span>
              ))}
            </div>
          </div>
          
          {/* معلومات التوليف */}
          <div className="text-xs text-gray-500 text-center">
            تم التوليف في: {new Date(synthesis.synthesis_timestamp).toLocaleString('ar-SA')}
          </div>
        </div>
      </div>
    </div>
  );
}

// مكون العقدة ثلاثية الأبعاد
function GraphNodeComponent({ node, onHover, onClick, onRightClick, isHovered }: NodeProps) {
  const meshRef = useRef<Mesh>(null);
  const [hovered, setHovered] = useState(false);

  useFrame((state) => {
    if (meshRef.current) {
      // دوران بطيء للعقدة
      meshRef.current.rotation.y += 0.01;
      
      // نبض عند التمرير
      if (hovered || isHovered) {
        const scale = 1 + Math.sin(state.clock.elapsedTime * 3) * 0.1;
        meshRef.current.scale.setScalar(scale);
      } else {
        meshRef.current.scale.lerp({ x: 1, y: 1, z: 1 }, 0.1);
      }
    }
  });

  return (
    <group
      position={[node.position.x, node.position.y, node.position.z]}
        onPointerOver={() => {
          setHovered(true);
          onHover(node);
        }}
        onPointerOut={() => {
          setHovered(false);
          onHover(null);
        }}
        onClick={() => onClick(node)}
        onContextMenu={(event) => {
          event.preventDefault();
          onRightClick(node, event);
        }}
    >
      <Sphere ref={meshRef} args={[node.size, 16, 16]}>
        <meshStandardMaterial
          color={node.color}
          transparent
          opacity={hovered || isHovered ? 0.9 : 0.7}
          emissive={node.color}
          emissiveIntensity={hovered || isHovered ? 0.3 : 0.1}
        />
      </Sphere>
      
      {/* عرض المحتوى عند التمرير */}
      {(hovered || isHovered) && (
        <Html
          distanceFactor={10}
          position={[0, node.size + 1, 0]}
          center
        >
          <div className="bg-white/90 backdrop-blur-sm rounded-lg p-3 shadow-lg max-w-xs">
            <div className="text-xs font-medium text-gray-700 mb-1">
              {node.metadata.type === 'user_center' ? 'مركز المعرفة' : 'عقدة معرفة'}
            </div>
            <div className="text-sm text-gray-800 leading-relaxed">
              {node.content.length > 100 
                ? `${node.content.substring(0, 100)}...` 
                : node.content
              }
            </div>
            <div className="text-xs text-gray-500 mt-2">
              {new Date(node.created_at).toLocaleDateString('ar-SA')}
            </div>
          </div>
        </Html>
      )}
    </group>
  );
}

// مكون الوصلة
function GraphEdgeComponent({ edge, nodes }: { edge: GraphEdge; nodes: GraphNode[] }) {
  const fromNode = nodes.find(n => n.id === edge.from);
  const toNode = nodes.find(n => n.id === edge.to);
  
  if (!fromNode || !toNode) return null;
  
  const fromPos = new Vector3(fromNode.position.x, fromNode.position.y, fromNode.position.z);
  const toPos = new Vector3(toNode.position.x, toNode.position.y, toNode.position.z);
  
  return (
    <Line
      points={[fromPos, toPos]}
      color="#6B7280"
      opacity={0.3}
      transparent
      lineWidth={edge.strength * 2}
    />
  );
}

// مكون المشهد الرئيسي
function GraphScene({ nodes, edges, onNodeClick, onNodeRightClick }: {
  nodes: GraphNode[];
  edges: GraphEdge[];
  onNodeClick: (node: GraphNode) => void;
  onNodeRightClick: (node: GraphNode, event: React.MouseEvent) => void;
}) {
  const [hoveredNode, setHoveredNode] = useState<GraphNode | null>(null);
  
  return (
    <>
      {/* الإضاءة */}
      <ambientLight intensity={0.4} />
      <directionalLight position={[10, 10, 5]} intensity={1} />
      <pointLight position={[-10, -10, -5]} intensity={0.5} color="#3B82F6" />
      
      {/* العقد */}
      {nodes.map((node) => (
        <GraphNodeComponent
          key={node.id}
          node={node}
          onHover={setHoveredNode}
          onClick={onNodeClick}
          onRightClick={onNodeRightClick}
          isHovered={hoveredNode?.id === node.id}
        />
      ))}
      
      {/* الوصلات */}
      {edges.map((edge, index) => (
        <GraphEdgeComponent
          key={`${edge.from}-${edge.to}-${index}`}
          edge={edge}
          nodes={nodes}
        />
      ))}
      
      {/* البيئة */}
      <Environment preset="sunset" />
    </>
  );
}

export default function KnowledgeGraph({ identityId, onNodeClick }: KnowledgeGraphProps) {
  const [graphData, setGraphData] = useState<{
    nodes: GraphNode[];
    edges: GraphEdge[];
    total_nodes: number;
  } | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);
  const [showContextMenu, setShowContextMenu] = useState(false);
  const [contextNode, setContextNode] = useState<GraphNode | null>(null);
  const [synthesis, setSynthesis] = useState<ProjectSynthesis | null>(null);
  const [isSynthesizing, setIsSynthesizing] = useState(false);

  // تحميل بيانات الرسم البياني
  const loadGraphData = async () => {
    if (!identityId) return;
    
    setIsLoading(true);
    setError('');
    
    try {
      const response = await fetch(`http://127.0.0.1:8000/v1/knowledge/${identityId}/graph`);
      if (response.ok) {
        const data = await response.json();
        setGraphData(data);
      } else {
        setError('فشل في تحميل الرسم البياني');
      }
    } catch (err) {
      setError('خطأ في الاتصال بالخادم');
    } finally {
      setIsLoading(false);
    }
  };

  // توليف حالة المشروع
  const synthesizeProject = async (node: GraphNode) => {
    if (!identityId) return;
    
    setIsSynthesizing(true);
    setError('');
    
    try {
      const response = await fetch('http://127.0.0.1:8000/v1/synthesis/project', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          node_id: node.id,
          identity_id: identityId
        })
      });
      
      if (response.ok) {
        const data = await response.json();
        setSynthesis(data);
      } else {
        setError('فشل في توليف حالة المشروع');
      }
    } catch (err) {
      setError('خطأ في الاتصال بالخادم');
    } finally {
      setIsSynthesizing(false);
    }
  };

  // معالجة النقر على العقدة
  const handleNodeClick = (node: GraphNode) => {
    setContextNode(node);
    setShowContextMenu(true);
    if (onNodeClick) {
      onNodeClick(node);
    }
  };

  // معالجة النقر بالزر الأيمن
  const handleNodeRightClick = (node: GraphNode, event: React.MouseEvent) => {
    event.preventDefault();
    setContextNode(node);
    setShowContextMenu(true);
  };

  // تحميل البيانات عند تغيير الهوية
  useEffect(() => {
    loadGraphData();
  }, [identityId]);

  // معالج النقر على العقدة (تم نقله إلى الأعلى)

  if (isLoading) {
    return (
      <div className="w-full h-96 bg-gradient-to-br from-blue-50 to-purple-50 rounded-lg flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="h-12 w-12 animate-spin mx-auto mb-4 text-blue-600" />
          <p className="text-gray-600">جاري تحميل الرسم البياني المعرفي...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="w-full h-96 bg-gradient-to-br from-red-50 to-orange-50 rounded-lg flex items-center justify-center">
        <div className="text-center">
          <Network className="h-12 w-12 mx-auto mb-4 text-red-600" />
          <p className="text-red-600 mb-2">{error}</p>
          <button
            onClick={loadGraphData}
            className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors"
          >
            إعادة المحاولة
          </button>
        </div>
      </div>
    );
  }

  if (!graphData) {
    return (
      <div className="w-full h-96 bg-gradient-to-br from-gray-50 to-gray-100 rounded-lg flex items-center justify-center">
        <div className="text-center">
          <Brain className="h-12 w-12 mx-auto mb-4 text-gray-400" />
          <p className="text-gray-500">لا توجد بيانات للرسم البياني</p>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full h-96 bg-gradient-to-br from-blue-50 to-purple-50 rounded-lg overflow-hidden relative">
      <Canvas camera={{ position: [0, 0, 15], fov: 50 }}>
        <Suspense fallback={null}>
          <GraphScene
            nodes={graphData.nodes}
            edges={graphData.edges}
            onNodeClick={handleNodeClick}
            onNodeRightClick={handleNodeRightClick}
          />
          <OrbitControls
            enablePan={true}
            enableZoom={true}
            enableRotate={true}
            autoRotate={false}
            autoRotateSpeed={0.5}
            minDistance={5}
            maxDistance={50}
          />
        </Suspense>
      </Canvas>
      
      {/* معلومات الرسم البياني */}
      <div className="absolute bottom-4 left-4 right-4 bg-white/80 backdrop-blur-sm rounded-lg p-3">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-2">
            <Network className="h-4 w-4 text-blue-600" />
            <span className="text-gray-700">
              {graphData.total_nodes} عقدة معرفية
            </span>
          </div>
          <div className="flex items-center gap-2 text-gray-500">
            <span>انقر على العقدة للتفاصيل</span>
          </div>
        </div>
      </div>
      
      {/* تفاصيل العقدة المحددة */}
      {selectedNode && (
        <div className="absolute top-4 right-4 bg-white/90 backdrop-blur-sm rounded-lg p-4 shadow-lg max-w-sm">
          <div className="flex items-center gap-2 mb-2">
            <div 
              className="w-3 h-3 rounded-full" 
              style={{ backgroundColor: selectedNode.color }}
            />
            <span className="text-sm font-medium text-gray-700">
              {selectedNode.metadata.type === 'user_center' ? 'مركز المعرفة' : 'عقدة معرفة'}
            </span>
          </div>
          <p className="text-sm text-gray-800 leading-relaxed mb-2">
            {selectedNode.content}
          </p>
          <div className="text-xs text-gray-500">
            {new Date(selectedNode.created_at).toLocaleDateString('ar-SA')}
          </div>
          <button
            onClick={() => setSelectedNode(null)}
            className="mt-2 text-xs text-gray-400 hover:text-gray-600"
          >
            إغلاق
          </button>
        </div>
      )}
      
      {/* قائمة السياق */}
      {showContextMenu && contextNode && (
        <ContextMenu
          node={contextNode}
          onClose={() => {
            setShowContextMenu(false);
            setContextNode(null);
          }}
          onSynthesize={synthesizeProject}
        />
      )}
      
      {/* نتائج التوليف */}
      {synthesis && (
        <SynthesisResults
          synthesis={synthesis}
          onClose={() => setSynthesis(null)}
        />
      )}
      
      {/* مؤشر التوليف */}
      {isSynthesizing && (
        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 bg-white/90 backdrop-blur-sm rounded-lg p-4 shadow-lg">
          <div className="flex items-center gap-3">
            <Loader2 className="h-5 w-5 animate-spin text-purple-600" />
            <span className="text-purple-700 font-medium">جاري توليف حالة المشروع...</span>
          </div>
        </div>
      )}
    </div>
  );
}
