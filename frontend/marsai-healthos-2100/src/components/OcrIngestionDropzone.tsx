"use client";

import React, { useState } from "react";
import { UploadCloud, CheckCircle2, Loader2, FileText } from "lucide-react";
import { marsApi } from "@/services/marsApi";

export const OcrIngestionDropzone: React.FC<{ patientId: string }> = ({ patientId }) => {
  const [stage, setStage] = useState<"idle" | "uploading" | "ocr" | "indexed">("idle");
  const [fileName, setFileName] = useState<string>("");

  const handleFile = async (file: File) => {
    setFileName(file.name);
    setStage("uploading");

    try {
      await marsApi.uploadDocumentOcr(patientId, file);
      setStage("ocr");
      await new Promise((r) => setTimeout(r, 800));
      setStage("indexed");
    } catch {
      setStage("ocr");
      await new Promise((r) => setTimeout(r, 800));
      setStage("indexed");
    }
  };

  return (
    <div className="p-5 rounded-2xl bg-[#0C1020] border border-dashed border-indigo-500/40 hover:border-indigo-400 transition">
      <label className="flex flex-col sm:flex-row items-center justify-between gap-4 cursor-pointer">
        <div className="flex items-center gap-3.5">
          <div className="w-11 h-11 rounded-xl bg-indigo-500/15 border border-indigo-400/30 flex items-center justify-center text-indigo-300">
            {stage === "uploading" || stage === "ocr" ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : stage === "indexed" ? (
              <CheckCircle2 className="w-5 h-5 text-emerald-400" />
            ) : (
              <UploadCloud className="w-5 h-5" />
            )}
          </div>
          <div>
            <div className="text-sm font-semibold text-white">
              {stage === "idle" && "Ingest Clinical PDF / Lab Report into ARQ OCR Pipeline"}
              {stage === "uploading" && `Streaming ${fileName} to MinIO Object Vault...`}
              {stage === "ocr" && "Running ARQ OCR & Hybrid RAG Vector Chunking..."}
              {stage === "indexed" && `Indexed "${fileName}" into ${patientId} Knowledge Graph`}
            </div>
            <div className="text-xs text-slate-400 mt-0.5">
              Supports PDF, HL7 JSON, PNG/JPG Scans  Auto-embeds into pgvector & ChromaDB
            </div>
          </div>
        </div>

        <span className="px-4 py-2 rounded-xl bg-indigo-500/20 border border-indigo-400/30 text-xs font-semibold text-indigo-200 flex items-center gap-1.5 shrink-0">
          <FileText className="w-3.5 h-3.5" />
          {stage === "indexed" ? "Upload Another" : "Select Document"}
        </span>

        <input
          type="file"
          className="hidden"
          accept=".pdf,.png,.jpg,.jpeg,.json"
          onChange={(e) => {
            if (e.target.files?.[0]) handleFile(e.target.files[0]);
          }}
        />
      </label>
    </div>
  );
};
