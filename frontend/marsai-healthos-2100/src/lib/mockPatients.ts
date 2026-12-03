export interface PatientRecord {
  id: string;
  name: string;
  age: number;
  sex: string;
  ward: string;
  riskScore: number;
  vitals: {
    hr: number;
    spo2: number;
    bp: string;
    neuroLoad: string;
  };
  conditions: string[];
  medications: string[];
  fhirLastSync: string;
  aiSummary: string;
}

export const PATIENTS_DB: PatientRecord[] = [
  {
    id: "PAT-DEMO-001",
    name: "Aarav Menon",
    age: 54,
    sex: "M",
    ward: "Cardio-Neuro Telemetry • Bay 04",
    riskScore: 0.12,
    vitals: { hr: 72, spo2: 99, bp: "118/76", neuroLoad: "Optimal" },
    conditions: ["Post-Ablation Atrial Rhythm Monitoring", "Mild Essential Hypertension"],
    medications: ["Apixaban 5mg BID", "Telmisartan 40mg OD"],
    fhirLastSync: "12s ago • HL7 FHIR R4",
    aiSummary:
      "Sinus rhythm stable over 72h. Hybrid RAG cross-check confirms zero anticoagulation interaction with current renal clearance (eGFR 84 mL/min).",
  },
  {
    id: "PAT-DEMO-002",
    name: "Meera Krishnan",
    age: 41,
    sex: "F",
    ward: "Precision Oncology & Genomics • Suite 11",
    riskScore: 0.34,
    vitals: { hr: 81, spo2: 98, bp: "112/70", neuroLoad: "Moderate" },
    conditions: ["BRCA1-Positive Targeted Immunotherapy", "Grade 1 Fatigue"],
    medications: ["Olaparib 300mg BID", "Ondansetron 4mg PRN"],
    fhirLastSync: "4s ago • HL7 FHIR R4",
    aiSummary:
      "ctDNA liquid biopsy trend shows 68% drop in variant allele frequency. Recommend continuing Cycle 4 protocol; WBC count trending stable.",
  },
  {
    id: "PAT-DEMO-003",
    name: "Rohan Deshmukh",
    age: 67,
    sex: "M",
    ward: "Metabolic & Renal ICU • Pod 02",
    riskScore: 0.68,
    vitals: { hr: 94, spo2: 95, bp: "138/86", neuroLoad: "Elevated" },
    conditions: ["Type 2 Diabetes Mellitus", "CKD Stage 3b"],
    medications: ["Empagliflozin 10mg OD", "Insulin Glargine 18U"],
    fhirLastSync: "Just now • HL7 FHIR R4",
    aiSummary:
      "Early nocturnal glycemic dip detected by continuous bio-sensor. Supervisor Agent drafted 2U basal insulin titration for physician sign-off.",
  },
];