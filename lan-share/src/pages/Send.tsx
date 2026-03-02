import { useState, useRef, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Skeleton } from '../components/ui/Skeleton';
import {
    UploadCloud,
    FileText,
    Image as ImageIcon,
    Film,
    Folder,
    X,
    Lock,
    Clock,
    Settings,
    Smartphone,
    ChevronDown,
    Loader2
} from 'lucide-react';
import { discoveryApi, transfersApi } from '../api';
import { wsManager } from '../realtime/ws';
import type { Device } from '../types';
import './Send.css';

interface QueuedFile extends File {
    id?: string;
}

export function Send() {
    const location = useLocation();
    const navigate = useNavigate();
    const [dragActive, setDragActive] = useState(false);
    const [filesQueue, setFilesQueue] = useState<QueuedFile[]>([]);
    const [devices, setDevices] = useState<Device[]>([]);
    const [selectedDevice, setSelectedDevice] = useState<Device | null>(null);
    const [loading, setLoading] = useState(true);
    const [isSending, setIsSending] = useState(false);
    const [encryptionEnabled, setEncryptionEnabled] = useState(true);
    const fileInputRef = useRef<HTMLInputElement>(null);

    // Get device ID from localStorage
    const getDeviceId = (): string => {
        let deviceId = localStorage.getItem('device_id');
        if (!deviceId) {
            deviceId = `device-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
            localStorage.setItem('device_id', deviceId);
        }
        return deviceId;
    };

    const deviceId = getDeviceId();

    useEffect(() => {
        fetchDevices();

        // Check for files dropped globally onto the layout
        if (location.state?.droppedFiles) {
            const incomingFiles = location.state.droppedFiles as File[];
            setFilesQueue(prev => [...prev, ...incomingFiles.map((f, i) => Object.assign(f, { id: `dropped-${Date.now()}-${i}` }))]);
            window.history.replaceState({}, document.title);
        }

        // Check for pre-selected device from navigation
        if (location.state?.selectedDevice) {
            setSelectedDevice(location.state.selectedDevice as Device);
        }

        // Connect to WebSocket
        wsManager.connect(deviceId);

        return () => {
            wsManager.disconnect();
        };
    }, [location.state]);

    const fetchDevices = async () => {
        setLoading(true);
        try {
            const data = await discoveryApi.listDevices();
            // Filter to only trusted devices
            const trusted = data.filter(d => d.is_trusted && !d.is_blocked);
            setDevices(trusted);
            
            // Set first device as selected if none selected
            if (!selectedDevice && trusted.length > 0) {
                setSelectedDevice(trusted[0]);
            }
        } catch (err) {
            console.error('Error fetching devices:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleDrag = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            const newFiles = Array.from(e.dataTransfer.files).map((f, i) => Object.assign(f, { id: `dropped-${Date.now()}-${i}` }));
            setFilesQueue(prev => [...prev, ...newFiles]);
        }
    };

    const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files.length > 0) {
            const newFiles = Array.from(e.target.files).map((f, i) => Object.assign(f, { id: `selected-${Date.now()}-${i}` }));
            setFilesQueue(prev => [...prev, ...newFiles]);
        }
    };

    const removeFile = (index: number) => {
        setFilesQueue(prev => prev.filter((_, i) => i !== index));
    };

    const formatBytes = (bytes: number) => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    };

    const getTotalSize = (): number => {
        return filesQueue.reduce((acc, file) => acc + file.size, 0);
    };

    const handleSend = async () => {
        if (!selectedDevice || filesQueue.length === 0) return;

        setIsSending(true);
        try {
            // Start a transfer
            const files = filesQueue.map(file => ({
                filename: file.name,
                mime_type: file.type || 'application/octet-stream',
                size_bytes: file.size,
                sha256: '', // Will be calculated by backend
            }));

            const transfer = await transfersApi.startTransfer({
                sender_device_id: deviceId,
                receiver_device_id: selectedDevice.device_id,
                files,
            });

            // Navigate to transfers page to see progress
            navigate('/transfers', { state: { transferId: transfer.transfer_id } });
        } catch (err) {
            console.error('Error starting transfer:', err);
        } finally {
            setIsSending(false);
        }
    };

    const getFileIcon = (file: File) => {
        const type = file.type;
        if (type.startsWith('image/')) return <ImageIcon size={20} />;
        if (type.startsWith('video/')) return <Film size={20} />;
        if (type.includes('pdf') || type.includes('document')) return <FileText size={20} />;
        return <FileText size={20} />;
    };

    return (
        <div className="page-container animate-fade-in">
            <div className="page-header">
                <div>
                    <h2>Send Files</h2>
                    <p className="text-secondary">Securely send files to devices on your network</p>
                </div>
            </div>

            <div className="send-layout">
                <div className="send-main">
                    <Card className="drop-zone-card">
                        <CardContent>
                            <div
                                className={`drop-zone ${dragActive ? 'active' : ''}`}
                                onDragEnter={handleDrag}
                                onDragLeave={handleDrag}
                                onDragOver={handleDrag}
                                onDrop={handleDrop}
                                onClick={() => fileInputRef.current?.click()}
                            >
                                <div className="drop-zone-icon">
                                    <UploadCloud size={48} />
                                </div>
                                <h3>Drag & Drop Files</h3>
                                <p className="text-secondary text-sm" style={{ marginTop: '8px', marginBottom: '16px' }}>
                                    or click to select from your computer
                                </p>
                                <div className="file-type-chips">
                                    <Badge variant="neutral"><ImageIcon size={14} style={{ marginRight: '4px' }} /> Photos</Badge>
                                    <Badge variant="neutral"><Film size={14} style={{ marginRight: '4px' }} /> Videos</Badge>
                                    <Badge variant="neutral"><FileText size={14} style={{ marginRight: '4px' }} /> Documents</Badge>
                                    <Badge variant="neutral"><Folder size={14} style={{ marginRight: '4px' }} /> Folder</Badge>
                                </div>
                                <input
                                    type="file"
                                    multiple
                                    ref={fileInputRef}
                                    onChange={handleFileInput}
                                    className="hidden-input"
                                />
                            </div>
                        </CardContent>
                    </Card>

                    <Card className="queue-card">
                        <CardHeader className="queue-header">
                            <CardTitle>Transfer Queue ({filesQueue.length})</CardTitle>
                            <Button variant="ghost" size="sm" onClick={() => setFilesQueue([])}>Clear All</Button>
                        </CardHeader>
                        <CardContent className="queue-content">
                            {filesQueue.length === 0 ? (
                                <p className="text-secondary text-center py-8">No files in queue. Drop files above to add them.</p>
                            ) : (
                                <ul className="queue-list">
                                    {filesQueue.map((file, idx) => (
                                        <li key={file.id || idx} className="queue-item">
                                            <div className="queue-item-icon doc">
                                                {getFileIcon(file)}
                                            </div>
                                            <div className="queue-item-details">
                                                <h4 className="queue-file-name">{file.name}</h4>
                                                <p className="queue-file-meta">Local File • {formatBytes(file.size)}</p>
                                            </div>
                                            <button className="icon-btn ghost" onClick={() => removeFile(idx)}><X size={18} /></button>
                                        </li>
                                    ))}
                                </ul>
                            )}
                        </CardContent>
                    </Card>
                </div>

                <div className="send-sidebar">
                    <Card className="destination-card">
                        <CardHeader>
                            <CardTitle>Destination</CardTitle>
                        </CardHeader>
                        <CardContent>
                            <div className="destination-selector">
                                <label className="text-sm font-medium">Select Device</label>
                                {loading ? (
                                    <Skeleton className="h-10 w-full" />
                                ) : devices.length === 0 ? (
                                    <p className="text-secondary text-sm py-2">No trusted devices. Pair with a device first.</p>
                                ) : (
                                    <button 
                                        className="dropdown-trigger"
                                        onClick={() => {
                                            // Simple device selection - in a full app would be a dropdown
                                            const currentIndex = devices.findIndex(d => d.id === selectedDevice?.id);
                                            const nextIndex = (currentIndex + 1) % devices.length;
                                            setSelectedDevice(devices[nextIndex]);
                                        }}
                                    >
                                        <div className="dropdown-selected">
                                            <Smartphone size={18} className="text-secondary" />
                                            <span>{selectedDevice?.name || 'Select a device'}</span>
                                        </div>
                                        <ChevronDown size={18} className="text-tertiary" />
                                    </button>
                                )}
                                {selectedDevice && (
                                    <div style={{ marginTop: '12px' }}>
                                        <Badge variant="success" className="full-width text-center block">
                                            Device Online & Ready
                                        </Badge>
                                    </div>
                                )}
                            </div>

                            <div className="transfer-options">
                                <h4 className="options-title">Options</h4>

                                <div className="option-row">
                                    <div className="option-info">
                                        <Lock size={16} className="text-secondary" />
                                        <span>End-to-End Encryption</span>
                                    </div>
                                    <div 
                                        className={`toggle-switch ${encryptionEnabled ? 'active' : ''}`}
                                        onClick={() => setEncryptionEnabled(!encryptionEnabled)}
                                    ></div>
                                </div>

                                <div className="option-row">
                                    <div className="option-info">
                                        <Settings size={16} className="text-secondary" />
                                        <span>Speed Limit</span>
                                    </div>
                                    <span className="text-secondary text-sm">None</span>
                                </div>

                                <div className="option-row disabled">
                                    <div className="option-info">
                                        <Clock size={16} className="text-tertiary" />
                                        <span className="text-tertiary">Link Expiry</span>
                                    </div>
                                    <span className="text-sm badge badge-neutral">LAN Only</span>
                                </div>
                            </div>
                        </CardContent>
                        <CardFooter className="destination-footer">
                            <Button 
                                variant="primary" 
                                size="lg" 
                                fullWidth 
                                icon={isSending ? <Loader2 size={20} className="animate-spin" /> : <UploadCloud size={20} />}
                                disabled={filesQueue.length === 0 || !selectedDevice || isSending}
                                onClick={handleSend}
                            >
                                {filesQueue.length > 0 
                                    ? `Send ${filesQueue.length} File${filesQueue.length > 1 ? 's' : ''} (${formatBytes(getTotalSize())})`
                                    : 'Select Files to Send'
                                }
                            </Button>
                        </CardFooter>
                    </Card>
                </div>
            </div>
        </div>
    );
}
