// TypeScript mirrors of the backend Pydantic schemas (app/schemas.py).
// Enum values MUST match app/models.py exactly.

export type UserRole = 'student' | 'provider' | 'admin';
export type FoodBatchStatus = 'available' | 'exhausted' | 'closed';
export type ReservationStatus = 'reserved' | 'collected' | 'expired';

export interface UserRead {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  created_at: string;
}

export interface UserCreate {
  email: string;
  full_name: string;
  password: string;
  role: UserRole;
}

export interface LoginRequest {
  role: UserRole;
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: UserRead;
}

export interface FoodBatchRead {
  id: number;
  provider_id: number;
  title: string;
  description: string | null;
  quantity_total: number;
  quantity_available: number;
  unit: string;
  pickup_location: string;
  pickup_start: string;
  pickup_end: string;
  status: FoodBatchStatus;
  created_at: string;
  updated_at: string;
  created_by_user_id: number | null;
  acting_as_user_id: number | null;
}

export interface FoodBatchCreate {
  title: string;
  description?: string | null;
  quantity_total: number;
  unit?: string;
  pickup_location: string;
  pickup_start: string;
  pickup_end: string;
  on_behalf_of_user_id?: number | null;
}

export interface ReservationRead {
  id: number;
  food_batch_id: number;
  student_id: number;
  pickup_code: string | null;
  status: ReservationStatus;
  created_at: string;
  updated_at: string;
  collected_at: string | null;
  created_by_user_id: number | null;
  acting_as_user_id: number | null;
}

export interface ReservationCreate {
  food_batch_id: number;
}

export interface ReservationCollect {
  pickup_code: string;
}

// FastAPI error shape: { "detail": "..." }
export interface ApiError {
  detail?: string;
}
