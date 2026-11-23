/* Reading the code versus running it. The left card is on screen from the
 * first frame. The right card (the count of failing tests) comes in at 2.5 s.
 * CSS animation only; the resting state shows both cards. */
const CARDS = [
  { head: "Read the code", big: "Looks fine", sub: "Every tool has a clear job", tone: "var(--muted-foreground)", delay: 0 },
  { head: "Run it, with AppMap traces", big: "5 of 16", sub: "tests fail on real behavior", tone: "var(--primary)", delay: 2.5 },
];

function Card({ x, y, w, c }: { x: number; y: number; w: number; c: (typeof CARDS)[number] }) {
  return (
    <g className={c.delay > 0 ? "rvr-s" : undefined} style={c.delay > 0 ? { animationDelay: `${c.delay}s` } : undefined}>
      <rect x={x} y={y} width={w} height={400} rx={22} fill="var(--secondary)" stroke="var(--border)" strokeWidth={1.5} />
      <text x={x + w / 2} y={y + 80} textAnchor="middle" fill="var(--muted-foreground)" fontSize={30} fontWeight={600}>
        {c.head}
      </text>
      <text x={x + w / 2} y={y + 230} textAnchor="middle" fill={c.tone} fontSize={92} fontWeight={800} fontFamily="var(--font-display)">
        {c.big}
      </text>
      <text x={x + w / 2} y={y + 320} textAnchor="middle" fill="var(--foreground)" fontSize={28}>
        {c.sub}
      </text>
    </g>
  );
}

export default function ReadVsRun() {
  return (
    <div className="h-full w-full" style={{ background: "var(--card)", containerType: "size" }}>
      <style>{`
        @keyframes rvr-in { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
        .rvr-s { animation: rvr-in 0.6s ease-out both; }
        .rvr-tall { display: block; }
        .rvr-wide { display: none; }
        @container (min-aspect-ratio: 1/1) { .rvr-tall { display: none; } .rvr-wide { display: block; } }
      `}</style>
      <svg viewBox="0 0 1280 520" className="rvr-wide" style={{ width: "100%", height: "74%", fontFamily: "var(--font-body)" }} preserveAspectRatio="xMidYMid meet">
        <Card x={40} y={60} w={590} c={CARDS[0]} />
        <Card x={650} y={60} w={590} c={CARDS[1]} />
      </svg>
      <svg viewBox="0 0 760 950" className="h-full w-full rvr-tall" style={{ fontFamily: "var(--font-body)" }} preserveAspectRatio="xMidYMid meet">
        <Card x={30} y={40} w={700} c={CARDS[0]} />
        <Card x={30} y={480} w={700} c={CARDS[1]} />
      </svg>
    </div>
  );
}
