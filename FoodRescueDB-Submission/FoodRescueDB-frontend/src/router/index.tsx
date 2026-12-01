import { createBrowserRouter, Navigate } from 'react-router-dom';
import App from '../App';
import { RequireAuth, RequireRole } from '../auth/RequireAuth';
import Dashboard from '../pages/Dashboard';
import LoginPage from '../pages/LoginPage';
import RegisterPage from '../pages/RegisterPage';
import ResetPasswordPage from '../pages/ResetPasswordPage';
import UsersCreatePage from '../pages/UsersCreatePage';
import UsersListPage from '../pages/UsersListPage';
import BatchesCreatePage from '../pages/BatchesCreatePage';
import BatchesListPage from '../pages/BatchesListPage';
import ReservationsCreatePage from '../pages/ReservationsCreatePage';
import ReservationsListPage from '../pages/ReservationsListPage';

export const router = createBrowserRouter([
  { path: '/login', element: <LoginPage /> },
  { path: '/register', element: <RegisterPage /> },
  { path: '/reset-password', element: <ResetPasswordPage /> },
  {
    path: '/',
    element: (
      <RequireAuth>
        <App />
      </RequireAuth>
    ),
    children: [
      { index: true, element: <Navigate to="/dashboard" replace /> },
      { path: 'dashboard', element: <Dashboard /> },

      { path: 'users', element: <Navigate to="/users/list" replace /> },
      {
        path: 'users/list',
        element: (
          <RequireRole roles={['admin']}>
            <UsersListPage />
          </RequireRole>
        ),
      },
      {
        path: 'users/create',
        element: (
          <RequireRole roles={['admin']}>
            <UsersCreatePage />
          </RequireRole>
        ),
      },

      { path: 'batches', element: <Navigate to="/batches/list" replace /> },
      { path: 'batches/list', element: <BatchesListPage /> },
      {
        path: 'batches/create',
        element: (
          <RequireRole roles={['provider', 'admin']}>
            <BatchesCreatePage />
          </RequireRole>
        ),
      },

      { path: 'reservations', element: <Navigate to="/reservations/list" replace /> },
      { path: 'reservations/list', element: <ReservationsListPage /> },
      {
        path: 'reservations/create',
        element: (
          <RequireRole roles={['student']}>
            <ReservationsCreatePage />
          </RequireRole>
        ),
      },
    ],
  },
  { path: '*', element: <Navigate to="/" replace /> },
]);
