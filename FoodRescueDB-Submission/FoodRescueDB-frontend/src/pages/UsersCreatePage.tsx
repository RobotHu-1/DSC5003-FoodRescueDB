import { useState } from 'react';
import { App, Button, Card, Col, Form, Input, Row, Select, Space } from 'antd';
import { useNavigate } from 'react-router-dom';
import { createUser } from '../api/users';
import { getErrorMessage } from '../api/client';
import { NON_ADMIN_ROLE_OPTIONS } from '../constants';
import type { UserCreate } from '../types';

export default function UsersCreatePage() {
  const { message } = App.useApp();
  const navigate = useNavigate();
  const [form] = Form.useForm<UserCreate>();
  const [submitting, setSubmitting] = useState(false);

  const onFinish = async (values: UserCreate) => {
    setSubmitting(true);
    try {
      const created = await createUser(values);
      message.success(`User created with id ${created.id}`);
      form.resetFields();
    } catch (err) {
      message.error(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Row justify="center">
      <Col xs={24} md={20} lg={16}>
        <Card style={{ maxWidth: 660, margin: '0 auto' }}>
          <Form<UserCreate>
            form={form}
            layout="vertical"
            onFinish={onFinish}
            initialValues={{ role: 'student' }}
          >
            <Form.Item
              name="email"
              label="Email"
              rules={[{ required: true, type: 'email', message: 'Enter a valid email' }]}
            >
              <Input placeholder="student@example.com" />
            </Form.Item>

            <Form.Item
              name="full_name"
              label="Full name"
              rules={[{ required: true, message: 'Full name is required' }]}
            >
              <Input placeholder="Jane Doe" />
            </Form.Item>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  name="password"
                  label="Password"
                  rules={[{ required: true, min: 8, message: 'At least 8 characters' }]}
                >
                  <Input.Password placeholder="min 8 chars" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="role" label="Role" rules={[{ required: true }]}>
                  <Select options={NON_ADMIN_ROLE_OPTIONS} />
                </Form.Item>
              </Col>
            </Row>

            <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
              <Button onClick={() => navigate('/users/list')}>Cancel</Button>
              <Button
                type="primary"
                htmlType="submit"
                loading={submitting}
                size="large"
              >
                Register
              </Button>
            </Space>
          </Form>
        </Card>
      </Col>
    </Row>
  );
}
