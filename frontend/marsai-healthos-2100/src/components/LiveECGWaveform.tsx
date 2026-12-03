"use client";

import React, { useEffect, useRef } from "react";

interface LiveECGWaveformProps {
  heartRate: number;
  riskScore: number;
}

export const LiveECGWaveform: React.FC<LiveECGWaveformProps> = ({ heartRate, riskScore }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let animId: number;
    let x = 0;
    const width = canvas.width;
    const height = canvas.height;
    const midY = height / 2;

    const drawGrid = () => {
      ctx.fillStyle = "#070A14";
      ctx.fillRect(0, 0, width, height);
      ctx.strokeStyle = "rgba(99, 102, 241, 0.08)";
      ctx.lineWidth = 1;
      for (let gx = 0; gx < width; gx += 20) {
        ctx.beginPath();
        ctx.moveTo(gx, 0);
        ctx.lineTo(gx, height);
        ctx.stroke();
      }
      for (let gy = 0; gy < height; gy += 20) {
        ctx.beginPath();
        ctx.moveTo(0, gy);
        ctx.lineTo(width, gy);
        ctx.stroke();
      }
    };

    drawGrid();

    let prevY = midY;
    const isHighRisk = riskScore > 0.5;
    const strokeColor = isHighRisk ? "#fb7185" : "#34d399";

    const getEcgY = (phase: number) => {
      const p = phase % 120;
      if (p > 15 && p < 25) return midY - Math.sin(((p - 15) / 10) * Math.PI) * 8;
      if (p >= 32 && p < 36) return midY + 10;
      if (p >= 36 && p < 42) return midY - 46;
      if (p >= 42 && p < 47) return midY + 16;
      if (p > 62 && p < 82) return midY - Math.sin(((p - 62) / 20) * Math.PI) * 14;
      return midY + (Math.random() - 0.5) * 1.5;
    };

    const step = () => {
      const speed = Math.max(1.8, heartRate / 36);
      const nextX = x + speed;
      const nextY = getEcgY(nextX);

      ctx.fillStyle = "#070A14";
      ctx.fillRect(nextX, 0, 18, height);

      ctx.strokeStyle = "rgba(99, 102, 241, 0.08)";
      ctx.lineWidth = 1;
      for (let gy = 0; gy < height; gy += 20) {
        ctx.beginPath();
        ctx.moveTo(nextX, gy);
        ctx.lineTo(nextX + 18, gy);
        ctx.stroke();
      }

      ctx.strokeStyle = strokeColor;
      ctx.lineWidth = 2;
      ctx.shadowBlur = 8;
      ctx.shadowColor = strokeColor;
      ctx.beginPath();
      ctx.moveTo(x, prevY);
      ctx.lineTo(nextX, nextY);
      ctx.stroke();
      ctx.shadowBlur = 0;

      x = nextX >= width ? 0 : nextX;
      prevY = x === 0 ? midY : nextY;

      animId = requestAnimationFrame(step);
    };

    animId = requestAnimationFrame(step);
    return () => cancelAnimationFrame(animId);
  }, [heartRate, riskScore]);

  return (
    <div className="rounded-2xl bg-[#070A14] border border-white/[0.08] p-4 space-y-2">
      <div className="flex items-center justify-between text-[11px] font-mono">
        <span className="text-slate-400">LEAD II • REAL-TIME TELEMETRY STREAM</span>
        <span className={riskScore > 0.5 ? "text-rose-400" : "text-emerald-400"}>
          {heartRate} BPM • {riskScore > 0.5 ? "ARRHYTHMIA WATCH" : "NORMAL SINUS"}
        </span>
      </div>
      <canvas ref={canvasRef} width={640} height={130} className="w-full h-32 rounded-xl" />
    </div>
  );
};