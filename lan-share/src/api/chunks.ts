import apiClient from './client';
import type { ChunkInit, ChunkInitResponse, ChunkUploadResponse } from '../types';

export const chunksApi = {
  // Initialize chunk upload
  initChunk: async (payload: ChunkInit): Promise<ChunkInitResponse> => {
    return apiClient.post<ChunkInitResponse>('/chunks/init', payload);
  },

  // Upload a chunk
  uploadChunk: async (
    transferId: string,
    chunkIndex: number,
    chunk: Blob,
    totalChunks: number,
    sessionId: string,
    onProgress?: (progress: number) => void
  ): Promise<ChunkUploadResponse> => {
    return apiClient.uploadChunk<ChunkUploadResponse>(
      `/chunks/${transferId}/${chunkIndex}`,
      chunk,
      chunkIndex,
      totalChunks,
      transferId,
      sessionId,
      onProgress
    );
  },

  // Get missing chunks
  getMissingChunks: async (sessionId: string): Promise<{ session_id: string; missing: number[] }> => {
    return apiClient.get<{ session_id: string; missing: number[] }>(`/chunks/missing/${sessionId}`);
  },

  // Finalize chunk upload
  finalizeChunk: async (sessionId: string): Promise<{ session_id: string; finalized: boolean; file_path: string; sha256: string }> => {
    return apiClient.post<{ session_id: string; finalized: boolean; file_path: string; sha256: string }>(`/chunks/finalize/${sessionId}`);
  },
};

export default chunksApi;
