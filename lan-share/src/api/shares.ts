import apiClient from './client';
import type { ShareLinkCreate, ShareLinkUpdate, ShareLink, ShareListResponse } from '../types';

export const sharesApi = {
  // Create a share link
  createShareLink: async (payload: ShareLinkCreate): Promise<{ id: number; token: string }> => {
    return apiClient.post<{ id: number; token: string }>('/shares', payload);
  },

  // Access a share link (public)
  accessShareLink: async (token: string, password?: string): Promise<{ file_id: number; filename: string; size_bytes: number }> => {
    return apiClient.get<{ file_id: number; filename: string; size_bytes: number }>(`/shares/access/${token}`, { 
      params: { password } 
    });
  },

  // List share links for a device
  listShareLinks: async (deviceId: number, limit: number = 100, offset: number = 0): Promise<ShareListResponse> => {
    return apiClient.get<ShareListResponse>(`/shares/device/${deviceId}`, { params: { limit, offset } });
  },

  // Get share link details
  getShareLink: async (shareId: number): Promise<ShareLink> => {
    return apiClient.get<ShareLink>(`/shares/${shareId}`);
  },

  // Update a share link
  updateShareLink: async (shareId: number, payload: ShareLinkUpdate): Promise<ShareLink> => {
    return apiClient.patch<ShareLink>(`/shares/${shareId}`, payload);
  },

  // Delete a share link
  deleteShareLink: async (shareId: number, ownerDeviceId: number): Promise<void> => {
    return apiClient.delete<void>(`/shares/${shareId}`, { params: { owner_device_id: ownerDeviceId } });
  },

  // Download via share link
  downloadShareLink: async (token: string): Promise<Blob> => {
    const response = await fetch(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'}/shares/${token}/download`);
    if (!response.ok) {
      throw new Error('Failed to download file');
    }
    return response.blob();
  },
};

export default sharesApi;
