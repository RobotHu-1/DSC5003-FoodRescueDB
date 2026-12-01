import type { StatusMeta } from '../constants';

/**
 * Pill-style status badge: translucent background, saturated text, and a
 * leading dot for scannability.
 */
export default function StatusTag({
  meta,
  value,
}: {
  meta: StatusMeta;
  value: string;
}) {
  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 6,
        padding: '3px 12px',
        borderRadius: 999,
        background: meta.bg,
        color: meta.color,
        fontSize: 13,
        fontWeight: 500,
        lineHeight: 1.4,
      }}
    >
      <span
        style={{
          width: 6,
          height: 6,
          borderRadius: '50%',
          background: meta.dot,
          flexShrink: 0,
        }}
      />
      {value}
    </span>
  );
}
