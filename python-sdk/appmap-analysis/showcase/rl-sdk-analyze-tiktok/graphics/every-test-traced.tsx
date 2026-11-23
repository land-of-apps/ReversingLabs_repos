/* Scene "traces": every test run becomes an AppMap trace.
 * The test count is on screen from frame one; the trace rows come in from 1.5 s. */
/* The AppMap mark, stamped in the corner of every graphic. */
function Mark({ x, y, s }: { x: number; y: number; s: number }) {
  const k = s / 40;
  return (
    <g transform={`translate(${x} ${y}) scale(${k})`}>
      <circle cx={20} cy={20} r={20} fill="#FF07AA" />
      <path d="M27.09 22.88L21.05 10.11L20 8.03L19 10.11L10.05 28.93H12.36L13.48 26.45L14.61 23.99L17.58 17.25L20 12.21L25.32 23.99L25.88 25.18L27.62 28.93H29.95L27.09 22.88Z" fill="white" stroke="white" />
    </g>
  );
}

const ROWS = [
  { tag: "your code", text: "get_yara_repositories_aggregated()", color: "var(--foreground)" },
  { tag: "request out", text: "GET /api/yara/repositories/  → 200", color: "var(--primary)" },
  { tag: "error check", text: "__raise_on_error()  ✓", color: "var(--foreground)" },
  { tag: "request out", text: "GET page 2  → 503", color: "var(--accent)" },
  { tag: "returned", text: "[[repo-1, repo-2, repo-3], []]", color: "var(--accent)" },
];

export default function EveryTestTraced() {
  return (
    <div className="h-full w-full" style={{ background: "var(--card)" }}>
      <style>{`@keyframes ett-in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}} .ett-row{opacity:0;animation:ett-in .45s ease-out forwards}`}</style>
      <svg viewBox="0 0 1200 700" className="h-full w-full" style={{ fontFamily: "var(--font-body)" }} preserveAspectRatio="xMidYMid meet">
        <text x={70} y={110} fill="var(--foreground)" fontSize={40} fontWeight={800}>143 tests run</text>
        <text x={70} y={160} fill="var(--primary)" fontSize={40} fontWeight={800}>142 AppMap traces</text>
        <text x={70} y={206} fill="var(--muted-foreground)" fontSize={24}>one trace: every call, request and value, in order</text>
        {ROWS.map((r, i) => (
          <g key={i} className="ett-row" style={{ animationDelay: `${1.5 + i * 0.5}s` }}>
            <rect x={70} y={240 + i * 72} width={1060} height={58} rx={12} fill="var(--secondary)" stroke="var(--border)" strokeWidth={1.2} />
            <text x={96} y={277 + i * 72} fill="var(--muted-foreground)" fontSize={20} fontWeight={700}>{r.tag.toUpperCase()}</text>
            <text x={300} y={278 + i * 72} fill={r.color} fontSize={25} fontFamily="ui-monospace, Menlo, monospace">{r.text}</text>
          </g>
        ))}
        <Mark x={1112} y={632} s={52} />
      </svg>
    </div>
  );
}
