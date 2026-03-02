import apiClient from './client';
import type { AuditLog, AuditLogListResponse } from '../types';

export const auditApi = {
  // Get audit logs with optional filters
  getAuditLogs: async (params?: { 
    device_id?: number; 
    action_type?: string; 
    limit?: number; 
    offset?: number 
  }): Promise<AuditLogListResponse> => {
    return apiClient.get<AuditLogListResponse>('/audit/logs', { params });
  },

  // Get audit logs for a specific device
  getDeviceAuditLogs: async (deviceId: number, limit: number = 100, offset: number = 0): Promise<AuditLog[]> => {
    return apiClient.get<AuditLog[]>(`/audit/logs/device/${deviceId}`, { params: { limit, offset } });
  },

  // Get audit logs by action type
  getAuditLogsByType: async (actionType: string, limit: number = 100, offset: number = 0): Promise<AuditLog[]> => {
    return apiClient.get<AuditLog[]>(`/audit/logs/type/${actionType}`, { params: { limit, offset } });
  },

  // Export audit logs
  exportAuditLogs: async (format: 'json' | 'csv', params?: { 
    device_id?: number; 
    action_type?: string; 
    from?: string; 
    to?: string 
  }): Promise<Blob> => {
    const response = await fetch(
      `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'}/audit/export?format=${format}`, 
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(params || {}),
      }
    );
    if (!response.ok) {
      throw new Error('Failed to export audit logs');
    }
    return response.blob();
  },
};

export default auditApi;
