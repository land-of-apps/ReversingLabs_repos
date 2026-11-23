/* Scene "findings": the new tests that fail are the findings.
 * The pass count is on screen from frame one; the five failures come in from 1.5 s. */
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

const FAILS = [
  "a silent appliance holds your code",
  "a failed page comes back empty",
  "the token follows the next link",
  "max 4 gives 6, in pages",
  "a repeated page loops",
];

export default function FailingTests() {
  return (
    <div className="h-full w-full" style={{ background: "var(--card)" }}>
      <style>{`@keyframes ft-in{from{opacity:0;transform:translateX(-12px)}to{opacity:1;transform:none}} .ft-row{opacity:0;animation:ft-in .45s ease-out forwards}`}</style>
      <svg viewBox="0 0 1200 700" className="h-full w-full" style={{ fontFamily: "var(--font-body)" }} preserveAspectRatio="xMidYMid meet">
        <text x={70} y={110} fill="var(--primary)" fontSize={38} fontWeight={800}>✓ 138 pass</text>
        <text x={420} y={110} fill="var(--accent)" fontSize={38} fontWeight={800}>✗ 5 fail = 5 findings</text>
        {FAILS.map((f, i) => (
          <g key={f} className="ft-row" style={{ animationDelay: `${1.5 + i * 0.45}s` }}>
            <rect x={70} y={150 + i * 88} width={1060} height={70} rx={14} fill="var(--secondary)" stroke="var(--accent)" strokeWidth={1.8} />
            <text x={104} y={196 + i * 88} fill="var(--accent)" fontSize={30} fontWeight={800}>✗</text>
            <text x={150} y={196 + i * 88} fill="var(--foreground)" fontSize={29}>{f}</text>
          </g>
        ))}
        <Mark x={1112} y={632} s={52} />
      </svg>
    </div>
  );
}
