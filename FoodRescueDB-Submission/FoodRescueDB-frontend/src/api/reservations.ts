import { client } from './client';
import type {
  ReservationCreate,
  ReservationRead,
  ReservationStatus,
} from '../types';

export interface ListReservationsParams {
  student_id?: number;
  provider_id?: number;
  status?: ReservationStatus;
}

export async function createReservation(
  payload: ReservationCreate,
): Promise<ReservationRead> {
  const { data } = await client.post<ReservationRead>('/reservations', payload);
  return data;
}

export async function listReservations(
  params: ListReservationsParams = {},
): Promise<ReservationRead[]> {
  const { data } = await client.get<ReservationRead[]>('/reservations', {
    params,
  });
  return data;
}

export async function getReservation(
  reservationId: number,
): Promise<ReservationRead> {
  const { data } = await client.get<ReservationRead>(
    `/reservations/${reservationId}`,
  );
  return data;
}

export async function collectReservation(
  reservationId: number,
  pickupCode: string,
): Promise<ReservationRead> {
  const { data } = await client.post<ReservationRead>(
    `/reservations/${reservationId}/collect`,
    { pickup_code: pickupCode },
  );
  return data;
}
