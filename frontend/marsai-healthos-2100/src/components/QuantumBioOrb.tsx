"use client";

import React, { useEffect, useRef } from "react";

interface QuantumBioOrbProps {
  riskScore?: number;
}

export const QuantumBioOrb: React.FC<QuantumBioOrbProps> = ({ riskScore = 0.12 }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const pointerRef = useRef({ x: 0, y: 0, active: false });

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let animationFrameId: number;
    let t = 0;

    const particles = Array.from({ length: 110 }, (_, i) => ({
      angle: (i / 110) * Math.PI * 2,
      radius: 42 + (i % 6) * 11,
      speed: 0.007 + (i % 4) * 0.003,
      size: 1.4 + (i % 3) * 0.8,
      zOffset: i * 0.28,
    }));

    const render = () => {
      t += 0.022;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const cx = canvas.width / 2;
      const cy = canvas.height / 2;

      const isElevated = riskScore > 0.5;
      const primaryGlow = isElevated ? "rgba(244, 63, 94, 0.45)" : "rgba(139, 92, 246, 0.55)";
      const secondaryGlow = isElevated ? "rgba(251, 146, 60, 0.2)" : "rgba(56, 189, 248, 0.22)";

      const grad = ctx.createRadialGradient(cx, cy, 10, cx, cy, 115);
      grad.addColorStop(0, primaryGlow);
      grad.addColorStop(0.55, secondaryGlow);
      grad.addColorStop(1, "rgba(6, 8, 18, 0)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(cx, cy, 115, 0, Math.PI * 2);
      ctx.fill();

      particles.forEach((p, idx) => {
        p.angle += p.speed * (pointerRef.current.active ? 1.8 : 1);
        const tiltX = pointerRef.current.active ? (pointerRef.current.x - cx) * 0.12 : 0;
        const tiltY = pointerRef.current.active ? (pointerRef.current.y - cy) * 0.12 : 0;

        const x = cx + tiltX + Math.cos(p.angle) * (p.radius * 0.74);
        const y = cy + tiltY + Math.sin(p.angle + Math.sin(t + p.zOffset) * 0.35) * p.radius;
        const pulse = (Math.sin(t * 2.2 + idx) + 1) / 2;

        ctx.fillStyle =
          idx % 2 === 0
            ? isElevated
              ? `rgba(251, 113, 133, ${0.45 + pulse * 0.55})`
              : `rgba(167, 139, 250, ${0.45 + pulse * 0.55})`
            : `rgba(56, 189, 248, ${0.45 + pulse * 0.55})`;

        ctx.beginPath();
        ctx.arc(x, y, p.size, 0, Math.PI * 2);
        ctx.fill();
      });

      ctx.strokeStyle = isElevated ? "rgba(251, 113, 133, 0.4)" : "rgba(167, 139, 250, 0.38)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.ellipse(cx, cy, 44 + Math.sin(t) * 3, 80 + Math.cos(t) * 4, 0, 0, Math.PI * 2);
      ctx.stroke();

      animationFrameId = requestAnimationFrame(render);
    };

    render();
    return () => cancelAnimationFrame(animationFrameId);
  }, [riskScore]);

  return (
    <div
      onMouseMove={(e) => {
        const rect = e.currentTarget.getBoundingClientRect();
        pointerRef.current = { x: e.clientX - rect.left, y: e.clientY - rect.top, active: true };
      }}
      onMouseLeave={() => {
        pointerRef.current.active = false;
      }}
      className="relative flex items-center justify-center w-64 h-64 shrink-0 cursor-crosshair select-none"
    >
      <canvas
        ref={canvasRef}
        width={260}
        height={260}
        className="drop-shadow-[0_0_35px_rgba(124,58,237,0.45)]"
      />
      <div className="absolute bottom-2 px-3 py-1 rounded-full bg-indigo-950/85 border border-indigo-500/30 text-[10px] font-mono tracking-widest text-indigo-300 uppercase backdrop-blur-md">
        Bio-Twin Sync • {Math.round((1 - riskScore) * 100)}% Stability
      </div>
    </div>
  );
};