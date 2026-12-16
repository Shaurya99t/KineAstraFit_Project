import { useEffect, useState } from "react";
import { Pause, Play, RotateCcw, Timer } from "lucide-react";

export default function RestTimer() {
  const [seconds, setSeconds] = useState(60);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!running || seconds <= 0) {
      if (seconds === 0) setRunning(false);
      return;
    }
    const id = setInterval(() => setSeconds((s) => s - 1), 1000);
    return () => clearInterval(id);
  }, [running, seconds]);

  const mins = String(Math.floor(seconds / 60)).padStart(2, "0");
  const secs = String(seconds % 60).padStart(2, "0");

  return (
    <div className="glass-card flex flex-wrap items-center justify-between gap-4 rounded-[24px] p-4">
      <div className="flex items-center gap-3">
        <Timer className="h-5 w-5 text-emerald-400" />
        <div>
          <p className="text-xs uppercase tracking-wider text-muted">Rest Timer</p>
          <p className="font-mono text-2xl font-bold">{mins}:{secs}</p>
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        {[30, 60, 90].map((preset) => (
          <button
            key={preset}
            type="button"
            onClick={() => {
              setRunning(false);
              setSeconds(preset);
            }}
            className="rounded-xl border border-white/10 bg-white/5 px-3 py-1.5 text-xs font-medium hover:bg-white/10"
          >
            {preset}s
          </button>
        ))}
        <button
          type="button"
          onClick={() => setRunning((r) => !r)}
          className="flex items-center gap-1 rounded-xl bg-emerald-500 px-3 py-1.5 text-xs font-semibold text-slate-950 hover:bg-emerald-400"
        >
          {running ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
          {running ? "Pause" : "Start"}
        </button>
        <button
          type="button"
          onClick={() => {
            setRunning(false);
            setSeconds(60);
          }}
          className="rounded-xl border border-white/10 bg-white/5 p-1.5 hover:bg-white/10"
          title="Reset"
        >
          <RotateCcw className="h-3.5 w-3.5" />
        </button>
      </div>
    </div>
  );
}
