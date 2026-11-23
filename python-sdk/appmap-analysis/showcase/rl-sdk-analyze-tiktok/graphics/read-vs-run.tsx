/* Scene "why": reading code says what could happen; running it shows what does.
 * The left panel is on screen from frame one. The right panel comes in at 2.5 s. */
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

export default function ReadVsRun() {
  return (
    <div className="h-full w-full" style={{ background: "var(--card)" }}>
      <style>{`@keyframes rvr-in{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}} .rvr-late{opacity:0;animation:rvr-in .6s ease-out 2.5s forwards}`}</style>
      <svg viewBox="0 0 1200 700" className="h-full w-full" style={{ fontFamily: "var(--font-body)" }} preserveAspectRatio="xMidYMid meet">
        <g>
          <rect x={60} y={70} width={510} height={520} rx={22} fill="var(--secondary)" stroke="var(--border)" strokeWidth={1.5} />
          <text x={100} y={140} fill="var(--muted-foreground)" fontSize={30} fontWeight={700}>Read the code</text>
          <text x={100} y={210} fill="var(--foreground)" fontSize={26}>for page in pages:</text>
          <text x={130} y={252} fill="var(--foreground)" fontSize={26}>fetch the page</text>
          <text x={100} y={340} fill="var(--muted-foreground)" fontSize={30}>What could happen?</text>
          <text x={100} y={385} fill="var(--muted-foreground)" fontSize={30}>Hard to tell.</text>
        </g>
        <g className="rvr-late">
          <rect x={630} y={70} width={510} height={520} rx={22} fill="var(--secondary)" stroke="var(--primary)" strokeWidth={2.5} />
          <text x={670} y={140} fill="var(--primary)" fontSize={30} fontWeight={700}>Run it with AppMap</text>
          <text x={670} y={210} fill="var(--foreground)" fontSize={26}>page 1 → 200, checked ✓</text>
          <text x={670} y={252} fill="var(--foreground)" fontSize={26}>page 2 → 503, not checked</text>
          <text x={670} y={294} fill="var(--accent)" fontSize={26} fontWeight={700}>returned 3 repositories, no error</text>
          <text x={670} y={385} fill="var(--foreground)" fontSize={30} fontWeight={700}>What did happen.</text>
        </g>
        <Mark x={1112} y={632} s={52} />
      </svg>
    </div>
  );
}
