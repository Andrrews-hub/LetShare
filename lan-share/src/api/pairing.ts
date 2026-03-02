import apiClient from './client';
import type { 
  PairingRequest, 
  PairingResponse, 
  PairingAccept, 
  PairingReject, 
  PairingStatus,
  DeviceTrustAction 
} from '../types';

export const pairingApi = {
  // Request pairing with a device
  requestPairing: async (payload: PairingRequest): Promise<PairingResponse> => {
    return apiClient.post<PairingResponse>('/pairing/request', payload);
  },

  // Accept a pairing request
  acceptPairing: async (payload: PairingAccept): Promise<PairingStatus> => {
    return apiClient.post<PairingStatus>('/pairing/accept', payload);
  },

  // Reject a pairing request
  rejectPairing: async (payload: PairingReject): Promise<PairingStatus> => {
    return apiClient.post<PairingStatus>('/pairing/reject', payload);
  },

  // Block a device
  blockDevice: async (payload: DeviceTrustAction): Promise<{ status: string; blocked: boolean; target_device_id: string }> => {
    return apiClient.post<{ status: string; blocked: boolean; target_device_id: string }>('/pairing/block', payload);
  },

  // Unblock a device
  unblockDevice: async (payload: DeviceTrustAction): Promise<{ status: string; blocked: boolean; target_device_id: string }> => {
    return apiClient.post<{ status: string; blocked: boolean; target_device_id: string }>('/pairing/unblock', payload);
  },
};

export default pairingApi;
