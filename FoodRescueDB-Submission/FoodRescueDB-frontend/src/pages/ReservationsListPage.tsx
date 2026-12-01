import { useCallback, useEffect, useState } from 'react';
import dayjs from 'dayjs';
import { ReloadOutlined } from '@ant-design/icons';
import {
  App,
  Button,
  Card,
  Input,
  InputNumber,
  Modal,
  Select,
  Space,
  Table,
  Typography,
} from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { collectReservation, listReservations } from '../api/reservations';
import { getErrorMessage } from '../api/client';
import { RESERVATION_STATUS_META } from '../constants';
import StatusTag from '../components/StatusTag';
import { useAuth } from '../auth/AuthContext';
import type { ReservationRead, ReservationStatus } from '../types';

export default function ReservationsListPage() {
  const { message } = App.useApp();
  const { user } = useAuth();

  const isStudent = user?.role === 'student';
  const isProvider = user?.role === 'provider';

  const [reservations, setReservations] = useState<ReservationRead[]>([]);
  const [studentFilter, setStudentFilter] = useState<number | null>(
    isStudent ? user?.id ?? null : null,
  );
  const [providerFilter, setProviderFilter] = useState<number | null>(
    isProvider ? user?.id ?? null : null,
  );
  const [statusFilter, setStatusFilter] = useState<ReservationStatus | undefined>();
  const [loading, setLoading] = useState(false);

  const [collectTarget, setCollectTarget] = useState<ReservationRead | null>(null);
  const [pickupCode, setPickupCode] = useState('');

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      setReservations(
        await listReservations({
          student_id: studentFilter ?? undefined,
          provider_id: providerFilter ?? undefined,
          status: statusFilter,
        }),
      );
    } catch (err) {
      message.error(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [studentFilter, providerFilter, statusFilter, message]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const handleCollect = async () => {
    if (!collectTarget || !pickupCode.trim()) return;
    try {
      await collectReservation(
        collectTarget.id,
        pickupCode.trim(),
      );
      message.success(`Reservation ${collectTarget.id} collected`);
      setCollectTarget(null);
      setPickupCode('');
      await refresh();
    } catch (err) {
      message.error(getErrorMessage(err));
    }
  };

  const columns: ColumnsType<ReservationRead> = [
    { title: 'ID', dataIndex: 'id', width: 80, render: (v: number) => <span className="mono">{v}</span> },
    { title: 'Batch', dataIndex: 'food_batch_id', width: 90, align: 'center' },
    { title: 'Student', dataIndex: 'student_id', width: 100, align: 'center' },
    {
      title: 'Pickup Code',
      dataIndex: 'pickup_code',
      width: 130,
      render: (v: string | null) =>
        v ? (
          <Typography.Text code style={{ letterSpacing: 2 }}>
            {v}
          </Typography.Text>
        ) : (
          <span style={{ color: '#555' }}>—</span>
        ),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      width: 130,
      render: (s: ReservationStatus) => (
        <StatusTag meta={RESERVATION_STATUS_META[s]} value={s} />
      ),
    },
    {
      title: 'Created At',
      dataIndex: 'created_at',
      width: 200,
      render: (v: string) => (
        <span className="mono">{dayjs(v).format('YYYY-MM-DD HH:mm:ss')}</span>
      ),
    },
    {
      title: 'Actions',
      width: 110,
      render: (_, r) =>
        r.status === 'reserved' && isProvider ? (
          <Button
            size="small"
            type="primary"
            onClick={() => {
              setCollectTarget(r);
              setPickupCode('');
            }}
          >
            Collect
          </Button>
        ) : (
          <span style={{ color: '#555' }}>—</span>
        ),
    },
  ];

  return (
    <>
      <Card
        title="Reservations"
        extra={
          <Space>
            {!isStudent && (
              <InputNumber
                min={1}
                placeholder="Student ID"
                value={studentFilter ?? undefined}
                onChange={(v) => setStudentFilter(v ?? null)}
                style={{ width: 120 }}
              />
            )}
            {!isProvider && (
              <InputNumber
                min={1}
                placeholder="Provider ID"
                value={providerFilter ?? undefined}
                onChange={(v) => setProviderFilter(v ?? null)}
                style={{ width: 120 }}
              />
            )}
            <Select
              allowClear
              placeholder="Status"
              style={{ width: 140 }}
              value={statusFilter}
              onChange={(v) => setStatusFilter(v)}
              options={Object.entries(RESERVATION_STATUS_META).map(
                ([value, meta]) => ({ value, label: meta.label }),
              )}
            />
            <Button
              type="text"
              icon={<ReloadOutlined />}
              onClick={refresh}
              style={{ color: '#9e9e9e' }}
            />
          </Space>
        }
        style={{
          background: '#1e1e1e',
          borderColor: '#2e2e2e',
          maxWidth: 1200,
          margin: '0 auto',
        }}
      >
        <Table
          rowKey="id"
          columns={columns}
          dataSource={reservations}
          loading={loading}
          pagination={{ pageSize: 10 }}
          size="small"
        />
      </Card>

      <Modal
        title={`Collect reservation #${collectTarget?.id ?? ''}`}
        open={collectTarget != null}
        onOk={handleCollect}
        onCancel={() => setCollectTarget(null)}
        okText="Collect"
      >
        <p>Enter the pickup code shown to the student:</p>
        <Input
          value={pickupCode}
          onChange={(e) => setPickupCode(e.target.value)}
          placeholder="6-digit pickup code"
          style={{ letterSpacing: 2 }}
          maxLength={16}
        />
      </Modal>
    </>
  );
}
