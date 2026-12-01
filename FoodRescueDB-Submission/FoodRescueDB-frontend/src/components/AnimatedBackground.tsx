import { useMemo } from 'react';

interface Dot {
  left: number;
  size: number;
  duration: number;
  delay: number;
}

/**
 * Lightweight animated backdrop: a few blurred green "aurora" blobs drifting
 * slowly, plus small particles rising from the bottom. Pure CSS animation.
 * `dotCount` controls how many rising particles are rendered.
 */
export default function AnimatedBackground({
  dotCount = 14,
}: {
  dotCount?: number;
}) {
  const dots = useMemo<Dot[]>(() => {
    return Array.from({ length: dotCount }).map(() => ({
      left: Math.random() * 100,
      size: 4 + Math.random() * 4,
      duration: 5 + Math.random() * 7,
      delay: Math.random() * 8,
    }));
  }, [dotCount]);

  return (
    <div className="aurora" aria-hidden="true">
      <span className="aurora__blob aurora__blob--1" />
      <span className="aurora__blob aurora__blob--2" />
      <span className="aurora__blob aurora__blob--3" />
      {dots.map((d, i) => (
        <span
          key={i}
          className="aurora__dot"
          style={{
            left: `${d.left}%`,
            width: d.size,
            height: d.size,
            animationDuration: `${d.duration}s`,
            animationDelay: `${d.delay}s`,
          }}
        />
      ))}
    </div>
  );
}
