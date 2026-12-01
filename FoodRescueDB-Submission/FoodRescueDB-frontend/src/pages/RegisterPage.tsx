import { App, Button, Card, Form, Input, Radio, Typography } from 'antd';
import { useNavigate } from 'react-router-dom';
import { createUser } from '../api/users';
import { getErrorMessage } from '../api/client';
import AnimatedBackground from '../components/AnimatedBackground';
import type { UserCreate, UserRole } from '../types';

interface RegisterFormValues {
  role: UserRole;
  full_name: string;
  email: string;
  password: string;
  confirm: string;
}

export default function RegisterPage() {
  const { message } = App.useApp();
  const navigate = useNavigate();
  const [form] = Form.useForm<RegisterFormValues>();

  const onFinish = async (values: RegisterFormValues) => {
    try {
      const payload: UserCreate = {
        role: values.role,
        email: values.email,
        full_name: values.full_name,
        password: values.password,
      };
      const created = await createUser(payload);
      message.success(`Account created (id ${created.id}). Please log in.`);
      navigate('/login', { replace: true });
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
      <AnimatedBackground dotCount={28} />

      <div
        style={{
          position: 'relative',
          zIndex: 1,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 8,
        }}
      >
        <Typography.Title level={2} style={{ marginBottom: 4 }}>
          Create an account
        </Typography.Title>
        <Typography.Paragraph type="secondary" style={{ marginBottom: 24 }}>
          Join <span className="slip">FoodRescueDB</span>
        </Typography.Paragraph>

        <Card
          style={{ width: 400, background: 'rgba(30,30,30,0.9)', borderColor: '#2e2e2e' }}
        >
          <Form<RegisterFormValues>
            form={form}
            layout="vertical"
            onFinish={onFinish}
            initialValues={{ role: 'student' }}
          >
            <Form.Item name="role" label="Role" rules={[{ required: true }]}>
              <Radio.Group style={{ width: '100%' }}>
                <Radio.Button value="student" style={{ width: '50%', textAlign: 'center' }}>
                  Student
                </Radio.Button>
                <Radio.Button value="provider" style={{ width: '50%', textAlign: 'center' }}>
                  Provider
                </Radio.Button>
              </Radio.Group>
            </Form.Item>

            <Form.Item
              name="full_name"
              label="Full name"
              rules={[{ required: true, message: 'Full name is required' }]}
            >
              <Input placeholder="Jane Doe" />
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
              rules={[{ required: true, min: 8, message: 'At least 8 characters' }]}
            >
              <Input.Password placeholder="At least 8 characters" />
            </Form.Item>

            <Form.Item
              name="confirm"
              label="Confirm password"
              dependencies={['password']}
              rules={[
                { required: true, message: 'Confirm your password' },
                ({ getFieldValue }) => ({
                  validator(_, value) {
                    if (!value || getFieldValue('password') === value) {
                      return Promise.resolve();
                    }
                    return Promise.reject(new Error('Passwords do not match'));
                  },
                }),
              ]}
            >
              <Input.Password placeholder="Repeat your password" />
            </Form.Item>

            <Button type="primary" htmlType="submit" block size="large">
              Register
            </Button>

            <div style={{ textAlign: 'center', marginTop: 12 }}>
              <Typography.Text type="secondary">Already have an account?</Typography.Text>{' '}
              <Button type="link" onClick={() => navigate('/login')}>
                Log in
              </Button>
            </div>
          </Form>
        </Card>
      </div>
    </div>
  );
}
