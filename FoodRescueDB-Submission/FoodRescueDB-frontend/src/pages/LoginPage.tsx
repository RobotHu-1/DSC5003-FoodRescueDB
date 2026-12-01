import { App, Button, Card, Form, Input, Radio, Typography } from 'antd';
import { useNavigate } from 'react-router-dom';
import { loginUser } from '../api/users';
import { getErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import AnimatedBackground from '../components/AnimatedBackground';
import type { UserRole } from '../types';

interface LoginFormValues {
  role: UserRole;
  email: string;
  password: string;
}

export default function LoginPage() {
  const { message } = App.useApp();
  const { login } = useAuth();
  const navigate = useNavigate();
  const [form] = Form.useForm<LoginFormValues>();

  const onFinish = async (values: LoginFormValues) => {
    try {
      const res = await loginUser(values);
      login(res.user, res.access_token);
      message.success(`Welcome, ${res.user.full_name}`);
      navigate('/dashboard', { replace: true });
    } catch (err) {
      message.error(getErrorMessage(err));
    }
  };

  return (
    <div
      style={{
        position: 'relative',
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#0a0a0a',
        overflow: 'hidden',
        padding: 24,
      }}
    >
      <AnimatedBackground />

      <div
        style={{
          position: 'relative',
          zIndex: 1,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 12,
        }}
      >
        <h1
          style={{
            fontSize: 64,
            fontWeight: 800,
            margin: 0,
            letterSpacing: '-0.03em',
            lineHeight: 1,
            textAlign: 'center',
          }}
        >
          Food<span className="slip" style={{ color: '#4ade80' }}>Rescue</span>DB
        </h1>

        <Typography.Paragraph
          style={{ color: '#8b8b8b', fontSize: 18, marginBottom: 28 }}
        >
          Rescue surplus food, <span className="slip">share</span> the day
        </Typography.Paragraph>

        <Card
          style={{ width: 380, background: 'rgba(30,30,30,0.9)', borderColor: '#2e2e2e' }}
        >
          <Form<LoginFormValues>
            form={form}
            layout="vertical"
            onFinish={onFinish}
            initialValues={{ role: 'student' }}
          >
            <Form.Item name="role" label="Role" rules={[{ required: true }]}>
              <Radio.Group style={{ width: '100%' }}>
                <Radio.Button
                  value="student"
                  style={{ width: '33.33%', textAlign: 'center' }}
                >
                  Student
                </Radio.Button>
                <Radio.Button
                  value="provider"
                  style={{ width: '33.33%', textAlign: 'center' }}
                >
                  Provider
                </Radio.Button>
                <Radio.Button
                  value="admin"
                  style={{ width: '33.33%', textAlign: 'center' }}
                >
                  Admin
                </Radio.Button>
              </Radio.Group>
            </Form.Item>

            <Form.Item
              name="email"
              label="Email"
              rules={[{ required: true, type: 'email', message: 'Enter a valid email' }]}
            >
              <Input placeholder="you@example.com" />
            </Form.Item>

            <Form.Item
              name="password"
              label="Password"
              rules={[{ required: true, message: 'Enter your password' }]}
            >
              <Input.Password placeholder="Password" />
            </Form.Item>

            <Button type="primary" htmlType="submit" block size="large">
              Log in
            </Button>

            <div
              style={{
                display: 'flex',
                justifyContent: 'center',
                gap: 8,
                marginTop: 12,
              }}
            >
              <Button type="link" onClick={() => navigate('/register')}>
                Register
              </Button>
              <Button type="link" onClick={() => navigate('/reset-password')}>
                Reset password
              </Button>
            </div>
          </Form>
        </Card>
      </div>
    </div>
  );
}
