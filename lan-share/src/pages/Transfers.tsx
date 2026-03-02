import { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { Card, CardContent } from '../components/ui/Card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/Table';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Skeleton } from '../components/ui/Skeleton';
import {
    ArrowUpRight,
    ArrowDownLeft,
    XOctagon,
    RefreshCw,
    Loader2
} from 'lucide-react';
import { transfersApi, discoveryApi } from '../api';
import { wsManager } from '../realtime/ws';
import type { Transfer, Device } from '../types';
import './Transfers.css';

export function Transfers() {
    const location = useLocation();
    const [activeTransfers, setActiveTransfers] = useState<Transfer[]>([]);
    const [historyTransfers, setHistoryTransfers] = useState<Transfer[]>([]);
    const [devices, setDevices] = useState<Device[]>([]);
    const [loading, setLoading] = useState(true);
    const [processingId, setProcessingId] = useState<string | null>(null);
    const [activeTab, setActiveTab] = useState<'active' | 'history'>('active');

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

        // Subscribe to transfer updates via WebSocket
        wsManager.connect(deviceId);

        wsManager.on('TRANSFER_PROGRESS', (data) => {
            console.log('Transfer progress:', data);
            fetchData();
        });

        wsManager.on('TRANSFER_COMPLETE', () => {
            fetchData();
        });

        wsManager.on('TRANSFER_FAILED', () => {
            fetchData();
        });

        return () => {
            wsManager.disconnect();
        };
    }, [deviceId]);

    useEffect(() => {
        // Check if we have a transferId passed from navigation
        if (location.state?.transferId) {
            setActiveTab('active');
        }
    }, [location.state]);

    const fetchData = async () => {
        setLoading(true);
        try {
            // Get all devices for device name lookup
            const devicesData = await discoveryApi.listDevices();
            setDevices(devicesData);

            // Get outgoing transfers
            const outgoing = await transfersApi.getOutgoingTransfers(deviceId);
            
            // Get incoming transfers
            const incoming = await transfersApi.getIncomingTransfers(deviceId);
            
            // Combine and filter active transfers
            const all = [...outgoing, ...incoming];
            const active = all.filter(t => !t.is_cancelled && !t.is_rejected && !t.is_accepted);
            const history = all.filter(t => t.is_cancelled || t.is_rejected || t.is_accepted);
            
            setActiveTransfers(active);
            setHistoryTransfers(history);
        } catch (err) {
            console.error('Error fetching transfers:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleCancel = async (transfer: Transfer) => {
        setProcessingId(transfer.transfer_id);
        try {
            await transfersApi.cancelTransfer({
                sender_device_id: deviceId,
                transfer_id: transfer.transfer_id,
            });
            await fetchData();
        } catch (err) {
            console.error('Error canceling transfer:', err);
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

    const isOutgoing = (transfer: Transfer): boolean => {
        const device = devices.find(d => d.device_id === deviceId);
        return transfer.sender_device_id === device?.id;
    };

    const renderTransferRow = (transfer: Transfer, isActive: boolean = true) => {
        const outgoing = isOutgoing(transfer);
        
        return (
            <TableRow key={transfer.transfer_id} className={!isActive ? 'opacity-70' : ''}>
                <TableCell>
                    <div className="file-info">
                        <span className={`file-icon-box ${outgoing ? 'sending' : 'receiving'}`}>
                            {outgoing ? <ArrowUpRight size={16} /> : <ArrowDownLeft size={16} />}
                        </span>
                        <div>
                            <p className="font-medium">{transfer.files[0]?.filename || 'Unknown'}</p>
                            <p className="text-xs text-secondary">
                                {outgoing 
                                    ? `To: ${getDeviceName(transfer.receiver_device_id)}`
                                    : `From: ${getDeviceName(transfer.sender_device_id)}`
                                }
                            </p>
                            {transfer.files.length > 1 && (
                                <p className="text-xs text-tertiary">+ {transfer.files.length - 1} more files</p>
                            )}
                        </div>
                    </div>
                </TableCell>
                <TableCell>
                    {transfer.is_cancelled ? (
                        <Badge variant="error">Cancelled</Badge>
                    ) : transfer.is_rejected ? (
                        <Badge variant="error">Rejected</Badge>
                    ) : transfer.is_accepted ? (
                        <Badge variant="success">Completed</Badge>
                    ) : outgoing ? (
                        <Badge variant="primary">Sending</Badge>
                    ) : (
                        <Badge variant="primary">Receiving</Badge>
                    )}
                </TableCell>
                {isActive && (
                    <TableCell className="w-64">
                        <div className="progress-wrapper">
                            <div className="progress-info">
                                <span className="text-sm font-medium">
                                    {transfer.is_accepted ? '100%' : transfer.is_cancelled || transfer.is_rejected ? '0%' : '0%'}
                                </span>
                                <span className="text-xs text-secondary">
                                    {formatBytes(getTotalSize(transfer))}
                                </span>
                            </div>
                            <div className="progress-bar-bg">
                                <div 
                                    className={`progress-bar-fill ${transfer.is_accepted ? 'success' : transfer.is_cancelled || transfer.is_rejected ? 'error' : 'primary'}`}
                                    style={{ width: transfer.is_accepted ? '100%' : '0%' }}
                                ></div>
                            </div>
                        </div>
                    </TableCell>
                )}
                {isActive && (
                    <TableCell>
                        <div className="speed-info">
                            <span className="text-sm">--</span>
                            <span className="text-xs text-secondary">Waiting for data</span>
                        </div>
                    </TableCell>
                )}
                <TableCell className="text-right">
                    {isActive && !transfer.is_accepted && !transfer.is_cancelled && !transfer.is_rejected && (
                        <div className="action-buttons-inline">
                            <Button 
                                variant="ghost" 
                                size="sm" 
                                icon={<RefreshCw size={18} />}
                                onClick={fetchData}
                            >
                            </Button>
                            <Button 
                                variant="ghost" 
                                size="sm" 
                                className="text-error" 
                                icon={processingId === transfer.transfer_id ? <Loader2 size={18} className="animate-spin" /> : <XOctagon size={18} />}
                                disabled={!!processingId}
                                onClick={() => handleCancel(transfer)}
                            >
                            </Button>
                        </div>
                    )}
                </TableCell>
            </TableRow>
        );
    };

    if (loading) {
        return (
            <div className="page-container animate-fade-in">
                <div className="page-header">
                    <div>
                        <h2>Transfers</h2>
                        <p className="text-secondary">Live progress of active and recent file transfers</p>
                    </div>
                </div>
                <div className="transfers-section">
                    <Skeleton className="h-8 w-32" />
                    <Card className="mt-4">
                        <CardContent className="p-0">
                            <Table>
                                <TableHeader>
                                    <TableRow>
                                        <TableHead>File Name</TableHead>
                                        <TableHead>Direction</TableHead>
                                        <TableHead>Progress</TableHead>
                                        <TableHead>Speed/ETA</TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {[1, 2, 3].map(i => (
                                        <TableRow key={i}>
                                            <TableCell><Skeleton className="h-12 w-full" /></TableCell>
                                            <TableCell><Skeleton className="h-6 w-20" /></TableCell>
                                            <TableCell><Skeleton className="h-8 w-32" /></TableCell>
                                            <TableCell><Skeleton className="h-6 w-24" /></TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        </CardContent>
                    </Card>
                </div>
            </div>
        );
    }

    return (
        <div className="page-container animate-fade-in">
            <div className="page-header">
                <div>
                    <h2>Transfers</h2>
                    <p className="text-secondary">Live progress of active and recent file transfers</p>
                </div>
                <Button variant="secondary" icon={<RefreshCw size={18} />} onClick={fetchData}>
                    Refresh
                </Button>
            </div>

            <div className="transfers-tabs">
                <button 
                    className={`tab-button ${activeTab === 'active' ? 'active' : ''}`}
                    onClick={() => setActiveTab('active')}
                >
                    Active ({activeTransfers.length})
                </button>
                <button 
                    className={`tab-button ${activeTab === 'history' ? 'active' : ''}`}
                    onClick={() => setActiveTab('history')}
                >
                    History ({historyTransfers.length})
                </button>
            </div>

            <div className="transfers-section">
                {activeTab === 'active' ? (
                    <>
                        <h3>Active Transfers ({activeTransfers.length})</h3>
                        {activeTransfers.length === 0 ? (
                            <Card className="mt-4">
                                <CardContent className="p-8 text-center">
                                    <p className="text-secondary">No active transfers. Send or receive files to see them here.</p>
                                </CardContent>
                            </Card>
                        ) : (
                            <Card className="mt-4">
                                <CardContent className="p-0">
                                    <Table>
                                        <TableHeader>
                                            <TableRow>
                                                <TableHead>File Name</TableHead>
                                                <TableHead>Direction</TableHead>
                                                <TableHead>Progress</TableHead>
                                                <TableHead>Speed/ETA</TableHead>
                                                <TableHead className="text-right">Actions</TableHead>
                                            </TableRow>
                                        </TableHeader>
                                        <TableBody>
                                            {activeTransfers.map(transfer => renderTransferRow(transfer, true))}
                                        </TableBody>
                                    </Table>
                                </CardContent>
                            </Card>
                        )}
                    </>
                ) : (
                    <>
                        <h3>History ({historyTransfers.length})</h3>
                        {historyTransfers.length === 0 ? (
                            <Card className="mt-4">
                                <CardContent className="p-8 text-center">
                                    <p className="text-secondary">No transfer history yet.</p>
                                </CardContent>
                            </Card>
                        ) : (
                            <Card className="mt-4">
                                <CardContent className="p-0">
                                    <Table>
                                        <TableHeader>
                                            <TableRow>
                                                <TableHead>File Name</TableHead>
                                                <TableHead>Direction</TableHead>
                                                <TableHead>Status</TableHead>
                                            </TableRow>
                                        </TableHeader>
                                        <TableBody>
                                            {historyTransfers.map(transfer => renderTransferRow(transfer, false))}
                                        </TableBody>
                                    </Table>
                                </CardContent>
                            </Card>
                        )}
                    </>
                )}
            </div>
        </div>
    );
}
