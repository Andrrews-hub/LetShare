import apiClient from './client';
import type { Device, DeviceCreate } from '../types';

// Discovery endpoints
export const discoveryApi = {
  // Register this device
  register: async (payload: DeviceCreate): Promise<Device> => {
    return apiClient.post<Device>('/discovery/register', payload);
  },

  // List all registered devices
  listDevices: async (): Promise<Device[]> => {
    return apiClient.get<Device[]>('/discovery/devices');
  },
};

export default discoveryApi;
