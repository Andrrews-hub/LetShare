import apiClient from './client';
import type { 
  TransferRequest, 
  TransferResponse, 
  Transfer, 
  TransferAction, 
  TransferCancel 
} from '../types';

export const transfersApi = {
  // Start a new transfer
  startTransfer: async (payload: TransferRequest): Promise<TransferResponse> => {
    return apiClient.post<TransferResponse>('/transfers/start', payload);
  },

  // Get transfer by ID
  getTransfer: async (transferId: string): Promise<Transfer | null> => {
    return apiClient.get<Transfer | null>(`/transfers/${transferId}`);
  },

  // Accept incoming transfer
  acceptTransfer: async (payload: TransferAction): Promise<Transfer> => {
    return apiClient.post<Transfer>('/transfers/accept', payload);
  },

  // Reject incoming transfer
  rejectTransfer: async (payload: TransferAction): Promise<Transfer> => {
    return apiClient.post<Transfer>('/transfers/reject', payload);
  },

  // Cancel a transfer
  cancelTransfer: async (payload: TransferCancel): Promise<Transfer> => {
    return apiClient.post<Transfer>('/transfers/cancel', payload);
  },

  // Get incoming transfers for a device
  getIncomingTransfers: async (receiverDeviceId: string): Promise<Transfer[]> => {
    return apiClient.get<Transfer[]>(`/transfers/incoming/${receiverDeviceId}`);
  },

  // Get outgoing transfers for a device
  getOutgoingTransfers: async (senderDeviceId: string): Promise<Transfer[]> => {
    return apiClient.get<Transfer[]>(`/transfers/outgoing/${senderDeviceId}`);
  },
};

export default transfersApi;
