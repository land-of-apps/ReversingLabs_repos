/* Scene "tests": the agent adds eight tests that talk to a mock A1000 on the same machine.
 * The test list is on screen from frame one; the mock appliance comes in at 2 s. */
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

const TESTS = [
  "a page fails",
  "next link points elsewhere",
  "the same page repeats",
  "the appliance goes silent",
  "ask for at most 4",
  "three normal lookups",
];

export default function ScenarioTests() {
  return (
    <div className="h-full w-full" style={{ background: "var(--card)" }}>
      <style>{`@keyframes st-in{from{opacity:0;transform:translateX(16px)}to{opacity:1;transform:none}} .st-late{opacity:0;animation:st-in .6s ease-out 2s forwards}`}</style>
      <svg viewBox="0 0 1200 700" className="h-full w-full" style={{ fontFamily: "var(--font-body)" }} preserveAspectRatio="xMidYMid meet">
        <text x={70} y={100} fill="var(--primary)" fontSize={34} fontWeight={800}>8 new tests</text>
        {TESTS.map((t, i) => (
          <g key={t}>
            <rect x={70} y={130 + i * 78} width={560} height={62} rx={14} fill="var(--secondary)" stroke="var(--border)" strokeWidth={1.5} />
            <text x={100} y={171 + i * 78} fill="var(--foreground)" fontSize={27}>{t}</text>
          </g>
        ))}
        <g className="st-late">
          <line x1={640} y1={350} x2={760} y2={350} stroke="var(--primary)" strokeWidth={4} strokeDasharray="10 8" />
          <rect x={760} y={220} width={380} height={260} rx={20} fill="var(--secondary)" stroke="var(--accent)" strokeWidth={2.5} strokeDasharray="10 7" />
          <text x={950} y={318} textAnchor="middle" fill="var(--accent)" fontSize={32} fontWeight={700}>Mock A1000</text>
          <text x={950} y={362} textAnchor="middle" fill="var(--foreground)" fontSize={24}>on the same machine</text>
          <text x={950} y={402} textAnchor="middle" fill="var(--muted-foreground)" fontSize={22}>no real account needed</text>
        </g>
        <Mark x={1112} y={632} s={52} />
      </svg>
    </div>
  );
}
