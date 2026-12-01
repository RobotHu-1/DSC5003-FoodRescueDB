import { useState } from 'react';
import {
  App,
  Button,
  Card,
  Col,
  Form,
  InputNumber,
  Modal,
  Row,
  Space,
  Typography,
} from 'antd';
import { useNavigate } from 'react-router-dom';
import { createReservation } from '../api/reservations';
import { getErrorMessage } from '../api/client';
import type { ReservationCreate, ReservationRead } from '../types';

export default function ReservationsCreatePage() {
  const { message } = App.useApp();
  const navigate = useNavigate();
  const [form] = Form.useForm<ReservationCreate>();
  const [submitting, setSubmitting] = useState(false);
  const [created, setCreated] = useState<ReservationRead | null>(null);

  const onFinish = async (values: ReservationCreate) => {
    setSubmitting(true);
    try {
      const payload: ReservationCreate = {
        food_batch_id: values.food_batch_id,
      };
      const r = await createReservation(payload);
      setCreated(r);
      form.resetFields();
    } catch (err) {
      message.error(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <>
      <Row justify="center">
        <Col xs={24} md={20} lg={16}>
          <Card style={{ maxWidth: 660, margin: '0 auto' }}>
            <Form<ReservationCreate>
              form={form}
              layout="vertical"
              onFinish={onFinish}
            >
              <Form.Item
                name="food_batch_id"
                label="Food batch ID"
                rules={[{ required: true, message: 'Required' }]}
              >
                <InputNumber min={1} style={{ width: '100%' }} />
              </Form.Item>

              <Typography.Paragraph type="secondary">
                Each reservation is one portion. You will get a pickup code to
                show at pickup.
              </Typography.Paragraph>

              <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
                <Button onClick={() => navigate('/reservations/list')}>
                  Cancel
                </Button>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={submitting}
                  size="large"
                >
                  Reserve
                </Button>
              </Space>
            </Form>
          </Card>
        </Col>
      </Row>

      <Modal
        title="Reservation successful"
        open={created != null}
        footer={null}
        onCancel={() => setCreated(null)}
      >
        <Typography.Paragraph>Your pickup code:</Typography.Paragraph>
        <Typography.Title
          level={2}
          style={{ textAlign: 'center', letterSpacing: 6 }}
        >
          {created?.pickup_code}
        </Typography.Title>
        <Typography.Paragraph type="secondary">
          Show this code to the provider when you pick up the food.
        </Typography.Paragraph>
      </Modal>
    </>
  );
}
