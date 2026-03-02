import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardFooter } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Skeleton } from '../components/ui/Skeleton';
import {
    Laptop,
    Check,
    X,
    FileText,
    FolderOpen,
    ShieldCheck,
    Loader2,
    Smartphone
} from 'lucide-react';
import { transfersApi, discoveryApi } from '../api';
import { wsManager } from '../realtime/ws';
import type { Transfer, Device } from '../types';
import './Receive.css';

export function Receive() {
    const [incomingTransfers, setIncomingTransfers] = useState<Transfer[]>([]);
    const [devices, setDevices] = useState<Device[]>([]);
    const [loading, setLoading] = useState(true);
    const [processingId, setProcessingId] = useState<string | null>(null);
    const [autoAccept, setAutoAccept] = useState(true);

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
        fetchData();

        // Connect to WebSocket for real-time updates
        wsManager.connect(deviceId);

        wsManager.on('INCOMING_TRANSFER', () => {
            fetchIncomingTransfers();
        });

        return () => {
            wsManager.disconnect();
        };
    }, [deviceId]);

    const fetchData = async () => {
        setLoading(true);
        try {
            // Get all devices for device name lookup
            const devicesData = await discoveryApi.listDevices();
            setDevices(devicesData);

            // Get incoming transfers
            await fetchIncomingTransfers();
        } catch (err) {
            console.error('Error fetching data:', err);
        } finally {
            setLoading(false);
        }
    };

    const fetchIncomingTransfers = async () => {
        try {
            const transfers = await transfersApi.getIncomingTransfers(deviceId);
            setIncomingTransfers(transfers);
        } catch (err) {
            console.error('Error fetching incoming transfers:', err);
        }
    };

    const handleAccept = async (transfer: Transfer) => {
        setProcessingId(transfer.transfer_id);
        try {
            await transfersApi.acceptTransfer({
                receiver_device_id: deviceId,
                transfer_id: transfer.transfer_id,
            });
            await fetchIncomingTransfers();
        } catch (err) {
            console.error('Error accepting transfer:', err);
        } finally {
            setProcessingId(null);
        }
    };

    const handleDecline = async (transfer: Transfer) => {
        setProcessingId(transfer.transfer_id);
        try {
            await transfersApi.rejectTransfer({
                receiver_device_id: deviceId,
                transfer_id: transfer.transfer_id,
            });
            await fetchIncomingTransfers();
        } catch (err) {
            console.error('Error declining transfer:', err);
        } finally {
            setProcessingId(null);
        }
    };

    const getDeviceName = (deviceIdNum: number): string => {
        const device = devices.find(d => d.id === deviceIdNum);
        return device?.name || `Device ${deviceIdNum}`;
    };

    const formatBytes = (bytes: number): string => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    };

    const getTotalSize = (transfer: Transfer): number => {
        return transfer.files.reduce((acc, file) => acc + file.size_bytes, 0);
    };

    const pendingTransfers = incomingTransfers.filter(t => !t.is_accepted && !t.is_rejected && !t.is_cancelled);
    const trustedTransfers = pendingTransfers.filter(t => {
        const device = devices.find(d => d.id === t.sender_device_id);
        return device?.is_trusted;
    });
    const newDeviceTransfers = pendingTransfers.filter(t => {
        const device = devices.find(d => d.id === t.sender_device_id);
        return !device?.is_trusted;
    });

    if (loading) {
        return (
            <div className="page-container animate-fade-in">
                <div className="page-header">
                    <div>
                        <h2>Incoming Transfers</h2>
                        <p className="text-secondary">Review and manage files being sent to you</p>
                    </div>
                </div>
                <div className="incoming-requests">
                    <h3>Pending Requests</h3>
                    <div className="request-cards">
                        {[1, 2].map(i => (
                            <Card key={i} className="request-card">
                                <CardContent className="p-6">
                                    <Skeleton className="h-6 w-32 mb-4" />
                                    <Skeleton className="h-20 w-full" />
                                </CardContent>
                            </Card>
                        ))}
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="page-container animate-fade-in">
            <div className="page-header">
                <div>
                    <h2>Incoming Transfers</h2>
                    <p className="text-secondary">Review and manage files being sent to you</p>
                </div>
            </div>

            <div className="receive-settings">
                <Card className="settings-banner">
                    <CardContent className="settings-banner-content">
                        <div className="banner-info">
                            <ShieldCheck size={24} className="text-success" />
                            <div>
                                <h4 className="banner-title">Auto-accept from trusted devices</h4>
                                <p className="text-secondary text-sm">Transfers from known devices will start immediately</p>
                            </div>
                        </div>
                        <div 
                            className={`toggle-switch ${autoAccept ? 'active' : ''}`}
                            onClick={() => setAutoAccept(!autoAccept)}
                        ></div>
                    </CardContent>
                </Card>
            </div>

            <div className="incoming-requests">
                <h3>Pending Requests ({pendingTransfers.length})</h3>

                {pendingTransfers.length === 0 ? (
                    <div className="empty-state">
                        <p className="text-secondary text-center py-8">No pending transfers. Incoming transfers will appear here.</p>
                    </div>
                ) : (
                    <div className="request-cards">
                        {newDeviceTransfers.map(transfer => (
                            <Card key={transfer.transfer_id} className="request-card">
                                <CardHeader className="request-header">
                                    <div className="sender-info">
                                        <div className="sender-avatar phone">
                                            <Smartphone size={20} />
                                        </div>
                                        <div>
                                            <h4 className="sender-name">{getDeviceName(transfer.sender_device_id)}</h4>
                                            <p className="sender-meta">Sender Device</p>
                                        </div>
                                    </div>
                                    <Badge variant="warning">New Device</Badge>
                                </CardHeader>
                                <CardContent className="request-content">
                                    <div className="files-summary">
                                        <span className="files-count">{transfer.files.length} File{transfer.files.length !== 1 ? 's' : ''}</span>
                                        <span className="files-size">{formatBytes(getTotalSize(transfer))} total</span>
                                    </div>
                                    <ul className="request-files-preview">
                                        {transfer.files.slice(0, 2).map((file, idx) => (
                                            <li key={idx}>
                                                <FileText size={16} className="text-primary" />
                                                <span className="truncate">{file.filename}</span>
                                            </li>
                                        ))}
                                        {transfer.files.length > 2 && (
                                            <li className="text-tertiary text-sm italic">
                                                + {transfer.files.length - 2} more file{transfer.files.length - 2 !== 1 ? 's' : ''}
                                            </li>
                                        )}
                                    </ul>
                                </CardContent>
                                <CardFooter className="request-actions">
                                    <Button 
                                        variant="danger" 
                                        icon={processingId === transfer.transfer_id ? <Loader2 size={16} className="animate-spin" /> : <X size={16} />} 
                                        fullWidth
                                        disabled={!!processingId}
                                        onClick={() => handleDecline(transfer)}
                                    >
                                        Decline
                                    </Button>
                                    <Button 
                                        variant="success" 
                                        icon={processingId === transfer.transfer_id ? <Loader2 size={16} className="animate-spin" /> : <Check size={16} />} 
                                        fullWidth
                                        disabled={!!processingId}
                                        onClick={() => handleAccept(transfer)}
                                    >
                                        Accept
                                    </Button>
                                </CardFooter>
                            </Card>
                        ))}

                        {trustedTransfers.map(transfer => (
                            <Card key={transfer.transfer_id} className="request-card trusted">
                                <CardHeader className="request-header">
                                    <div className="sender-info">
                                        <div className="sender-avatar phone">
                                            <Laptop size={20} />
                                        </div>
                                        <div>
                                            <h4 className="sender-name">{getDeviceName(transfer.sender_device_id)}</h4>
                                            <p className="sender-meta">Sender Device</p>
                                        </div>
                                    </div>
                                    <Badge variant="success">Trusted</Badge>
                                </CardHeader>
                                <CardContent className="request-content">
                                    <div className="files-summary">
                                        <span className="files-count">{transfer.files.length} File{transfer.files.length !== 1 ? 's' : ''}</span>
                                        <span className="files-size">{formatBytes(getTotalSize(transfer))}</span>
                                    </div>
                                    <div className="folder-preview">
                                        <FolderOpen size={48} className="text-primary-300" />
                                        <p className="text-secondary text-sm text-center mt-2">{transfer.files.length} item{transfer.files.length !== 1 ? 's' : ''}</p>
                                    </div>
                                </CardContent>
                                <CardFooter className="request-actions">
                                    <Button 
                                        variant="danger" 
                                        icon={processingId === transfer.transfer_id ? <Loader2 size={16} className="animate-spin" /> : <X size={16} />} 
                                        fullWidth
                                        disabled={!!processingId}
                                        onClick={() => handleDecline(transfer)}
                                    >
                                        Decline
                                    </Button>
                                    <Button 
                                        variant="success" 
                                        icon={processingId === transfer.transfer_id ? <Loader2 size={16} className="animate-spin" /> : <Check size={16} />} 
                                        fullWidth
                                        disabled={!!processingId}
                                        onClick={() => handleAccept(transfer)}
                                    >
                                        Accept
                                    </Button>
                                </CardFooter>
                            </Card>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
