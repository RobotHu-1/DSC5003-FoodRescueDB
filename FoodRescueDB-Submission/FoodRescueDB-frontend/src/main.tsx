import React from 'react';
import ReactDOM from 'react-dom/client';
import { RouterProvider } from 'react-router-dom';
import { App as AntdApp, ConfigProvider, theme } from 'antd';
import { AuthProvider } from './auth/AuthContext';
import { router } from './router';
import './styles/global.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ConfigProvider
      theme={{
        algorithm: theme.darkAlgorithm,
        token: {
          colorPrimary: '#4ade80',
          colorInfo: '#4ade80',
          colorBgBase: '#0d0d0d',
          colorBgContainer: '#1e1e1e',
          colorBgElevated: '#242424',
          colorBgLayout: '#0d0d0d',
          colorBorder: '#2e2e2e',
          borderRadius: 10,
          fontFamily:
            "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
        },
        components: {
          Table: {
            fontSize: 16,
            cellPaddingBlockSM: 14,
            cellPaddingInlineSM: 14,
            headerBg: '#1e1e1e',
            headerColor: '#a0a0a0',
            borderColor: '#2e2e2e',
          },
          Switch: {
            colorPrimary: '#4ade80',
          },
          Input: { controlHeight: 44 },
          InputNumber: { controlHeight: 44 },
          Select: { controlHeight: 44 },
          DatePicker: { controlHeight: 44 },
        },
      }}
    >
      <AntdApp>
        <AuthProvider>
          <RouterProvider router={router} />
        </AuthProvider>
      </AntdApp>
    </ConfigProvider>
  </React.StrictMode>,
);
