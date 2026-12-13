import React from 'react';
import { createRoot } from 'react-dom/client';
import { ReactFlow, Background, Controls, MiniMap, useNodesState, useEdgesState, type Node, type Edge } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import './styles.css';
import './utilities.css';
import { makeApp } from './ui.js';
import { layout, statusOf, labels } from './graph-layout.js';
type Topic={id:string;title:string;stage:number;status:string;gap:string;locked:boolean;prerequisites:string[]};
function FlowGraph({topics,onSelect}:{topics:Topic[];onSelect:(id:string)=>void}){
 const points=layout(topics);
 const initialNodes:Node[]=topics.map((t,i)=>({id:t.id,position:{x:points[i].x,y:points[i].y},data:{label:<div className="flow-label"><strong>{t.title}</strong><small>{labels[statusOf(t) as keyof typeof labels]}</small></div>},className:'flow-node '+statusOf(t),style:{width:205}}));
 const initialEdges:Edge[]=topics.flatMap(t=>t.prerequisites.map(p=>({id:p+'-'+t.id,source:p,target:t.id,animated:t.status==='in_progress',type:'smoothstep'})));
 const [nodes,setNodes,onNodesChange]=useNodesState(initialNodes);const [edges,setEdges,onEdgesChange]=useEdgesState(initialEdges);
 React.useEffect(()=>{setNodes(old=>initialNodes.map(n=>({...n,position:old.find(x=>x.id===n.id)?.position||n.position})));setEdges(initialEdges);},[topics]);
 return <div className="graph-area"><ReactFlow nodes={nodes} edges={edges} onNodesChange={onNodesChange} onEdgesChange={onEdgesChange} onNodeClick={(_,n)=>onSelect(n.id)} nodesConnectable={false} elementsSelectable fitView minZoom={0.15} maxZoom={2}><Background gap={22}/><Controls showInteractive={false}/><MiniMap pannable zoomable/></ReactFlow></div>;
}
const App=makeApp(React,FlowGraph,import.meta.env.VITE_API_URL||'http://localhost:8000') as unknown as React.ComponentType;
createRoot(document.getElementById('root')!).render(React.createElement(App));
