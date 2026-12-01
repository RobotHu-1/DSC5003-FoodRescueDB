import { client } from './client';
import type {
  LoginRequest,
  LoginResponse,
  UserCreate,
  UserRead,
  UserRole,
} from '../types';

export async function healthCheck(): Promise<{ status: string }> {
  const { data } = await client.get<{ status: string }>('/health');
  return data;
}

export async function createUser(payload: UserCreate): Promise<UserRead> {
  const { data } = await client.post<UserRead>('/users', payload);
  return data;
}

export async function listUsers(role?: UserRole): Promise<UserRead[]> {
  const { data } = await client.get<UserRead[]>('/users', {
    params: role ? { role } : undefined,
  });
  return data;
}

export async function getUser(userId: number): Promise<UserRead> {
  const { data } = await client.get<UserRead>(`/users/${userId}`);
  return data;
}

export async function loginUser(payload: LoginRequest): Promise<LoginResponse> {
  const { data } = await client.post<LoginResponse>('/users/login', payload);
  return data;
}
