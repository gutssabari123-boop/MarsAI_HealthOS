"use client";

import React, { useState } from "react";
import { ShieldCheck, KeyRound, Lock, CheckCircle2, X } from "lucide-react";
import { ClinicalSession, DEFAULT_SESSIONS, authStore } from "@/services/authStore";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface AuthRlsModalProps {
  isOpen: boolean;
  onClose: () => void;
  currentSession: ClinicalSession;
  onSessionChange: (session: ClinicalSession) => void;
}

export const AuthRlsModal: React.FC<AuthRlsModalProps> = ({
  isOpen,
  onClose,
  currentSession,
  onSessionChange,
}) => {
  const [email, setEmail] = useState("sabari@marsaihealth.io");
  const [password, setPassword] = useState("••••••••••••");
  const [loading, setLoading] = useState(false);

  if (!isOpen) return null;

  const handleBackendLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/v1/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: email, password }),
      });
      if (res.ok) {
        const data = await res.json();
        const nextSession: ClinicalSession = {
          ...currentSession,
          doctorName: data.doctor_name || currentSession.doctorName,
          accessToken: data.access_token || currentSession.accessToken,
          tenantId: data.tenant_id || currentSession.tenantId,
        };
        authStore.setSession(nextSession);
        onSessionChange(nextSession);
      }
    } catch {
      // Keep active local enclave session if auth endpoint path differs
    } finally {
      setLoading(false);
      onClose();
    }
  };

  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-50 bg-black/75 backdrop-blur-md flex items-center justify-center p-4"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-lg rounded-3xl bg-[#0D1122] border border-indigo-500/40 p-6 shadow-[0_25px_80px_rgba(0,0,0,0.85)] space-y-6"
      >
        <div className="flex items-center justify-between border-b border-white/10 pb-4">
          <div className="flex items-center gap-2.5">
            <ShieldCheck className="w-5 h-5 text-emerald-400" />
            <div>
              <h3 className="text-base font-bold text-white">Zero-Trust RLS & Workspace Enclave</h3>
              <p className="text-xs text-slate-400">PostgreSQL Row-Level Security Policy Switcher</p>
            </div>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white">
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Instant Role / RLS Policy Switcher */}
        <div className="space-y-2.5">
          <div className="text-[11px] font-mono uppercase text-slate-400">
            1-Click Clinical Role & Tenant Enclave
          </div>
          {DEFAULT_SESSIONS.map((s) => {
            const active = s.userId === currentSession.userId;
            return (
              <button
                key={s.userId}
                onClick={() => {
                  authStore.setSession(s);
                  onSessionChange(s);
                  onClose();
                }}
                className={`w-full p-3.5 rounded-2xl border text-left transition flex items-center justify-between ${
                  active
                    ? "bg-indigo-500/20 border-indigo-400 text-white"
                    : "bg-white/[0.03] border-white/[0.07] text-slate-300 hover:border-indigo-500/40"
                }`}
              >
                <div>
                  <div className="text-sm font-semibold">{s.doctorName} • {s.role}</div>
                  <div className="text-[11px] font-mono text-indigo-300 mt-0.5">
                    Tenant: {s.tenantId} | Policy: {s.rlsPolicy}
                  </div>
                </div>
                {active && <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />}
              </button>
            );
          })}
        </div>

        {/* FastAPI JWT Login Form */}
        <form onSubmit={handleBackendLogin} className="space-y-3 pt-3 border-t border-white/10">
          <div className="text-[11px] font-mono uppercase text-slate-400 flex items-center gap-1.5">
            <KeyRound className="w-3.5 h-3.5 text-indigo-400" /> Authenticate Against FastAPI JWT
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Clinician Email"
              className="px-3.5 py-2.5 rounded-xl bg-white/[0.04] border border-white/10 text-xs text-white focus:outline-none focus:border-indigo-400"
            />
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Password"
              className="px-3.5 py-2.5 rounded-xl bg-white/[0.04] border border-white/10 text-xs text-white focus:outline-none focus:border-indigo-400"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 rounded-xl bg-gradient-to-r from-indigo-500 to-violet-600 hover:from-indigo-400 hover:to-violet-500 text-xs font-semibold text-white flex items-center justify-center gap-2"
          >
            <Lock className="w-3.5 h-3.5" />
            {loading ? "Authenticating Enclave..." : "Bind Live JWT Token to Session"}
          </button>
        </form>
      </div>
    </div>
  );
};