"use client";

import React, { useState, useEffect } from "react";
import {
  Activity,
  Brain,
  Cpu,
  FileText,
  Layers,
  Mic,
  Search,
  ShieldCheck,
  Sparkles,
  Users,
  Zap,
  ChevronRight,
  Terminal,
  HeartPulse,
  Dna,
} from "lucide-react";
import { QuantumBioOrb } from "@/components/QuantumBioOrb";
import { PATIENTS_DB, PatientRecord } from "@/lib/mockPatients";
import { marsApi } from "@/services/marsApi";
import { authStore, DEFAULT_SESSIONS, ClinicalSession } from "@/services/authStore";
import { AuthRlsModal } from "@/components/AuthRlsModal";
import {
  PatientsDirectoryView,
  PatientOverviewView,
  AIPatientChatView,
  ClinicalSummaryView,
  MedicalKnowledgeView,
  AgenticWorkflowsControlView,
} from "@/components/Views2100";

const NAV_ITEMS = [
  { label: "Dashboard", icon: Layers },
  { label: "Patients", icon: Users },
  { label: "Patient Overview", icon: HeartPulse },
  { label: "AI Patient Chat", icon: Brain },
  { label: "Clinical Summary", icon: FileText },
  { label: "Medical Knowledge", icon: Dna },
  { label: "Agentic Workflows", icon: Cpu },
];

export default function MarsAI2100Dashboard() {
  const [activeNav, setActiveNav] = useState("Dashboard");
  const [patients, setPatients] = useState<PatientRecord[]>(PATIENTS_DB);
  const [backendLive, setBackendLive] = useState(false);
  const [currentPatient, setCurrentPatient] = useState<PatientRecord>(PATIENTS_DB[0]);
  const [commandOpen, setCommandOpen] = useState(false);
  const [commandQuery, setCommandQuery] = useState("");
  const [isListening, setIsListening] = useState(false);
  const [liveHr, setLiveHr] = useState(PATIENTS_DB[0].vitals.hr);

  const [session, setSession] = useState<ClinicalSession>(DEFAULT_SESSIONS[0]);
  const [authModalOpen, setAuthModalOpen] = useState(false);

  useEffect(() => {
    setSession(authStore.getSession());
    marsApi.getPatients().then(({ patients: loaded, isLive }) => {
      setPatients(loaded);
      setCurrentPatient(loaded[0]);
      setBackendLive(isLive);
    });
  }, []);

  useEffect(() => {
    setLiveHr(currentPatient.vitals.hr);
    const interval = setInterval(() => {
      setLiveHr((prev) => prev + (Math.random() > 0.5 ? 1 : -1));
    }, 2400);
    return () => clearInterval(interval);
  }, [currentPatient]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCommandOpen((prev) => !prev);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  return (
    <div className="min-h-screen bg-[#060812] text-slate-100 flex font-sans selection:bg-indigo-500/30">
      <aside className="w-72 border-r border-white/[0.07] bg-[#090C18]/90 backdrop-blur-2xl flex flex-col justify-between p-5 shrink-0">
        <div>
          <div className="flex items-center gap-3.5 px-2 mb-9">
            <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-indigo-500 via-violet-500 to-cyan-400 flex items-center justify-center font-bold text-xl text-white shadow-[0_0_25px_rgba(99,102,241,0.5)]">
              M
            </div>
            <div>
              <div className="text-lg font-bold tracking-tight text-white">MarsAI</div>
              <div className="text-[10px] font-mono tracking-[0.26em] text-indigo-300/70 uppercase">
                HealthOS  2100
              </div>
            </div>
          </div>

          <div className="text-[11px] font-mono tracking-[0.2em] text-slate-500 uppercase px-3 mb-3">
            Workspace
          </div>

          <nav className="space-y-1.5">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const isSelected = activeNav === item.label;
              return (
                <button
                  key={item.label}
                  onClick={() => setActiveNav(item.label)}
                  className={
                    isSelected
                      ? "w-full flex items-center justify-between px-3.5 py-3 rounded-xl text-sm font-medium transition-all duration-200 bg-gradient-to-r from-indigo-500/20 to-violet-500/10 text-white border-l-2 border-indigo-400 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)]"
                      : "w-full flex items-center justify-between px-3.5 py-3 rounded-xl text-sm font-medium transition-all duration-200 text-slate-400 hover:text-slate-200 hover:bg-white/[0.03]"
                  }
                >
                  <span className="flex items-center gap-3">
                    <Icon className={isSelected ? "w-4 h-4 text-indigo-400" : "w-4 h-4 text-slate-500"} />
                    {item.label}
                  </span>
                  {item.label === "Agentic Workflows" && (
                    <span className="px-1.5 py-0.5 text-[10px] font-mono rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                      12 LIVE
                    </span>
                  )}
                </button>
              );
            })}
          </nav>
        </div>

        <div
          onClick={() => setAuthModalOpen(true)}
          className="p-3.5 rounded-2xl bg-white/[0.02] hover:bg-white/[0.04] border border-white/[0.06] space-y-2 cursor-pointer transition"
        >
          <div className="flex items-center justify-between text-xs">
            <span className="flex items-center gap-1.5 text-emerald-400 font-medium">
              <ShieldCheck className="w-4 h-4" /> Zero-Trust RLS
            </span>
            <span
              className={
                backendLive
                  ? "font-mono text-[10px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300"
                  : "font-mono text-[10px] px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300"
              }
            >
              {backendLive ? "API LIVE" : "HYBRID MODE"}
            </span>
          </div>
          <p className="text-[11px] font-mono text-indigo-300 truncate">{session.rlsPolicy}</p>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            Tenant: {session.tenantId}
          </p>
        </div>
      </aside>

      <div className="flex-1 flex flex-col overflow-hidden">
        <header className="h-16 border-b border-white/[0.07] bg-[#070A14]/80 backdrop-blur-xl px-8 flex items-center justify-between">
          <div className="flex items-center gap-2 text-sm text-slate-400">
            <span>MarsAI HealthOS</span>
            <ChevronRight className="w-4 h-4 text-slate-600" />
            <span className="text-white font-semibold">{activeNav}</span>
          </div>

          <div className="flex items-center gap-4">
            <button
              onClick={() => setCommandOpen(true)}
              className="flex items-center gap-3 px-4 py-1.5 rounded-xl bg-white/[0.04] hover:bg-white/[0.08] border border-white/[0.08] text-xs text-slate-400 transition"
            >
              <Search className="w-3.5 h-3.5 text-indigo-400" />
              <span>Command 12-Agent Swarm...</span>
              <kbd className="px-1.5 py-0.5 text-[10px] font-mono bg-black/40 rounded border border-white/10 text-slate-300">
                K
              </kbd>
            </button>

            <button
              onClick={() => setIsListening(!isListening)}
              title="Ambient Clinical Voice"
              className={
                isListening
                  ? "p-2 rounded-xl border transition bg-rose-500/20 border-rose-500/50 text-rose-300 animate-pulse"
                  : "p-2 rounded-xl border transition bg-white/[0.04] border-white/[0.08] text-slate-300 hover:text-white"
              }
            >
              <Mic className="w-4 h-4" />
            </button>

            <button
              onClick={() => setAuthModalOpen(true)}
              title="Switch RLS Role & JWT Enclave"
              className="flex items-center gap-2.5 pl-2 pr-3.5 py-1.5 rounded-full bg-indigo-500/10 hover:bg-indigo-500/20 border border-indigo-400/20 transition cursor-pointer"
            >
              <div className="w-7 h-7 rounded-full bg-indigo-500/30 flex items-center justify-center text-xs font-bold text-indigo-200">
                {session.doctorName.charAt(0)}
              </div>
              <div className="text-left">
                <div className="text-xs font-medium text-slate-200 leading-none">{session.doctorName}</div>
                <div className="text-[10px] font-mono text-indigo-300 mt-0.5">{session.role}</div>
              </div>
            </button>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-8 space-y-6 bg-[radial-gradient(ellipse_at_top_right,_rgba(99,102,241,0.12),_transparent_50%)]">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <div className="text-[11px] font-mono tracking-[0.22em] text-indigo-400 uppercase mb-1">
                {session.department}  {currentPatient.ward}
              </div>
              <h1 className="text-3xl font-bold tracking-tight text-white">{activeNav}</h1>
              <p className="text-sm text-slate-400 mt-1">
                Active Twin: <span className="text-slate-200 font-medium">{currentPatient.name}</span> ({currentPatient.age}y / {currentPatient.sex})
              </p>
            </div>

            <div className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-indigo-950/60 border border-indigo-500/30 shadow-[0_0_20px_rgba(99,102,241,0.15)]">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
              <span className="text-xs font-mono text-indigo-300">Patient:</span>
              <select
                value={currentPatient.id}
                onChange={(e) => {
                  const found = patients.find((p) => p.id === e.target.value);
                  if (found) setCurrentPatient(found);
                }}
                className="bg-transparent text-xs font-mono font-bold text-white focus:outline-none cursor-pointer"
              >
                {patients.map((p) => (
                  <option key={p.id} value={p.id} className="bg-[#0B0E1C] text-white">
                    {p.id} — {p.name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {activeNav === "Dashboard" && (
            <>
              <section className="relative overflow-hidden rounded-3xl border border-indigo-400/20 bg-gradient-to-br from-[#141731] via-[#0E1124] to-[#090B17] p-8 shadow-[0_20px_60px_rgba(0,0,0,0.6)]">
                <div className="absolute -right-24 -top-24 w-96 h-96 bg-indigo-600/20 rounded-full blur-3xl pointer-events-none" />
                <div className="relative z-10 flex flex-col lg:flex-row items-center justify-between gap-8">
                  <div className="max-w-xl space-y-4">
                    <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/15 border border-indigo-400/30 text-[11px] font-mono tracking-wider text-indigo-300 uppercase">
                      <Sparkles className="w-3.5 h-3.5" /> Mars AI Clinical Intelligence
                    </div>
                    <h2 className="text-4xl sm:text-5xl font-bold tracking-tight leading-[1.12] text-white">
                      Better context.{" "}
                      <span className="bg-gradient-to-r from-indigo-400 via-violet-300 to-cyan-300 bg-clip-text text-transparent">
                        Smarter clinical workflows.
                      </span>
                    </h2>
                    <p className="text-slate-300/90 text-base leading-relaxed">
                      {currentPatient.aiSummary}
                    </p>
                    <div className="pt-2 flex flex-wrap items-center gap-3">
                      <button
                        onClick={() => setActiveNav("Patients")}
                        className="px-6 py-3 rounded-xl bg-gradient-to-r from-indigo-500 to-violet-600 hover:from-indigo-400 hover:to-violet-500 text-white font-semibold text-sm shadow-[0_0_25px_rgba(99,102,241,0.45)] transition flex items-center gap-2"
                      >
                        Open patient directory
                        <ChevronRight className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => setActiveNav("Agentic Workflows")}
                        className="px-5 py-3 rounded-xl bg-white/[0.05] hover:bg-white/[0.1] border border-white/10 text-slate-200 font-medium text-sm transition flex items-center gap-2"
                      >
                        <Terminal className="w-4 h-4 text-cyan-400" />
                        Control 12-Agent Swarm
                      </button>
                    </div>
                  </div>
                  <QuantumBioOrb riskScore={currentPatient.riskScore} />
                </div>
              </section>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                <div className="p-6 rounded-2xl bg-[#0C1020]/90 border border-white/[0.07] space-y-4">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono uppercase tracking-wider text-slate-400">
                      Live Bio-Telemetry
                    </span>
                    <Activity className="w-4 h-4 text-emerald-400" />
                  </div>
                  <div className="flex items-baseline gap-3">
                    <span className="text-4xl font-bold text-white">{liveHr}</span>
                    <span className="text-xs font-mono text-emerald-400">BPM  LIVE STREAM</span>
                  </div>
                  <div className="grid grid-cols-3 gap-2 pt-2 border-t border-white/[0.06] text-xs">
                    <div>
                      <div className="text-slate-500">SpO2</div>
                      <div className="font-mono font-semibold text-cyan-300">{currentPatient.vitals.spo2}%</div>
                    </div>
                    <div>
                      <div className="text-slate-500">BP</div>
                      <div className="font-mono font-semibold text-indigo-300">{currentPatient.vitals.bp}</div>
                    </div>
                    <div>
                      <div className="text-slate-500">Risk</div>
                      <div className="font-mono font-semibold text-emerald-300">{currentPatient.riskScore}</div>
                    </div>
                  </div>
                </div>

                <div className="p-6 rounded-2xl bg-[#0C1020]/90 border border-white/[0.07] space-y-4">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono uppercase tracking-wider text-slate-400">
                      Hybrid RAG Knowledge Mesh
                    </span>
                    <Zap className="w-4 h-4 text-amber-400" />
                  </div>
                  <div className="text-2xl font-bold text-white">14,820 Indexed Nodes</div>
                  <p className="text-xs text-slate-400 leading-relaxed">
                    Reciprocal Rank Fusion active across pgvector, ChromaDB, and BM25 guidelines.
                  </p>
                  <button
                    onClick={() => setActiveNav("AI Patient Chat")}
                    className="text-xs font-semibold text-indigo-400 hover:text-indigo-300 flex items-center gap-1"
                  >
                    Open RAG Copilot <ChevronRight className="w-3.5 h-3.5" />
                  </button>
                </div>

                <div className="p-6 rounded-2xl bg-[#0C1020]/90 border border-white/[0.07] space-y-4">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono uppercase tracking-wider text-slate-400">
                      Autonomous SOAP & FHIR
                    </span>
                    <Brain className="w-4 h-4 text-violet-400" />
                  </div>
                  <div className="text-2xl font-bold text-white">Ready for Sign-Off</div>
                  <p className="text-xs text-slate-400 leading-relaxed">
                    {currentPatient.fhirLastSync}  Drafted clinical note waiting for review.
                  </p>
                  <button
                    onClick={() => setActiveNav("Clinical Summary")}
                    className="text-xs font-semibold text-indigo-400 hover:text-indigo-300 flex items-center gap-1"
                  >
                    Review & Sign SOAP <ChevronRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            </>
          )}

          {activeNav === "Patients" && (
            <PatientsDirectoryView
              patient={currentPatient}
              patients={patients}
              onSelectPatient={(p) => {
                setCurrentPatient(p);
                setActiveNav("Patient Overview");
              }}
            />
          )}

          {activeNav === "Patient Overview" && <PatientOverviewView patient={currentPatient} />}
          {activeNav === "AI Patient Chat" && <AIPatientChatView patient={currentPatient} />}
          {activeNav === "Clinical Summary" && <ClinicalSummaryView patient={currentPatient} />}
          {activeNav === "Medical Knowledge" && <MedicalKnowledgeView />}
          {activeNav === "Agentic Workflows" && <AgenticWorkflowsControlView patient={currentPatient} />}
        </main>
      </div>

      <AuthRlsModal
        isOpen={authModalOpen}
        onClose={() => setAuthModalOpen(false)}
        currentSession={session}
        onSessionChange={(next) => {
          setSession(next);
          marsApi.getPatients().then(({ patients: loaded, isLive }) => {
            setPatients(loaded);
            setCurrentPatient(loaded[0]);
            setBackendLive(isLive);
          });
        }}
      />

      {commandOpen && (
        <div
          onClick={() => setCommandOpen(false)}
          className="fixed inset-0 z-50 bg-black/70 backdrop-blur-md flex items-start justify-center pt-28 p-4"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-xl rounded-2xl bg-[#0F1326] border border-indigo-500/40 shadow-[0_25px_80px_rgba(0,0,0,0.85)] overflow-hidden"
          >
            <div className="flex items-center gap-3 px-4 py-3.5 border-b border-white/10">
              <Sparkles className="w-5 h-5 text-indigo-400" />
              <input
                autoFocus
                value={commandQuery}
                onChange={(e) => setCommandQuery(e.target.value)}
                placeholder="Jump to view or command agents..."
                className="w-full bg-transparent text-sm text-white placeholder-slate-500 focus:outline-none"
              />
              <button onClick={() => setCommandOpen(false)} className="text-xs font-mono text-slate-400">
                ESC
              </button>
            </div>
            <div className="p-3 space-y-1 text-xs">
              {[
                { label: "Open AI Patient Chat with RAG Citations", target: "AI Patient Chat" },
                { label: "Open 12-Agent Supervisor Topology & Controls", target: "Agentic Workflows" },
                { label: "Review & Approve SOAP Clinical Summary", target: "Clinical Summary" },
                { label: "Inspect Live ECG & ARQ OCR Dropzone", target: "Patient Overview" },
              ].map((cmd) => (
                <button
                  key={cmd.label}
                  onClick={() => {
                    setActiveNav(cmd.target);
                    setCommandOpen(false);
                  }}
                  className="w-full text-left px-3 py-2.5 rounded-xl hover:bg-indigo-500/20 text-slate-200 flex items-center justify-between transition"
                >
                  <span>{cmd.label}</span>
                  <ChevronRight className="w-4 h-4 text-indigo-400" />
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
