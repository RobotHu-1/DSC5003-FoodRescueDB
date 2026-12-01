import type { ReactNode } from 'react';
import {
  Avatar,
  Badge,
  Dropdown,
  Input,
  Layout,
  Menu,
  Space,
  Typography,
} from 'antd';
import {
  AppstoreOutlined,
  BellOutlined,
  DashboardOutlined,
  HeartOutlined,
  LogoutOutlined,
  SearchOutlined,
  SettingOutlined,
  ShoppingOutlined,
  TeamOutlined,
  UserOutlined,
} from '@ant-design/icons';
import { Outlet, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from './auth/AuthContext';
import { ROLE_META } from './constants';
import type { UserRole } from './types';

const { Sider, Header, Content } = Layout;

interface NavChild {
  key: string;
  label: string;
  roles: UserRole[];
}

interface NavItem {
  key: string;
  icon: ReactNode;
  label: string;
  roles: UserRole[];
  children?: NavChild[];
}

const ALL_NAV: NavItem[] = [
  {
    key: '/dashboard',
    icon: <DashboardOutlined />,
    label: 'Dashboard',
    roles: ['student', 'provider', 'admin'],
  },
  {
    key: '/users',
    icon: <TeamOutlined />,
    label: 'Users',
    roles: ['admin'],
    children: [
      { key: '/users/list', label: 'Browse users', roles: ['admin'] },
      { key: '/users/create', label: 'Register user', roles: ['admin'] },
    ],
  },
  {
    key: '/batches',
    icon: <ShoppingOutlined />,
    label: 'Food Batches',
    roles: ['student', 'provider', 'admin'],
    children: [
      {
        key: '/batches/list',
        label: 'Browse batches',
        roles: ['student', 'provider', 'admin'],
      },
      {
        key: '/batches/create',
        label: 'Publish batch',
        roles: ['provider', 'admin'],
      },
    ],
  },
  {
    key: '/reservations',
    icon: <AppstoreOutlined />,
    label: 'Reservations',
    roles: ['student', 'provider', 'admin'],
    children: [
      {
        key: '/reservations/list',
        label: 'Browse reservations',
        roles: ['student', 'provider', 'admin'],
      },
      {
        key: '/reservations/create',
        label: 'Create reservation',
        roles: ['student', 'admin'],
      },
    ],
  },
];

const PAGE_TITLES: Record<string, string> = {
  '/dashboard': 'Dashboard',
  '/users': 'Users',
  '/batches': 'Food Batches',
  '/batches/list': 'Food Batches',
  '/batches/create': 'Publish Food Batch',
  '/reservations': 'Reservations',
  '/reservations/list': 'Reservations',
  '/reservations/create': 'Create Reservation',
  '/users/list': 'Users',
  '/users/create': 'Register User',
};

export default function App() {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuth();

  if (!user) {
    return null;
  }

  const navItems = ALL_NAV.filter((i) => i.roles.includes(user.role))
    .map(({ key, icon, label, children }) => ({
      key,
      icon,
      label,
      children: children?.filter((c) => c.roles.includes(user.role)),
    }))
    .filter((i) => !i.children || i.children.length > 0);

  const selectedKey = location.pathname;
  const pageTitle = PAGE_TITLES[selectedKey] ?? 'Dashboard';

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  const userMenu = {
    items: [
      {
        key: 'role',
        icon: <UserOutlined />,
        label: `Signed in as ${user.full_name}`,
        disabled: true,
      },
      { type: 'divider' as const },
      { key: 'logout', icon: <LogoutOutlined />, label: 'Log out' },
    ],
    onClick: ({ key }: { key: string }) => {
      if (key === 'logout') handleLogout();
    },
  };

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider
        breakpoint="lg"
        collapsedWidth="0"
        width={300}
        theme="dark"
        style={{ background: '#131722', boxShadow: '8px 0 24px rgba(0, 0, 0, 0.35)' }}
      >
        <div
          style={{
            height: 128,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 14,
            color: '#fff',
            borderBottom: '1px solid rgba(255, 255, 255, 0.05)',
          }}
        >
          <HeartOutlined style={{ color: '#4ade80', fontSize: 36 }} />
          <span style={{ fontWeight: 800, fontSize: 26, letterSpacing: -0.5 }}>
            Food<span className="slip" style={{ color: '#4ade80' }}>Rescue</span>DB
          </span>
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[selectedKey]}
          items={navItems}
          onClick={({ key }) => navigate(key)}
          style={{ background: 'transparent', borderInlineEnd: 'none' }}
        />
      </Sider>

      <Layout>
        <Header
          style={{
            background: 'rgba(11, 15, 25, 0.6)',
            backdropFilter: 'blur(12px)',
            padding: '0 32px',
            borderBottom: 'none',
            boxShadow: '0 1px 0 rgba(255, 255, 255, 0.04)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 16,
            height: 128,
            lineHeight: '128px',
          }}
        >
          <Typography.Title level={2} style={{ margin: 0 }}>
            {pageTitle}
          </Typography.Title>

          <Space size="large">
            <Input
              allowClear
              size="large"
              placeholder="Search"
              prefix={<SearchOutlined style={{ color: '#555' }} />}
              style={{ width: 360 }}
            />
            <Badge dot offset={[-4, 4]}>
              <BellOutlined style={{ fontSize: 30, cursor: 'pointer' }} />
            </Badge>
            <SettingOutlined style={{ fontSize: 30, cursor: 'pointer' }} />
            <Dropdown menu={userMenu} placement="bottomRight" arrow>
              <Space style={{ cursor: 'pointer' }} size="middle">
                <Avatar
                  size={48}
                  style={{ background: '#4ade80', color: '#0a0a0a', fontSize: 24 }}
                  icon={<UserOutlined />}
                />
                <Typography.Text strong style={{ fontSize: 20 }}>
                  {user.full_name}
                </Typography.Text>
                <span
                  style={{
                    fontSize: 13,
                    padding: '3px 12px',
                    borderRadius: 999,
                    background: ROLE_META[user.role].bg,
                    color: ROLE_META[user.role].color,
                    fontWeight: 500,
                    lineHeight: 1.4,
                  }}
                >
                  {user.role}
                </span>
              </Space>
            </Dropdown>
          </Space>
        </Header>

        <Content style={{ margin: 40 }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}
