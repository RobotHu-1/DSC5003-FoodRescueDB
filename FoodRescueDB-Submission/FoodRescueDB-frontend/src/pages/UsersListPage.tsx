import { useCallback, useEffect, useState } from 'react';
import { ReloadOutlined } from '@ant-design/icons';
import { App, Button, Card, Select, Space, Table, Typography } from 'antd';
import type { ColumnsType } from 'antd/es/table';
import { listUsers } from '../api/users';
import { getErrorMessage } from '../api/client';
import { ROLE_META, ROLE_OPTIONS } from '../constants';
import type { UserRead, UserRole } from '../types';

export default function UsersListPage() {
  const { message } = App.useApp();
  const [users, setUsers] = useState<UserRead[]>([]);
  const [roleFilter, setRoleFilter] = useState<UserRole | undefined>();
  const [loading, setLoading] = useState(false);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      setUsers(await listUsers(roleFilter));
    } catch (err) {
      message.error(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [roleFilter, message]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const columns: ColumnsType<UserRead> = [
    { title: 'ID', dataIndex: 'id', width: 100, render: (v: number) => <span className="mono">{v}</span> },
    { title: 'Email', dataIndex: 'email' },
    {
      title: 'Full Name',
      dataIndex: 'full_name',
      render: (v: string) => (
        <span style={{ color: '#ffffff', fontWeight: 600 }}>{v}</span>
      ),
    },
    {
      title: 'Role',
      dataIndex: 'role',
      width: 130,
      render: (role: UserRole) => (
        <span
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 6,
            padding: '3px 12px',
            borderRadius: 999,
            background: ROLE_META[role].bg,
            color: ROLE_META[role].color,
            fontSize: 13,
            fontWeight: 500,
          }}
        >
          <span
            style={{
              width: 6,
              height: 6,
              borderRadius: '50%',
              background: ROLE_META[role].color,
            }}
          />
          {role}
        </span>
      ),
    },
    {
      title: 'Created At',
      dataIndex: 'created_at',
      width: 220,
      render: (v: string) => (
        <span className="mono">{new Date(v).toLocaleString()}</span>
      ),
    },
  ];

  return (
    <Card
      title="Users"
      extra={
        <Space>
          <Select
            allowClear
            placeholder="Filter by role"
            style={{ width: 160 }}
            options={ROLE_OPTIONS}
            value={roleFilter}
            onChange={(v) => setRoleFilter(v)}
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
      <Typography.Paragraph type="secondary">
        View registered accounts and filter by role. Sign-in determines the
        current user's permissions automatically.
      </Typography.Paragraph>
      <Table
        rowKey="id"
        columns={columns}
        dataSource={users}
        loading={loading}
        pagination={{ pageSize: 10 }}
        size="small"
      />
    </Card>
  );
}
