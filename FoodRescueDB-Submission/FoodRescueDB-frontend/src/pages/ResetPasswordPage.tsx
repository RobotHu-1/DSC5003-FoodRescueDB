import { App, Button, Card, Form, Input } from 'antd';
import { useNavigate } from 'react-router-dom';
import AnimatedBackground from '../components/AnimatedBackground';

interface ResetFormValues {
  email: string;
}

export default function ResetPasswordPage() {
  const { message } = App.useApp();
  const navigate = useNavigate();

  const onFinish = () => {
    message.info(
      'Password reset is not available in this demo. Please contact the administrator.',
    );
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

      <div style={{ position: 'relative', zIndex: 1 }}>
        <Card
          title="Reset password"
          style={{ width: 380, background: 'rgba(30,30,30,0.9)', borderColor: '#2e2e2e' }}
        >
          <Form<ResetFormValues> layout="vertical" onFinish={onFinish}>
            <Form.Item
              name="email"
              label="Email"
              rules={[{ required: true, type: 'email', message: 'Enter a valid email' }]}
            >
              <Input placeholder="you@example.com" />
            </Form.Item>

            <Button type="primary" htmlType="submit" block>
              Send reset link
            </Button>

            <div style={{ textAlign: 'center', marginTop: 12 }}>
              <Button type="link" onClick={() => navigate('/login')}>
                Back to login
              </Button>
            </div>
          </Form>
        </Card>
      </div>
    </div>
  );
}
