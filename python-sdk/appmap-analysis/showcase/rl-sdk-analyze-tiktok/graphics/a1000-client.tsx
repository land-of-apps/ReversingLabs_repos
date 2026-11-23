/* Scene "target": what the SDK and the A1000 are, for someone who has never heard of either.
 * Your code and the SDK are on screen from frame one; the appliance comes in at 2 s. */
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

export default function A1000Client() {
  return (
    <div className="h-full w-full" style={{ background: "var(--card)" }}>
      <style>{`@keyframes a1c-in{from{opacity:0}to{opacity:1}} .a1c-late{opacity:0;animation:a1c-in .6s ease-out 2s forwards}`}</style>
      <svg viewBox="0 0 1200 700" className="h-full w-full" style={{ fontFamily: "var(--font-body)" }} preserveAspectRatio="xMidYMid meet">
        <rect x={60} y={230} width={300} height={200} rx={20} fill="var(--secondary)" stroke="var(--border)" strokeWidth={1.5} />
        <text x={210} y={318} textAnchor="middle" fill="var(--foreground)" fontSize={32} fontWeight={700}>Your script</text>
        <text x={210} y={360} textAnchor="middle" fill="var(--muted-foreground)" fontSize={24}>checks a file</text>
        <line x1={360} y1={330} x2={440} y2={330} stroke="var(--primary)" strokeWidth={4} />
        <rect x={440} y={200} width={330} height={260} rx={20} fill="var(--secondary)" stroke="var(--primary)" strokeWidth={2.5} />
        <text x={605} y={290} textAnchor="middle" fill="var(--primary)" fontSize={32} fontWeight={700}>Python SDK</text>
        <text x={605} y={334} textAnchor="middle" fill="var(--foreground)" fontSize={26}>A1000 client</text>
        <text x={605} y={374} textAnchor="middle" fill="var(--muted-foreground)" fontSize={22}>sends requests for you,</text>
        <text x={605} y={404} textAnchor="middle" fill="var(--muted-foreground)" fontSize={22}>with your login token</text>
        <g className="a1c-late">
          <line x1={770} y1={330} x2={850} y2={330} stroke="var(--primary)" strokeWidth={4} />
          <rect x={850} y={200} width={290} height={260} rx={20} fill="var(--secondary)" stroke="var(--accent)" strokeWidth={2.5} />
          <text x={995} y={290} textAnchor="middle" fill="var(--accent)" fontSize={32} fontWeight={700}>A1000</text>
          <text x={995} y={334} textAnchor="middle" fill="var(--foreground)" fontSize={24}>malware analysis</text>
          <text x={995} y={366} textAnchor="middle" fill="var(--foreground)" fontSize={24}>appliance</text>
          <text x={995} y={404} textAnchor="middle" fill="var(--muted-foreground)" fontSize={22}>"is this file safe?"</text>
        </g>
        <Mark x={1112} y={632} s={52} />
      </svg>
    </div>
  );
}
