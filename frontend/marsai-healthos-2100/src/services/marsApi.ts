import { PatientRecord, PATIENTS_DB } from "@/lib/mockPatients";
import { authStore } from "@/services/authStore";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface EnrichedPatientRecord extends PatientRecord {
  dbId?: number;
}

const getAuthHeaders = (isJson = true): Record<string, string> => {
  const session = authStore.getSession();
  const headers: Record<string, string> = {
    Authorization: `Bearer ${session.accessToken}`,
    "X-Tenant-ID": session.tenantId,
    "X-RLS-Policy": session.rlsPolicy,
  };
  if (isJson) {
    headers["Content-Type"] = "application/json";
  }
  return headers;
};

const patientDbIdMap = new Map<string, number>();

function resolveNumericPatientId(patientId: string): number {
  if (patientDbIdMap.has(patientId)) {
    return patientDbIdMap.get(patientId)!;
  }
  const parsed = Number(patientId);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : 1;
}

export interface WorkflowControlPayload {
  patient_id: string;
  swarm_active: boolean;
  autonomy_threshold: number;
  hitl_gate_enforced: boolean;
}

export const marsApi = {
  async getPatients(): Promise<{ patients: EnrichedPatientRecord[]; isLive: boolean }> {
    try {
      const res = await fetch(`${API_BASE}/api/v1/patients/`, {
        headers: getAuthHeaders(),
        cache: "no-store",
      });
      if (!res.ok) throw new Error("Patients endpoint unavailable");
      const data = await res.json();
      const rawList = Array.isArray(data) ? data : data.patients || [];

      if (rawList.length > 0) {
        const mapped: EnrichedPatientRecord[] = rawList.map((p: any) => {
          const displayId = p.patient_code || String(p.id);
          if (typeof p.id === "number") {
            patientDbIdMap.set(displayId, p.id);
          }
          return {
            ...p,
            id: displayId,
            dbId: typeof p.id === "number" ? p.id : 1,
            name: p.name || p.full_name || "Unnamed Patient",
            age: p.age ?? 52,
            sex: p.sex || (p.gender ? p.gender[0].toUpperCase() : "M"),
            riskScore: typeof p.riskScore === "number" ? p.riskScore : 0.12,
            vitals: {
              hr: p.vitals?.hr ?? 72,
              spo2: p.vitals?.spo2 ?? 98,
              bp: p.vitals?.bp ?? "118/76",
              neuroLoad: p.vitals?.neuroLoad ?? "Optimal",
            },
            conditions: Array.isArray(p.conditions) ? p.conditions : [],
            medications: Array.isArray(p.medications) ? p.medications : [],
          };
        });
        return { patients: mapped, isLive: true };
      }

      return { patients: PATIENTS_DB, isLive: false };
    } catch {
      return { patients: PATIENTS_DB, isLive: false };
    }
  },

  async sendPatientChat(patientId: string, message: string) {
    const dbId = resolveNumericPatientId(patientId);
    const res = await fetch(`${API_BASE}/api/v1/patient-chat/${dbId}/ask`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({ question: message }),
    });
    if (!res.ok) throw new Error(`Chat API error: ${res.status}`);
    const data = await res.json();
    return {
      ...data,
      reply: data.answer || data.reply,
    };
  },

  async searchMedicalKnowledge(query: string) {
    const res = await fetch(`${API_BASE}/api/v1/medical-knowledge/ask`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({ question: query, top_k: 6 }),
    });
    if (!res.ok) throw new Error(`Knowledge API error: ${res.status}`);
    const data = await res.json();
    return {
      ...data,
      results: data.sources || data.results || [],
    };
  },

  async signClinicalSummary(patientId: string, soapPayload: Record<string, string>) {
    const dbId = resolveNumericPatientId(patientId);
    const recordCode = `SOAP-${patientId}-${Date.now()}`;
    const res = await fetch(`${API_BASE}/api/v1/clinical-records/`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({
        record_code: recordCode,
        patient_id: dbId,
        doctor_id: 1,
        record_type: "FHIR_SOAP_SUMMARY",
        title: `Signed HL7 FHIR R4 Clinical Summary (${patientId})`,
        subjective: soapPayload.subjective || "",
        objective: soapPayload.objective || "",
        assessment: soapPayload.assessment || "",
        plan: soapPayload.plan || "",
        notes: JSON.stringify(soapPayload),
      }),
    });
    if (!res.ok) throw new Error(`FHIR sign-off error: ${res.status}`);
    return res.json();
  },

  async updateWorkflowControls(payload: WorkflowControlPayload) {
    const dbId = resolveNumericPatientId(payload.patient_id);
    const res = await fetch(`${API_BASE}/api/v1/agentic/workflow`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({
        task_type: "full_workflow",
        patient_id: dbId,
        question: `Swarm active: ${payload.swarm_active}, autonomy: ${payload.autonomy_threshold}, HITL: ${payload.hitl_gate_enforced}`,
      }),
    });
    if (!res.ok) throw new Error(`Workflow control error: ${res.status}`);
    return res.json();
  },

  async uploadDocumentOcr(patientId: string, file: File) {
    const text = await file.text();
    const res = await fetch(`${API_BASE}/api/v1/medical-knowledge/ingest`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({
        document_name: `${patientId}_${file.name}`,
        document_text: text.slice(0, 15000) || `Uploaded clinical document: ${file.name}`,
      }),
    });
    if (!res.ok) throw new Error(`Document ingest error: ${res.status}`);
    return res.json();
  },
};