import { useEffect, useState } from 'react';
import type { Dayjs } from 'dayjs';
import {
  App,
  Button,
  Card,
  Col,
  DatePicker,
  Form,
  Input,
  InputNumber,
  Row,
  Select,
  Space,
} from 'antd';
import { useNavigate } from 'react-router-dom';
import { createFoodBatch } from '../api/foodBatches';
import { listUsers } from '../api/users';
import { getErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import type { FoodBatchCreate, UserRead } from '../types';

interface BatchFormValues {
  title: string;
  description?: string;
  quantity_total: number;
  unit: string;
  pickup_location: string;
  pickup_start: Dayjs;
  pickup_end: Dayjs;
  on_behalf_of_user_id?: number;
}

export default function BatchesCreatePage() {
  const { message } = App.useApp();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [form] = Form.useForm<BatchFormValues>();
  const [submitting, setSubmitting] = useState(false);
  const [providers, setProviders] = useState<UserRead[]>([]);

  const isAdmin = user?.role === 'admin';

  useEffect(() => {
    if (isAdmin) {
      listUsers('provider')
        .then(setProviders)
        .catch(() => {});
    }
  }, [isAdmin]);

  const onFinish = async (values: BatchFormValues) => {
    setSubmitting(true);
    try {
      const payload: FoodBatchCreate = {
        title: values.title,
        description: values.description || null,
        quantity_total: values.quantity_total,
        unit: values.unit,
        pickup_location: values.pickup_location,
        pickup_start: values.pickup_start.toISOString(),
        pickup_end: values.pickup_end.toISOString(),
        on_behalf_of_user_id: values.on_behalf_of_user_id ?? null,
      };
      const created = await createFoodBatch(payload);
      message.success(`Food batch created with id ${created.id}`);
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
          <Form<BatchFormValues>
            form={form}
            layout="vertical"
            onFinish={onFinish}
            initialValues={{ unit: 'serving', quantity_total: 10 }}
          >
            {isAdmin && (
              <Form.Item
                name="on_behalf_of_user_id"
                label="Act as (provider)"
                tooltip="Select the provider who will verify collection"
                rules={[{ required: true, message: 'Select a provider' }]}
              >
                <Select
                  allowClear
                  placeholder="Select a provider"
                  options={providers.map((p) => ({
                    value: p.id,
                    label: `${p.full_name} (${p.email})`,
                  }))}
                />
              </Form.Item>
            )}

            <Form.Item
              name="title"
              label="Title"
              rules={[{ required: true, message: 'Title is required' }]}
            >
              <Input />
            </Form.Item>

            <Form.Item name="description" label="Description">
              <Input.TextArea rows={3} />
            </Form.Item>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  name="quantity_total"
                  label="Quantity total"
                  rules={[{ required: true, message: 'Required' }]}
                >
                  <InputNumber min={1} max={100000} style={{ width: '100%' }} />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="unit" label="Unit">
                  <Input />
                </Form.Item>
              </Col>
            </Row>

            <Form.Item
              name="pickup_location"
              label="Pickup location"
              rules={[{ required: true, message: 'Location is required' }]}
            >
              <Input />
            </Form.Item>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  name="pickup_start"
                  label="Pickup start"
                  rules={[{ required: true, message: 'Required' }]}
                >
                  <DatePicker showTime style={{ width: '100%' }} />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item
                  name="pickup_end"
                  label="Pickup end"
                  rules={[{ required: true, message: 'Required' }]}
                >
                  <DatePicker showTime style={{ width: '100%' }} />
                </Form.Item>
              </Col>
            </Row>

            <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
              <Button onClick={() => navigate('/batches/list')}>Cancel</Button>
              <Button
                type="primary"
                htmlType="submit"
                loading={submitting}
                size="large"
              >
                Publish
              </Button>
            </Space>
          </Form>
        </Card>
      </Col>
    </Row>
  );
}
