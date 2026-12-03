export interface ClinicalSession {
  userId: string;
  doctorName: string;
  role: "Attending Physician" | "Chief Surgeon" | "Clinical Auditor";
  tenantId: string;
  department: string;
  accessToken: string;
  rlsPolicy: string;
}

const STORAGE_KEY = "marsai_healthos_session_v1";

export const DEFAULT_SESSIONS: ClinicalSession[] = [
  {
    userId: "DOC-001",
    doctorName: "Dr. Sabari Prakash",
    role: "Attending Physician",
    tenantId: "tenant-cardio-neuro-01",
    department: "Cardio-Neuro & AI Diagnostics",
    accessToken: "demo-jwt-attending-001",
    rlsPolicy: "rls_attending_full_read_write",
  },
  {
    userId: "DOC-002",
    doctorName: "Dr. Ananya Rao",
    role: "Chief Surgeon",
    tenantId: "tenant-oncology-02",
    department: "Precision Oncology & Genomics",
    accessToken: "demo-jwt-surgeon-002",
    rlsPolicy: "rls_surgical_enclave_access",
  },
  {
    userId: "AUD-009",
    doctorName: "Compliance Officer",
    role: "Clinical Auditor",
    tenantId: "tenant-audit-readonly",
    department: "HIPAA / HL7 FHIR Governance",
    accessToken: "demo-jwt-auditor-009",
    rlsPolicy: "rls_deidentified_readonly",
  },
];

export const authStore = {
  getSession(): ClinicalSession {
    if (typeof window === "undefined") return DEFAULT_SESSIONS[0];
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) return JSON.parse(raw);
    } catch {
      // Fallback to default session
    }
    return DEFAULT_SESSIONS[0];
  },

  setSession(session: ClinicalSession) {
    if (typeof window === "undefined") return;
    localStorage.setItem(STORAGE_KEY, JSON.stringify(session));
  },
};
