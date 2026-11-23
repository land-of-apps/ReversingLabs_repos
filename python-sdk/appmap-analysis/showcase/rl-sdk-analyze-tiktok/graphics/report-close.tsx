/* Scene "outro": what you get, and where to get the skill.
 * The report card is on screen from frame one; the install line comes in at 2.5 s. */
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

export default function ReportClose() {
  return (
    <div className="h-full w-full" style={{ background: "var(--card)" }}>
      <style>{`@keyframes rc-in{from{opacity:0}to{opacity:1}} .rc-late{opacity:0;animation:rc-in .6s ease-out 2.5s forwards}`}</style>
      <svg viewBox="0 0 1200 700" className="h-full w-full" style={{ fontFamily: "var(--font-body)" }} preserveAspectRatio="xMidYMid meet">
        <rect x={160} y={70} width={880} height={330} rx={22} fill="var(--secondary)" stroke="var(--border)" strokeWidth={1.5} />
        <text x={200} y={135} fill="var(--foreground)" fontSize={32} fontWeight={800}>Findings report</text>
        <text x={200} y={190} fill="var(--accent)" fontSize={26}>● 3 medium   ● 2 low</text>
        <text x={200} y={240} fill="var(--foreground)" fontSize={26}>each with its trace, a diagram,</text>
        <text x={200} y={280} fill="var(--foreground)" fontSize={26}>a failing test and a fix</text>
        <text x={200} y={340} fill="var(--muted-foreground)" fontSize={22}>linked to CWE, OWASP and NIST SSDF</text>
        <Mark x={1112} y={632} s={52} />
      </svg>
    </div>
  );
}
