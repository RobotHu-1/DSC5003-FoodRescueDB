import { client } from './client';
import type {
  FoodBatchCreate,
  FoodBatchRead,
  FoodBatchStatus,
} from '../types';

export interface ListFoodBatchesParams {
  status?: FoodBatchStatus;
  provider_id?: number;
  available_only?: boolean;
}

export async function createFoodBatch(
  payload: FoodBatchCreate,
): Promise<FoodBatchRead> {
  const { data } = await client.post<FoodBatchRead>('/food-batches', payload);
  return data;
}

export async function listFoodBatches(
  params: ListFoodBatchesParams = {},
): Promise<FoodBatchRead[]> {
  const { data } = await client.get<FoodBatchRead[]>('/food-batches', { params });
  return data;
}

export async function getFoodBatch(batchId: number): Promise<FoodBatchRead> {
  const { data } = await client.get<FoodBatchRead>(`/food-batches/${batchId}`);
  return data;
}

export async function closeFoodBatch(batchId: number): Promise<FoodBatchRead> {
  const { data } = await client.post<FoodBatchRead>(
    `/food-batches/${batchId}/close`,
    {},
  );
  return data;
}
