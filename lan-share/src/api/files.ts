import apiClient from './client';
import type { FileRecord, FileCreate, FileUpdate, FileListResponse } from '../types';

export const filesApi = {
  // Create a file record
  createFile: async (payload: FileCreate): Promise<FileRecord> => {
    return apiClient.post<FileRecord>('/files', payload);
  },

  // Get a file by ID
  getFile: async (fileId: number): Promise<FileRecord> => {
    return apiClient.get<FileRecord>(`/files/${fileId}`);
  },

  // Update a file
  updateFile: async (fileId: number, payload: FileUpdate): Promise<FileRecord> => {
    return apiClient.put<FileRecord>(`/files/${fileId}`, payload);
  },

  // Delete a file
  deleteFile: async (fileId: number): Promise<void> => {
    return apiClient.delete<void>(`/files/${fileId}`);
  },

  // List files
  listFiles: async (params?: { limit?: number; offset?: number; parent_id?: number }): Promise<FileListResponse> => {
    return apiClient.get<FileListResponse>('/files', { params });
  },

  // Search files
  searchFiles: async (query: string, limit: number = 50): Promise<FileListResponse> => {
    return apiClient.get<FileListResponse>('/files/search', { params: { query, limit } });
  },

  // Browse files in a directory
  browseFiles: async (parentId?: number, limit: number = 100, offset: number = 0): Promise<FileListResponse> => {
    return apiClient.get<FileListResponse>('/files/browse', { params: { parent_id: parentId, limit, offset } });
  },

  // Download a file
  downloadFile: async (fileId: number): Promise<Blob> => {
    const response = await fetch(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'}/files/download/${fileId}`);
    if (!response.ok) {
      throw new Error('Failed to download file');
    }
    return response.blob();
  },
};

export default filesApi;
