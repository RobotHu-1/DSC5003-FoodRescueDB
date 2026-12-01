export const USER_ROLES = ['student', 'provider', 'admin'] as const;
export const FOOD_BATCH_STATUSES = ['available', 'exhausted', 'closed'] as const;
export const RESERVATION_STATUSES = [
  'reserved',
  'collected',
  'expired',
] as const;

export const ROLE_OPTIONS = USER_ROLES.map((v) => ({
  value: v,
  label: v,
}));

export const NON_ADMIN_ROLE_OPTIONS = ROLE_OPTIONS.filter(
  (o) => o.value !== 'admin',
);

export interface StatusMeta {
  label: string;
  bg: string;
  color: string;
  dot: string;
}

// Half-transparent backgrounds + high-saturation text + a leading dot.
export const FOOD_BATCH_STATUS_META: Record<string, StatusMeta> = {
  available: {
    label: 'available',
    bg: 'rgba(0, 255, 100, 0.10)',
    color: '#00e676',
    dot: '#00e676',
  },
  exhausted: {
    label: 'exhausted',
    bg: 'rgba(255, 160, 0, 0.10)',
    color: '#ffb74d',
    dot: '#ffb74d',
  },
  closed: {
    label: 'closed',
    bg: 'rgba(160, 160, 160, 0.12)',
    color: '#9e9e9e',
    dot: '#9e9e9e',
  },
};

export const RESERVATION_STATUS_META: Record<string, StatusMeta> = {
  reserved: {
    label: 'reserved',
    bg: 'rgba(0, 255, 100, 0.10)',
    color: '#00e676',
    dot: '#00e676',
  },
  collected: {
    label: 'collected',
    bg: 'rgba(0, 200, 255, 0.10)',
    color: '#4dd0e1',
    dot: '#4dd0e1',
  },
  expired: {
    label: 'expired',
    bg: 'rgba(160, 160, 160, 0.12)',
    color: '#9e9e9e',
    dot: '#9e9e9e',
  },
};

export const ROLE_META: Record<string, { bg: string; color: string }> = {
  student: { bg: 'rgba(0, 150, 255, 0.12)', color: '#4db6ff' },
  provider: { bg: 'rgba(74, 222, 128, 0.12)', color: '#4ade80' },
  admin: { bg: 'rgba(192, 120, 255, 0.12)', color: '#c084fc' },
};
