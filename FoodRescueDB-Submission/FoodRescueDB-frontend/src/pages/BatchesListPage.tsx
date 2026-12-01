import { useCallback, useEffect, useState } from 'react';
import dayjs from 'dayjs';
import { ReloadOutlined } from '@ant-design/icons';
import {
  App,
  Button,
  Card,
  Descriptions,
  Modal,
  Select,
  Space,
  Switch,
  Table,
  Tag,
  Typography,
} from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { closeFoodBatch, listFoodBatches } from '../api/foodBatches';
import { createReservation } from '../api/reservations';
import { getErrorMessage } from '../api/client';
import { FOOD_BATCH_STATUS_META } from '../constants';
import StatusTag from '../components/StatusTag';
import { useAuth } from '../auth/AuthContext';
import type {
  FoodBatchRead,
  FoodBatchStatus,
  ReservationRead,
} from '../types';

export default function BatchesListPage() {
  const { message } = App.useApp();
  const { user } = useAuth();

  const isProvider = user?.role === 'provider';
  const isStudent = user?.role === 'student';

  const [batches, setBatches] = useState<FoodBatchRead[]>([]);
  const [statusFilter, setStatusFilter] = useState<FoodBatchStatus | undefined>();
  const [availableOnly, setAvailableOnly] = useState(false);
  const [loading, setLoading] = useState(false);
  const providerFilter = isProvider ? (user?.id ?? null) : null;

  const [detailTarget, setDetailTarget] = useState<FoodBatchRead | null>(null);
  const [closeTarget, setCloseTarget] = useState<FoodBatchRead | null>(null);
  const [reserved, setReserved] = useState<ReservationRead | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      setBatches(
        await listFoodBatches({
          status: statusFilter,
          provider_id: providerFilter ?? undefined,
          available_only: availableOnly || undefined,
        }),
      );
    } catch (err) {
      message.error(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [statusFilter, availableOnly, providerFilter, message]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const handleReserve = async (batch: FoodBatchRead) => {
    if (!user) return;
    try {
      const r = await createReservation({
        food_batch_id: batch.id,
      });
      setReserved(r);
      await refresh();
    } catch (err) {
      message.error(getErrorMessage(err));
    }
  };

  const handleClose = async () => {
    if (!closeTarget) return;
    try {
      await closeFoodBatch(closeTarget.id);
      message.success(`Batch ${closeTarget.id} closed`);
      setCloseTarget(null);
      await refresh();
    } catch (err) {
      message.error(getErrorMessage(err));
    }
  };

  const columns: ColumnsType<FoodBatchRead> = [
    { title: 'ID', dataIndex: 'id', width: 100, render: (v: number) => <span className="mono">{v}</span> },
    {
      title: 'Title',
      dataIndex: 'title',
      width: 200,
      render: (v: string) => (
        <span style={{ color: '#ffffff', fontWeight: 600 }}>{v}</span>
      ),
    },
    {
      title: 'Qty (avail/total)',
      width: 150,
      align: 'center',
      render: (_, r) => (
        <span>
          <span style={{ color: '#4ade80', fontWeight: 600 }}>
            {r.quantity_available}
          </span>
          <span style={{ color: '#6b7280' }}> / {r.quantity_total}</span>
        </span>
      ),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      width: 140,
      render: (s: FoodBatchStatus) => (
        <StatusTag meta={FOOD_BATCH_STATUS_META[s]} value={s} />
      ),
    },
    {
      title: 'Actions',
      width: 110,
      render: (_, r) => {
        if (isStudent) {
          return r.status === 'available' && r.quantity_available > 0
            && dayjs(r.pickup_end).isAfter(dayjs()) ? (
            <Button
              size="small"
              type="primary"
              onClick={(e) => {
                e.stopPropagation();
                handleReserve(r);
              }}
            >
              Reserve
            </Button>
          ) : (
            <span style={{ color: '#555' }}>—</span>
          );
        }
        return r.status === 'available' ? (
          <Button
            size="small"
            className="close-btn"
            onClick={(e) => {
              e.stopPropagation();
              setCloseTarget(r);
            }}
          >
            Close
          </Button>
        ) : (
          <span style={{ color: '#555' }}>—</span>
        );
      },
    },
  ];

  return (
    <>
      <Card
        title={isProvider ? 'My food batches' : 'Food batches'}
        extra={
          <Space>
            <Select
              allowClear
              placeholder="Status"
              style={{ width: 140 }}
              value={statusFilter}
              onChange={(v) => setStatusFilter(v)}
              options={Object.entries(FOOD_BATCH_STATUS_META).map(
                ([value, meta]) => ({ value, label: meta.label }),
              )}
            />
            <Space size={6}>
              <Switch
                checked={availableOnly}
                onChange={setAvailableOnly}
                size="small"
              />
              <Typography.Text type="secondary">Available only</Typography.Text>
            </Space>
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
        <Typography.Paragraph type="secondary">
          {isStudent
            ? 'Reserve a batch to get a pickup code.'
            : 'Click a row to see the full details.'}
        </Typography.Paragraph>
        <Table
          rowKey="id"
          columns={columns}
          dataSource={batches}
          loading={loading}
          pagination={{ pageSize: 10 }}
          size="small"
          onRow={(record) => ({
            onClick: () => setDetailTarget(record),
            style: { cursor: 'pointer' },
          })}
        />
      </Card>

      {/* Detail popup */}
      <Modal
        title={`Food batch #${detailTarget?.id ?? ''}`}
        open={detailTarget != null}
        footer={null}
        onCancel={() => setDetailTarget(null)}
        width={560}
      >
        {detailTarget && (
          <Descriptions column={1} bordered size="small">
            <Descriptions.Item label="Title">
              {detailTarget.title}
            </Descriptions.Item>
            <Descriptions.Item label="Description">
              {detailTarget.description || '—'}
            </Descriptions.Item>
            <Descriptions.Item label="Provider ID">
              {detailTarget.provider_id}
            </Descriptions.Item>
            <Descriptions.Item label="Quantity">
              {`${detailTarget.quantity_available} / ${detailTarget.quantity_total} ${detailTarget.unit}`}
            </Descriptions.Item>
            <Descriptions.Item label="Pickup location">
              {detailTarget.pickup_location}
            </Descriptions.Item>
            <Descriptions.Item label="Pickup window">
              {`${dayjs(detailTarget.pickup_start).format('YYYY-MM-DD HH:mm')} → ${dayjs(
                detailTarget.pickup_end,
              ).format('YYYY-MM-DD HH:mm')}`}
            </Descriptions.Item>
            <Descriptions.Item label="Status">
              <StatusTag
                meta={FOOD_BATCH_STATUS_META[detailTarget.status]}
                value={detailTarget.status}
              />
            </Descriptions.Item>
            <Descriptions.Item label="Created at">
              {dayjs(detailTarget.created_at).format('YYYY-MM-DD HH:mm:ss')}
            </Descriptions.Item>
            <Descriptions.Item label="Updated at">
              {dayjs(detailTarget.updated_at).format('YYYY-MM-DD HH:mm:ss')}
            </Descriptions.Item>
          </Descriptions>
        )}
      </Modal>

      {/* Close popup */}
      <Modal
        title={`Close batch #${closeTarget?.id ?? ''}`}
        open={closeTarget != null}
        onOk={handleClose}
        onCancel={() => setCloseTarget(null)}
        okText="Close batch"
      >
        <p>
          Closing <b>{closeTarget?.title}</b> marks it as{' '}
          <Tag color="default">closed</Tag>.
        </p>
      </Modal>

      {/* Pickup code popup */}
      <Modal
        title="Reservation successful"
        open={reserved != null}
        footer={null}
        onCancel={() => setReserved(null)}
      >
        <Typography.Paragraph>Your pickup code:</Typography.Paragraph>
        <Typography.Title
          level={2}
          style={{ textAlign: 'center', letterSpacing: 6 }}
        >
          {reserved?.pickup_code}
        </Typography.Title>
        <Typography.Paragraph type="secondary">
          Show this code to the provider when you pick up the food.
        </Typography.Paragraph>
      </Modal>
    </>
  );
}
