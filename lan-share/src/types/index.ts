// Device types
export interface Device {
  id: number;
  device_id: string;
  name: string;
  ip_address: string;
  is_trusted: boolean;
  is_blocked: boolean;
}

export interface DeviceCreate {
  device_id: string;
  name: string;
  ip_address: string;
}

// Transfer types
export interface TransferFile {
  filename: string;
  mime_type: string;
  size_bytes: number;
  sha256: string;
}

export interface TransferRequest {
  sender_device_id: string;
  receiver_device_id: string;
  files: TransferFile[];
}

export interface TransferResponse {
  transfer_id: string;
  created_at: string;
}

export interface Transfer {
  transfer_id: string;
  sender_device_id: number;
  receiver_device_id: number;
  is_accepted: boolean;
  is_rejected: boolean;
  is_cancelled: boolean;
  created_at: string;
  updated_at: string;
  files: TransferFile[];
}

export interface TransferAction {
  receiver_device_id: string;
  transfer_id: string;
}

export interface TransferCancel {
  sender_device_id: string;
  transfer_id: string;
}

// Pairing types
export interface PairingRequest {
  requester_device_id: string;
  receiver_device_id: string;
  ttl_seconds?: number;
}

export interface PairingResponse {
  session_id: string;
  pin_code: string;
  expires_at: string;
}

export interface PairingAccept {
  receiver_device_id: string;
  session_id: string;
  pin_code: string;
}

export interface PairingReject {
  receiver_device_id: string;
  session_id: string;
}

export interface PairingStatus {
  session_id: string;
  is_accepted: boolean;
  is_rejected: boolean;
  expires_at: string;
}

export interface DeviceTrustAction {
  actor_device_id: string;
  target_device_id: string;
}

// File types
export interface FileRecord {
  id: number;
  device_id: number;
  filename: string;
  mime_type: string;
  size_bytes: number;
  sha256: string;
  relative_path: string;
  is_directory: boolean;
  parent_id: number | null;
  thumbnail_path: string;
  last_accessed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface FileCreate {
  device_id: number;
  filename: string;
  mime_type: string;
  size_bytes: number;
  sha256: string;
  relative_path: string;
  is_directory: boolean;
  parent_id?: number;
  thumbnail_path: string;
}

export interface FileUpdate {
  filename?: string;
  relative_path?: string;
  thumbnail_path?: string;
}

export interface FileListResponse {
  files: FileRecord[];
  total: number;
  limit: number;
  offset: number;
}

// Share types
export interface ShareLinkCreate {
  owner_device_id: number;
  file_record_id: number;
  transfer_id?: number;
  allow_download: boolean;
  allow_upload: boolean;
  password?: string;
  expires_at?: string;
  max_accesses?: number;
  title: string;
}

export interface ShareLinkUpdate {
  allow_download?: boolean;
  allow_upload?: boolean;
  expires_at?: string;
  max_accesses?: number;
  title?: string;
  is_active?: boolean;
}

export interface ShareLink {
  id: number;
  token: string;
  owner_device_id: number;
  file_record_id: number;
  transfer_id: number | null;
  allow_download: boolean;
  allow_upload: boolean;
  password_hash: string;
  expires_at: string | null;
  max_accesses: number | null;
  access_count: number;
  is_active: boolean;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ShareLinkPublic {
  id: number;
  token: string;
  file_record_id: number;
  allow_download: boolean;
  allow_upload: boolean;
  expires_at: string | null;
  title: string;
  created_at: string;
}

export interface ShareListResponse {
  links: ShareLink[];
  total: number;
  limit: number;
  offset: number;
}

// Audit types
export interface AuditLog {
  id: number;
  action_type: string;
  actor_device_id: number | null;
  target_device_id: number | null;
  reference_id: number | null;
  details: string;
  status: string;
  ip_address: string;
  created_at: string;
}

export interface AuditLogListResponse {
  logs: AuditLog[];
  total: number;
  limit: number;
  offset: number;
}

// Chunk types
export interface ChunkInit {
  uploader_device_id: string;
  transfer_id: string;
  transfer_file_db_id: number;
  filename: string;
  total_bytes: number;
  chunk_size: number;
  total_chunks: number;
  expected_sha256?: string;
}

export interface ChunkInitResponse {
  session_id: string;
  total_chunks: number;
}

export interface ChunkUploadResponse {
  session_id: string;
  chunk_index: number;
  received: boolean;
}

// Settings types
export interface Settings {
  device_name: string;
  download_folder: string;
  auto_accept: boolean;
  encryption_enabled: boolean;
  theme: 'light' | 'dark' | 'system';
}

// WebSocket event types
export type WebSocketEventType = 
  | 'TRANSFER_PROGRESS'
  | 'TRANSFER_COMPLETE'
  | 'TRANSFER_FAILED'
  | 'INCOMING_TRANSFER'
  | 'PAIRING_REQUEST'
  | 'DEVICE_ONLINE'
  | 'DEVICE_OFFLINE';

export interface WebSocketEvent {
  type: WebSocketEventType;
  data: unknown;
}

// API Error
export interface ApiError {
  message: string;
  status_code: number;
  details?: unknown;
}
