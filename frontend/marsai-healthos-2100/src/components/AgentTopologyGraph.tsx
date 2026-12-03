"use client";

import React, { useState } from "react";
import { Cpu, ShieldCheck } from "lucide-react";

interface GraphNode {
  id: string;
  label: string;
  sub: string;
  x: number;
  y: number;
  tier: "core" | "retrieval" | "clinical" | "guardrail";
  latency: string;
  tokens: string;
}

const NODES: GraphNode[] = [
  { id: "AG-01", label: "Supervisor Router", sub: "LangGraph StateGraph", x: 380, y: 55, tier: "core", latency: "11ms", tokens: "420/s" },
  { id: "AG-02", label: "ARQ OCR Ingestor", sub: "MinIO + VLM OCR", x: 110, y: 165, tier: "retrieval", latency: "34ms", tokens: "1.1k/s" },
  { id: "AG-03", label: "Hybrid RAG RRF", sub: "pgvector + Chroma + BM25", x: 290, y: 165, tier: "retrieval", latency: "22ms", tokens: "890/s" },
  { id: "AG-04", label: "HL7 FHIR R4 Sync", sub: "EHR Longitudinal Store", x: 470, y: 165, tier: "retrieval", latency: "16ms", tokens: "640/s" },
  { id: "AG-05", label: "Bio-Telemetry Stream", sub: "Live Vitals & Risk", x: 650, y: 165, tier: "retrieval", latency: "9ms", tokens: "510/s" },
  { id: "AG-06", label: "Differential Engine", sub: "Multi-Modal Reasoner", x: 160, y: 285, tier: "clinical", latency: "48ms", tokens: "1.4k/s" },
  { id: "AG-07", label: "Pharmacogenomics", sub: "CYP450 & DDI Checker", x: 380, y: 285, tier: "clinical", latency: "29ms", tokens: "780/s" },
  { id: "AG-08", label: "SOAP Synthesizer", sub: "Clinical Note Drafter", x: 600, y: 285, tier: "clinical", latency: "31ms", tokens: "950/s" },
  { id: "AG-09", label: "RLS & HITL Gate", sub: "Zero-Trust Guardrail", x: 380, y: 395, tier: "guardrail", latency: "7ms", tokens: "310/s" },
];

const EDGES: [string, string][] = [
  ["AG-01", "AG-02"],
  ["AG-01", "AG-03"],
  ["AG-01", "AG-04"],
  ["AG-01", "AG-05"],
  ["AG-02", "AG-06"],
  ["AG-03", "AG-06"],
  ["AG-03", "AG-07"],
  ["AG-04", "AG-07"],
  ["AG-04", "AG-08"],
  ["AG-05", "AG-08"],
  ["AG-06", "AG-09"],
  ["AG-07", "AG-09"],
  ["AG-08", "AG-09"],
];

export const AgentTopologyGraph: React.FC<{ swarmRunning: boolean; patientId: string }> = ({
  swarmRunning,
  patientId,
}) => {
  const [selectedNode, setSelectedNode] = useState<GraphNode>(NODES[0]);

  const getNodeById = (id: string) => NODES.find((n) => n.id === id)!;

  return (
    <div className="grid grid-cols-1 xl:grid-cols-4 gap-5">
      <div className="xl:col-span-3 rounded-2xl bg-[#070A14] border border-white/[0.08] p-4 relative overflow-hidden">
        <div className="flex items-center justify-between mb-2 px-2">
          <span className="text-xs font-mono uppercase tracking-wider text-indigo-300 flex items-center gap-2">
            <Cpu className="w-4 h-4 text-indigo-400" />
            LangGraph Multi-Agent Execution Topology • {patientId}
          </span>
          <span className="text-[11px] font-mono text-slate-400">Click any node to inspect state</span>
        </div>

        <svg viewBox="0 0 760 450" className="w-full h-[380px] select-none">
          <defs>
            <linearGradient id="edgeGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#6366f1" stopOpacity="0.55" />
              <stop offset="100%" stopColor="#22d3ee" stopOpacity="0.55" />
            </linearGradient>
          </defs>

          {EDGES.map(([fromId, toId], i) => {
            const from = getNodeById(fromId);
            const to = getNodeById(toId);
            const pathD = `M ${from.x} ${from.y} C ${from.x} ${(from.y + to.y) / 2}, ${to.x} ${
              (from.y + to.y) / 2
            }, ${to.x} ${to.y}`;

            return (
              <g key={`${fromId}-${toId}`}>
                <path d={pathD} fill="none" stroke="url(#edgeGrad)" strokeWidth="1.8" />
                {swarmRunning && (
                  <circle r="3.5" fill="#38bdf8">
                    <animateMotion
                      dur={`${1.6 + (i % 4) * 0.35}s`}
                      repeatCount="indefinite"
                      path={pathD}
                    />
                  </circle>
                )}
              </g>
            );
          })}

          {NODES.map((node) => {
            const isSelected = selectedNode.id === node.id;
            const borderStroke =
              node.tier === "core"
                ? "#818cf8"
                : node.tier === "guardrail"
                ? "#34d399"
                : node.tier === "clinical"
                ? "#c084fc"
                : "#38bdf8";

            return (
              <g
                key={node.id}
                transform={`translate(${node.x - 74}, ${node.y - 24})`}
                onClick={() => setSelectedNode(node)}
                className="cursor-pointer"
              >
                <rect
                  width="148"
                  height="48"
                  rx="12"
                  fill={isSelected ? "#171D3B" : "#0D1224"}
                  stroke={isSelected ? "#ffffff" : borderStroke}
                  strokeWidth={isSelected ? "2" : "1.2"}
                />
                <text
                  x="12"
                  y="20"
                  fill="#f8fafc"
                  fontSize="11"
                  fontWeight="600"
                  fontFamily="sans-serif"
                >
                  {node.label}
                </text>
                <text x="12" y="36" fill="#94a3b8" fontSize="9" fontFamily="monospace">
                  {node.id} • {node.latency}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      <div className="rounded-2xl bg-[#0C1020] border border-white/[0.08] p-5 flex flex-col justify-between space-y-4">
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="px-2.5 py-0.5 rounded bg-indigo-500/20 border border-indigo-400/30 text-xs font-mono text-indigo-300">
              {selectedNode.id}
            </span>
            <span className="text-xs font-mono text-emerald-400">
              {swarmRunning ? "ACTIVE" : "PAUSED"}
            </span>
          </div>

          <div>
            <h4 className="text-base font-bold text-white">{selectedNode.label}</h4>
            <p className="text-xs text-slate-400">{selectedNode.sub}</p>
          </div>

          <div className="grid grid-cols-2 gap-2.5 pt-2">
            <div className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
              <div className="text-[10px] font-mono text-slate-500">LATENCY</div>
              <div className="text-sm font-bold text-cyan-300 mt-0.5">{selectedNode.latency}</div>
            </div>
            <div className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
              <div className="text-[10px] font-mono text-slate-500">THROUGHPUT</div>
              <div className="text-sm font-bold text-indigo-300 mt-0.5">{selectedNode.tokens}</div>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-black/40 border border-white/[0.06] text-[11px] font-mono text-slate-300 space-y-1">
            <div className="text-slate-500">// Latest Checkpoint State</div>
            <div>patient_id: "{patientId}"</div>
            <div>rls_enforced: true</div>
            <div>tier: "{selectedNode.tier}"</div>
          </div>
        </div>

        <div className="text-[11px] text-slate-400 flex items-center gap-2 pt-2 border-t border-white/[0.06]">
          <ShieldCheck className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>PostgreSQL checkpointer verified</span>
        </div>
      </div>
    </div>
  );
};