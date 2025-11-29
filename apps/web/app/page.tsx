"use client";

import { useEffect, useState, useRef, useMemo } from "react";
import dynamic from "next/dynamic";
import { Search, Network, User, Building2, ArrowRight, Sparkles } from "lucide-react";
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

// Dynamically import ForceGraph to avoid SSR issues
const ForceGraph2D = dynamic(() => import("react-force-graph-2d"), { ssr: false });

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}


import ExplorerPanel from "@/components/ExplorerPanel";


// Graph Physics Configuration
const GRAPH_CONFIG = {
  chargeStrength: -400,    // Repulsion (negative value)
  linkDistance: 120,       // Length of edges
  centerStrength: 0.08,    // Pull to center
  nodeSize: {
    Company: 60,
    Topic: 8,
    Person: 8,
    Default: 5
  },
  zoom: {
    focus: 4,
    focusDuration: 2000,
    fitDuration: 1000
  }
};

export default function Home() {
  const [graphData, setGraphData] = useState({ nodes: [], links: [] });
  const [visibleGroups, setVisibleGroups] = useState<Record<string, boolean>>({
    Company: true,
    Topic: true,
    Person: true,
  });
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const graphRef = useRef<any>(null);

  // Fetch graph data from API
  useEffect(() => {
    fetch("http://localhost:8000/graph/explore")
      .then((res) => res.json())
      .then((data) => {
        setGraphData(data);
      })
      .catch((err) => console.error("Failed to fetch graph data:", err));
  }, []);

  // Filter Data based on visibility
  const filteredData = useMemo(() => {
    const nodes = graphData.nodes.filter((n: any) => visibleGroups[n.group]);
    const nodeIds = new Set(nodes.map((n: any) => n.id));
    const links = graphData.links.filter(
      (l: any) => nodeIds.has(l.source.id || l.source) && nodeIds.has(l.target.id || l.target)
    );
    return { nodes, links };
  }, [graphData, visibleGroups]);

  // Tune Graph Physics
  useEffect(() => {
    if (graphRef.current) {
      graphRef.current.d3Force('charge').strength(GRAPH_CONFIG.chargeStrength);
      graphRef.current.d3Force('link').distance(GRAPH_CONFIG.linkDistance);
      graphRef.current.d3Force('center').strength(GRAPH_CONFIG.centerStrength);
    }
  }, [graphData]);

  const toggleGroup = (group: string) => {
    setVisibleGroups(prev => ({ ...prev, [group]: !prev[group] }));
  };

  const handleNodeClick = (node: any) => {
    setSelectedNode(node);
    // Optional: Center graph on node
    if (graphRef.current) {
      graphRef.current.centerAt(node.x, node.y, 1000);
      graphRef.current.zoom(GRAPH_CONFIG.zoom.focus, GRAPH_CONFIG.zoom.focusDuration);
    }
  };

  const handleGraphAction = (action: any) => {
    if (action.type === "FILTER") {
      // Example: { type: "FILTER", group: "Person", show: true/false }
      // For now, let's assume it sets visibility
      if (action.group && action.show !== undefined) {
        setVisibleGroups(prev => ({ ...prev, [action.group]: action.show }));
      }
    } else if (action.type === "FOCUS") {
      // Example: { type: "FOCUS", node_id: "..." }
      const node = graphData.nodes.find((n: any) => n.id === action.node_id) as any;
      if (node && graphRef.current) {
        graphRef.current.centerAt(node.x, node.y, 1000);
        graphRef.current.zoom(GRAPH_CONFIG.zoom.focus, GRAPH_CONFIG.zoom.focusDuration);
        setSelectedNode(node);
      }
    } else if (action.type === "RESET") {
      graphRef.current.zoomToFit(GRAPH_CONFIG.zoom.fitDuration);
    }
  };

  return (
    <div className="h-screen w-screen bg-[#f7f9fc] text-slate-900 font-sans overflow-hidden flex flex-col">
      {/* Minimal Navbar */}
      <nav className="h-14 bg-white/80 backdrop-blur border-b border-slate-200/60 flex items-center justify-between px-6 z-30 shrink-0">
        <div className="flex items-center gap-2 font-bold text-lg tracking-tight text-slate-900">
          <div className="w-7 h-7 bg-indigo-600 rounded-lg flex items-center justify-center text-white">
            <Network size={16} />
          </div>
          GraphIR
        </div>
        {/* No more separate Copilot button */}
      </nav>

      {/* Main Content Area */}
      <div className="flex-1 relative">

        {/* Hero Text Overlay */}
        <div className="absolute top-8 left-8 z-10 max-w-md pointer-events-none select-none opacity-90">
          <h1 className="text-4xl font-extrabold tracking-tight text-slate-900 leading-[1.1] mb-4">
            Map the future of <br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-600 to-violet-600">
              Strategic Intelligence
            </span>
          </h1>
          <p className="text-sm text-slate-600 leading-relaxed max-w-xs">
            Discover hidden relationships between companies, executives, and emerging topics.
          </p>
        </div>

        {/* Full Screen Graph */}
        <div className="absolute inset-0 z-0">
          <ForceGraph2D
            ref={graphRef}
            graphData={filteredData}
            nodeLabel="name"
            nodeColor={(node) =>
              node.group === 'Company' ? '#4f46e5' :
                node.group === 'Topic' ? '#8b5cf6' : '#ec4899'
            }
            // Dynamic Node Size
            nodeVal={(node) => {
              if (node.group === 'Company') return GRAPH_CONFIG.nodeSize.Company;
              if (node.group === 'Topic') return GRAPH_CONFIG.nodeSize.Topic;
              if (node.group === 'Person') return GRAPH_CONFIG.nodeSize.Person;
              return GRAPH_CONFIG.nodeSize.Default;
            }}
            nodeRelSize={1} // Use nodeVal for sizing
            linkColor={() => "#cbd5e1"}
            linkWidth={1.5}
            backgroundColor="#ffffff"
            onNodeClick={handleNodeClick}
            cooldownTicks={100}
            onEngineStop={() => graphRef.current.zoomToFit(400, 50)}
          />
        </div>

        {/* Integrated Explorer Panel */}
        <ExplorerPanel
          selectedNode={selectedNode}
          onCloseNode={() => setSelectedNode(null)}
          graphData={graphData}
          visibleGroups={visibleGroups}
          toggleGroup={toggleGroup}
          onGraphAction={handleGraphAction}
        />
      </div>
    </div>
  );
}
