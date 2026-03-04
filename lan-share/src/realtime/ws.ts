import type { WebSocketEvent, WebSocketEventType } from '../types';

type EventCallback = (data: unknown) => void;

class WebSocketManager {
  private ws: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;
  private eventListeners: Map<WebSocketEventType, Set<EventCallback>> = new Map();
  private subscribedDevices: Set<string> = new Set();
  private subscribedTransfers: Set<string> = new Set();
  private deviceId: string | null = null;
  private isConnecting = false;

  private get wsUrl(): string {
    const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';
    const wsProtocol = baseUrl.startsWith('https') ? 'wss' : 'ws';
    // Remove the protocol and get the host + path
    const urlWithoutProtocol = baseUrl.replace(/^https?:\/\//, '');
    // Extract host (host:port) without the /api/v1 path if present
    const host = urlWithoutProtocol.split('/')[0];
    return `${wsProtocol}://${host}/api/v1/notifications/ws`;
  }

  connect(deviceId: string): void {
    this.deviceId = deviceId;
    
    if (this.ws?.readyState === WebSocket.OPEN || this.isConnecting) {
      return;
    }

    this.isConnecting = true;

    try {
      // Create WebSocket instance first
      this.ws = new WebSocket(this.wsUrl);
      
      // Define open handler
      const onOpen = () => {
        console.log('WebSocket connected');
        this.isConnecting = false;
        this.reconnectAttempts = 0;
        
        // Re-subscribe to previously subscribed items
        this.subscribedDevices.forEach(id => {
          this.subscribeDevice(id);
        });
        
        this.subscribedTransfers.forEach(id => {
          this.subscribeTransfer(id);
        });
      };

      // Define message handler
      const onMessage = (event: MessageEvent) => {
        try {
          const message = JSON.parse(event.data) as WebSocketEvent;
          this.handleMessage(message);
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error);
        }
      };

      // Define close handler
      const onClose = () => {
        console.log('WebSocket disconnected');
        this.isConnecting = false;
        this.attemptReconnect();
      };

      // Define error handler
      const onError = (error: Event) => {
        console.error('WebSocket error:', error);
        console.error('WebSocket URL:', this.wsUrl);
        console.error('Ready state:', this.ws?.readyState);
        this.isConnecting = false;
      };

      // Attach all event handlers BEFORE any events can fire
      this.ws.onopen = onOpen;
      this.ws.onmessage = onMessage;
      this.ws.onclose = onClose;
      this.ws.onerror = onError;
      
    } catch (error) {
      console.error('Failed to create WebSocket:', error);
      this.isConnecting = false;
      this.attemptReconnect();
    }
  }

  disconnect(): void {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.subscribedDevices.clear();
    this.subscribedTransfers.clear();
    this.reconnectAttempts = this.maxReconnectAttempts; // Prevent reconnection
  }

  private attemptReconnect(): void {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.log('Max reconnection attempts reached');
      return;
    }

    this.reconnectAttempts++;
    const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1);
    
    console.log(`Attempting to reconnect in ${delay}ms (attempt ${this.reconnectAttempts})`);
    
    setTimeout(() => {
      if (this.deviceId) {
        this.connect(this.deviceId);
      }
    }, delay);
  }

  private handleMessage(message: WebSocketEvent): void {
    const callbacks = this.eventListeners.get(message.type);
    if (callbacks) {
      callbacks.forEach(callback => callback(message.data));
    }
  }

  subscribeDevice(deviceId: string): void {
    this.subscribedDevices.add(deviceId);
    
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        action: 'subscribe_device',
        device_id: deviceId,
      }));
    }
  }

  unsubscribeDevice(deviceId: string): void {
    this.subscribedDevices.delete(deviceId);
  }

  subscribeTransfer(transferId: string): void {
    this.subscribedTransfers.add(transferId);
    
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        action: 'subscribe_transfer',
        transfer_id: transferId,
      }));
    }
  }

  unsubscribeTransfer(transferId: string): void {
    this.subscribedTransfers.delete(transferId);
    
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        action: 'unsubscribe_transfer',
        transfer_id: transferId,
      }));
    }
  }

  on(eventType: WebSocketEventType, callback: EventCallback): () => void {
    if (!this.eventListeners.has(eventType)) {
      this.eventListeners.set(eventType, new Set());
    }
    
    this.eventListeners.get(eventType)!.add(callback);
    
    // Return unsubscribe function
    return () => {
      const callbacks = this.eventListeners.get(eventType);
      if (callbacks) {
        callbacks.delete(callback);
      }
    };
  }

  off(eventType: WebSocketEventType, callback: EventCallback): void {
    const callbacks = this.eventListeners.get(eventType);
    if (callbacks) {
      callbacks.delete(callback);
    }
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }
}

export const wsManager = new WebSocketManager();
export default wsManager;
