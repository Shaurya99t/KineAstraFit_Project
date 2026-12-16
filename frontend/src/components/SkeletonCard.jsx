export default function SkeletonCard({ rows = 3 }) {
  return (
    <div className="glass-card animate-pulse space-y-3 rounded-[28px] p-6">
      <div className="h-4 w-1/3 rounded-full bg-white/10" />
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="h-3 w-full rounded-full bg-white/10" />
      ))}
    </div>
  );
}
