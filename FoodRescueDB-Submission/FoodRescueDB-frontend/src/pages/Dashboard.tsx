import { useCallback, useEffect, useMemo, useState } from 'react';
import type { ReactNode } from 'react';
import { App, Card, Col, Row, Space, Statistic, Typography } from 'antd';
import {
  AppstoreOutlined,
  HeartOutlined,
  ShoppingOutlined,
  TeamOutlined,
} from '@ant-design/icons';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { listUsers } from '../api/users';
import { listFoodBatches } from '../api/foodBatches';
import { listReservations } from '../api/reservations';
import { getErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import type { FoodBatchRead, ReservationRead, UserRead } from '../types';

const PIE_COLORS: Record<string, string> = {
  reserved: '#4ade80',
  expired: '#6b7280',
  collected: '#a7f3d0',
};

function StatCard({
  title,
  value,
  icon,
  color,
}: {
  title: string;
  value: number;
  icon: ReactNode;
  color: string;
}) {
  return (
    <Card style={{ background: '#1e1e1e', borderColor: '#2e2e2e' }}>
      <Space size="middle" align="center">
        <div
          style={{
            width: 52,
            height: 52,
            borderRadius: '50%',
            background: color,
            color: '#0a0a0a',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: 22,
          }}
        >
          {icon}
        </div>
        <Statistic title={title} value={value} />
      </Space>
    </Card>
  );
}

export default function Dashboard() {
  const { message } = App.useApp();
  const { user } = useAuth();

  const [users, setUsers] = useState<UserRead[]>([]);
  const [batches, setBatches] = useState<FoodBatchRead[]>([]);
  const [reservations, setReservations] = useState<ReservationRead[]>([]);
  const [loading, setLoading] = useState(false);

  const isAdmin = user?.role === 'admin';

  const load = useCallback(async () => {
    setLoading(true);
    try {
      if (isAdmin) {
        const [u, b, r] = await Promise.all([
          listUsers(),
          listFoodBatches(),
          listReservations(),
        ]);
        setUsers(u);
        setBatches(b);
        setReservations(r);
      } else {
        const [b, r] = await Promise.all([
          listFoodBatches(),
          listReservations(),
        ]);
        setBatches(b);
        setReservations(r);
      }
    } catch (err) {
      message.error(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [isAdmin, message]);

  useEffect(() => {
    load();
  }, [load]);

  const stats = useMemo(
    () => ({
      totalUsers: users.length,
      totalBatches: batches.length,
      availableBatches: batches.filter((b) => b.status === 'available'
        && b.quantity_available > 0 && new Date(b.pickup_end).getTime() > Date.now()).length,
      activeReservations: reservations.filter((r) => r.status === 'reserved')
        .length,
    }),
    [users, batches, reservations],
  );

  const batchStatusData = useMemo(() => {
    const counts: Record<string, number> = { available: 0, exhausted: 0, closed: 0 };
    batches.forEach((b) => {
      counts[b.status] = (counts[b.status] ?? 0) + 1;
    });
    return Object.entries(counts).map(([name, value]) => ({ name, value }));
  }, [batches]);

  const reservationStatusData = useMemo(() => {
    const counts: Record<string, number> = { reserved: 0, expired: 0, collected: 0 };
    reservations.forEach((r) => {
      counts[r.status] = (counts[r.status] ?? 0) + 1;
    });
    return Object.entries(counts).map(([name, value]) => ({ name, value }));
  }, [reservations]);

  return (
    <Space direction="vertical" size="large" style={{ width: '100%' }}>
      <div>
        <Typography.Title
          level={2}
          style={{
            marginBottom: 4,
            fontSize: 40,
            fontWeight: 800,
            letterSpacing: '-0.02em',
          }}
        >
          Welcome back,{' '}
          <span className="slip" style={{ color: '#4ade80' }}>
            {user?.full_name}
          </span>
        </Typography.Title>
        <Typography.Text type="secondary" style={{ fontSize: 16 }}>
          Here is what is happening in your{' '}
          <span className="slip">food rescue</span> network.
        </Typography.Text>
      </div>

      <Row gutter={[16, 16]}>
        {isAdmin && (
          <Col xs={24} sm={12} lg={6}>
            <StatCard
              title="Total Users"
              value={stats.totalUsers}
              icon={<TeamOutlined />}
              color="#4ade80"
            />
          </Col>
        )}
        <Col xs={24} sm={12} lg={6}>
          <StatCard
            title="Total Batches"
            value={stats.totalBatches}
            icon={<ShoppingOutlined />}
            color="#86efac"
          />
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <StatCard
            title="Available Batches"
            value={stats.availableBatches}
            icon={<HeartOutlined />}
            color="#34d399"
          />
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <StatCard
            title="Active Reservations"
            value={stats.activeReservations}
            icon={<AppstoreOutlined />}
            color="#6ee7b7"
          />
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card
            title="Food batches by status"
            loading={loading}
            style={{ background: '#1e1e1e', borderColor: '#2e2e2e' }}
          >
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={batchStatusData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#2e2e2e" />
                <XAxis dataKey="name" tick={{ fill: '#9ca3af' }} />
                <YAxis allowDecimals={false} tick={{ fill: '#9ca3af' }} />
                <Tooltip
                  contentStyle={{
                    background: '#1e1e1e',
                    border: '1px solid #2e2e2e',
                    borderRadius: 8,
                  }}
                />
                <Bar dataKey="value" fill="#4ade80" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card
            title="Reservations by status"
            loading={loading}
            style={{ background: '#1e1e1e', borderColor: '#2e2e2e' }}
          >
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={reservationStatusData}
                  dataKey="value"
                  nameKey="name"
                  outerRadius={90}
                  label={{ fill: '#e5e5e5' }}
                >
                  {reservationStatusData.map((entry) => (
                    <Cell
                      key={entry.name}
                      fill={PIE_COLORS[entry.name] ?? '#cccccc'}
                    />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    background: '#1e1e1e',
                    border: '1px solid #2e2e2e',
                    borderRadius: 8,
                  }}
                />
                <Legend wrapperStyle={{ color: '#9ca3af' }} />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>
    </Space>
  );
}
