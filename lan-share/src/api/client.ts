import type { ApiError } from '../types';

// Default to localhost for development, but can be overridden via environment variable
// For LAN access, set VITE_API_BASE_URL=http://<YOUR-LAN-IP>:8000/api/v1
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1';

// Request timeout in milliseconds
const REQUEST_TIMEOUT = 10000;

// Retry configuration
const DEFAULT_MAX_RETRIES = 3;
const DEFAULT_RETRY_DELAY = 1000; // Base delay in ms
const DEFAULT_RETRY_MULTIPLIER = 2; // Exponential backoff multiplier

export interface RequestOptions extends RequestInit {
  params?: Record<string, string | number | boolean | undefined>;
  timeout?: number;
  retries?: number;
  retryDelay?: number;
  retryMultiplier?: number;
}

class ApiClient {
  private baseUrl: string;
  private token: string | null = null;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
    console.log(`[ApiClient] Initialized with base URL: ${this.baseUrl}`);
  }

  setToken(token: string | null) {
    this.token = token;
  }

  getBaseUrl(): string {
    return this.baseUrl;
  }

  private buildUrl(endpoint: string, params?: Record<string, string | number | boolean | undefined>): string {
    const url = new URL(`${this.baseUrl}${endpoint}`);
    if (params) {
      Object.entries(params).forEach(([key, value]) => {
        if (value !== undefined) {
          url.searchParams.append(key, String(value));
        }
      });
    }
    return url.toString();
  }

  private getHeaders(): HeadersInit {
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
    };
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }
    return headers;
  }

  /**
   * Creates an AbortController with timeout for fetch requests
   */
  private createTimeoutAbortController(timeout: number): { controller: AbortController; timeoutId: ReturnType<typeof setTimeout> } {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => {
      console.error(`[ApiClient] Request timeout after ${timeout}ms`);
      controller.abort();
    }, timeout);
    return { controller, timeoutId };
  }

  /**
   * Enhanced fetch with timeout and better error logging
   */
  private async fetchWithTimeout(url: string, options: RequestInit, timeout: number): Promise<Response> {
    if (timeout > 0) {
      const { controller, timeoutId } = this.createTimeoutAbortController(timeout);
      try {
        const response = await fetch(url, {
          ...options,
          signal: controller.signal,
        });
        clearTimeout(timeoutId);
        return response;
      } catch (error) {
        clearTimeout(timeoutId);
        if (error instanceof Error && error.name === 'AbortError') {
          throw new Error(`Request timeout: ${timeout}ms exceeded for ${url}`);
        }
        throw error;
      }
    }
    return fetch(url, options);
  }

  /**
   * Check if an error is retryable (network error, timeout, or 5xx server error)
   */
  private isRetryableError(error: unknown, response?: Response): boolean {
    // Network errors (Failed to fetch, CORS errors, etc.)
    if (error instanceof TypeError && error.message === 'Failed to fetch') {
      return true;
    }
    
    // Timeout errors
    if (error instanceof Error && error.message.includes('timeout')) {
      return true;
    }
    
    // Server errors (5xx)
    if (response && response.status >= 500 && response.status < 600) {
      return true;
    }
    
    return false;
  }

  /**
   * Sleep utility for retry delays
   */
  private sleep(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  /**
   * Fetch with retry logic and exponential backoff
   */
  private async fetchWithRetry<T>(
    method: string,
    url: string,
    options: RequestInit,
    timeout: number,
    maxRetries: number = DEFAULT_MAX_RETRIES,
    retryDelay: number = DEFAULT_RETRY_DELAY,
    retryMultiplier: number = DEFAULT_RETRY_MULTIPLIER
  ): Promise<T> {
    let lastError: unknown;
    let lastResponse: Response | undefined;
    
    for (let attempt = 0; attempt <= maxRetries; attempt++) {
      try {
        // Make the request
        const response = await this.fetchWithTimeout(url, {
          ...options,
          method,
        }, timeout);
        
        // Check if response is ok
        if (response.ok) {
          return this.handleResponse<T>(response);
        }
        
        // If not retryable error, throw immediately
        if (!this.isRetryableError(new Error(), response)) {
          return this.handleResponse<T>(response);
        }
        
        // Store response for error handling
        lastResponse = response;
        lastError = await this.parseError(response);
        
        // Don't retry on last attempt
        if (attempt < maxRetries) {
          const delay = retryDelay * Math.pow(retryMultiplier, attempt);
          console.log(`[ApiClient] Retry ${attempt + 1}/${maxRetries} after ${delay}ms for ${method} ${url}`);
          await this.sleep(delay);
        }
      } catch (error) {
        lastError = error;
        
        // Check if we should retry
        if (!this.isRetryableError(error, lastResponse)) {
          throw error;
        }
        
        // Don't retry on last attempt
        if (attempt < maxRetries) {
          const delay = retryDelay * Math.pow(retryMultiplier, attempt);
          console.log(`[ApiClient] Retry ${attempt + 1}/${maxRetries} after ${delay}ms for ${method} ${url}`, error);
          await this.sleep(delay);
        }
      }
    }
    
    // All retries exhausted
    console.error(`[ApiClient] All ${maxRetries} retries exhausted for ${method} ${url}`);
    throw lastError;
  }

  /**
   * Health check - pings the backend to verify connectivity
   */
  async checkHealth(): Promise<{ healthy: boolean; message: string }> {
    try {
      const healthUrl = this.baseUrl.replace('/api/v1', '') + '/health';
      const response = await fetch(healthUrl, {
        method: 'GET',
        headers: this.getHeaders(),
        signal: AbortSignal.timeout(5000),
      });
      
      if (response.ok) {
        return { healthy: true, message: 'Connected to server' };
      }
      
      return { healthy: false, message: `Server returned status ${response.status}` };
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      
      // Check for specific network errors
      if (errorMessage === 'Failed to fetch') {
        return { healthy: false, message: 'Cannot reach server - backend may be offline' };
      }
      if (errorMessage.includes('timeout') || errorMessage.includes('AbortError')) {
        return { healthy: false, message: 'Server connection timeout' };
      }
      
      return { healthy: false, message: errorMessage };
    }
  }

  async get<T>(endpoint: string, options?: RequestOptions): Promise<T> {
    const timeout = options?.timeout || REQUEST_TIMEOUT;
    const maxRetries = options?.retries ?? DEFAULT_MAX_RETRIES;
    const retryDelay = options?.retryDelay ?? DEFAULT_RETRY_DELAY;
    const retryMultiplier = options?.retryMultiplier ?? DEFAULT_RETRY_MULTIPLIER;
    const url = this.buildUrl(endpoint, options?.params);
    
    console.log(`[ApiClient] GET ${url} (retries: ${maxRetries})`);
    
    try {
      return await this.fetchWithRetry<T>('GET', url, {
        headers: this.getHeaders(),
        ...options,
      }, timeout, maxRetries, retryDelay, retryMultiplier);
    } catch (error) {
      console.error(`[ApiClient] GET Error for ${endpoint}:`, error);
      throw error;
    }
  }

  async post<T>(endpoint: string, data?: unknown, options?: RequestOptions): Promise<T> {
    const timeout = options?.timeout || REQUEST_TIMEOUT;
    const maxRetries = options?.retries ?? DEFAULT_MAX_RETRIES;
    const retryDelay = options?.retryDelay ?? DEFAULT_RETRY_DELAY;
    const retryMultiplier = options?.retryMultiplier ?? DEFAULT_RETRY_MULTIPLIER;
    const url = this.buildUrl(endpoint, options?.params);
    
    console.log(`[ApiClient] POST ${url} (retries: ${maxRetries})`);
    
    try {
      return await this.fetchWithRetry<T>('POST', url, {
        headers: this.getHeaders(),
        body: data ? JSON.stringify(data) : undefined,
        ...options,
      }, timeout, maxRetries, retryDelay, retryMultiplier);
    } catch (error) {
      console.error(`[ApiClient] POST Error for ${endpoint}:`, error);
      throw error;
    }
  }

  async put<T>(endpoint: string, data?: unknown, options?: RequestOptions): Promise<T> {
    const timeout = options?.timeout || REQUEST_TIMEOUT;
    const maxRetries = options?.retries ?? DEFAULT_MAX_RETRIES;
    const retryDelay = options?.retryDelay ?? DEFAULT_RETRY_DELAY;
    const retryMultiplier = options?.retryMultiplier ?? DEFAULT_RETRY_MULTIPLIER;
    const url = this.buildUrl(endpoint, options?.params);
    
    console.log(`[ApiClient] PUT ${url} (retries: ${maxRetries})`);
    
    try {
      return await this.fetchWithRetry<T>('PUT', url, {
        headers: this.getHeaders(),
        body: data ? JSON.stringify(data) : undefined,
        ...options,
      }, timeout, maxRetries, retryDelay, retryMultiplier);
    } catch (error) {
      console.error(`[ApiClient] PUT Error for ${endpoint}:`, error);
      throw error;
    }
  }

  async patch<T>(endpoint: string, data?: unknown, options?: RequestOptions): Promise<T> {
    const timeout = options?.timeout || REQUEST_TIMEOUT;
    const maxRetries = options?.retries ?? DEFAULT_MAX_RETRIES;
    const retryDelay = options?.retryDelay ?? DEFAULT_RETRY_DELAY;
    const retryMultiplier = options?.retryMultiplier ?? DEFAULT_RETRY_MULTIPLIER;
    const url = this.buildUrl(endpoint, options?.params);
    
    console.log(`[ApiClient] PATCH ${url} (retries: ${maxRetries})`);
    
    try {
      return await this.fetchWithRetry<T>('PATCH', url, {
        headers: this.getHeaders(),
        body: data ? JSON.stringify(data) : undefined,
        ...options,
      }, timeout, maxRetries, retryDelay, retryMultiplier);
    } catch (error) {
      console.error(`[ApiClient] PATCH Error for ${endpoint}:`, error);
      throw error;
    }
  }

  async delete<T>(endpoint: string, options?: RequestOptions): Promise<T> {
    const timeout = options?.timeout || REQUEST_TIMEOUT;
    const maxRetries = options?.retries ?? DEFAULT_MAX_RETRIES;
    const retryDelay = options?.retryDelay ?? DEFAULT_RETRY_DELAY;
    const retryMultiplier = options?.retryMultiplier ?? DEFAULT_RETRY_MULTIPLIER;
    const url = this.buildUrl(endpoint, options?.params);
    
    console.log(`[ApiClient] DELETE ${url} (retries: ${maxRetries})`);
    
    try {
      return await this.fetchWithRetry<T>('DELETE', url, {
        headers: this.getHeaders(),
        ...options,
      }, timeout, maxRetries, retryDelay, retryMultiplier);
    } catch (error) {
      console.error(`[ApiClient] DELETE Error for ${endpoint}:`, error);
      throw error;
    }
  }

  // File upload with progress
  async uploadFile<T>(
    endpoint: string,
    file: File,
    additionalData?: Record<string, string>,
    onProgress?: (progress: number) => void
  ): Promise<T> {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      const formData = new FormData();
      formData.append('file', file);
      
      if (additionalData) {
        Object.entries(additionalData).forEach(([key, value]) => {
          formData.append(key, value);
        });
      }

      xhr.open('POST', this.buildUrl(endpoint));

      if (this.token) {
        xhr.setRequestHeader('Authorization', `Bearer ${this.token}`);
      }

      xhr.upload.addEventListener('progress', (event) => {
        if (event.lengthComputable && onProgress) {
          const progress = Math.round((event.loaded / event.total) * 100);
          onProgress(progress);
        }
      });

      xhr.addEventListener('load', () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            resolve(JSON.parse(xhr.responseText));
          } catch {
            resolve(xhr.responseText as T);
          }
        } else {
          reject(this.parseErrorXHR(xhr));
        }
      });

      xhr.addEventListener('error', () => {
        reject(this.parseErrorXHR(xhr));
      });

      xhr.send(formData);
    });
  }

  // Chunk upload
  async uploadChunk<T>(
    endpoint: string,
    chunk: Blob,
    chunkIndex: number,
    totalChunks: number,
    transferId: string,
    sessionId: string,
    onProgress?: (progress: number) => void
  ): Promise<T> {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      const formData = new FormData();
      formData.append('chunk', chunk);
      formData.append('chunk_index', String(chunkIndex));
      formData.append('total_chunks', String(totalChunks));
      formData.append('transfer_id', transferId);
      formData.append('session_id', sessionId);

      xhr.open('PUT', this.buildUrl(endpoint));

      if (this.token) {
        xhr.setRequestHeader('Authorization', `Bearer ${this.token}`);
      }

      xhr.upload.addEventListener('progress', (event) => {
        if (event.lengthComputable && onProgress) {
          const progress = Math.round((event.loaded / event.total) * 100);
          onProgress(progress);
        }
      });

      xhr.addEventListener('load', () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            resolve(JSON.parse(xhr.responseText));
          } catch {
            resolve(xhr.responseText as T);
          }
        } else {
          reject(this.parseErrorXHR(xhr));
        }
      });

      xhr.addEventListener('error', () => {
        reject(this.parseErrorXHR(xhr));
      });

      xhr.send(formData);
    });
  }

  private handleResponse<T>(response: Response): Promise<T> {
    if (!response.ok) {
      const error = this.parseError(response);
      return Promise.reject(error);
    }
    
    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      return response.json();
    }
    return response.text() as Promise<T>;
  }

  private parseError(response: Response): ApiError {
    const status = response.status;
    let message = `HTTP Error: ${status}`;
    let details: unknown;

    try {
      const contentType = response.headers.get('content-type');
      if (contentType?.includes('application/json')) {
        response.json().then((body) => {
          message = body.detail || body.message || message;
          details = body;
        }).catch(() => {});
      }
    } catch {
      // Ignore parsing errors
    }

    return {
      message,
      status_code: status,
      details,
    };
  }

  private parseErrorXHR(xhr: XMLHttpRequest): ApiError {
    const status = xhr.status;
    let message = `HTTP Error: ${status}`;
    let details: unknown;

    try {
      if (xhr.responseText) {
        const body = JSON.parse(xhr.responseText);
        message = body.detail || body.message || message;
        details = body;
      }
    } catch {
      // Ignore parsing errors
    }

    return {
      message,
      status_code: status,
      details,
    };
  }
}

export const apiClient = new ApiClient();
export default apiClient;
