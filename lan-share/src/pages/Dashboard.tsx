import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Skeleton } from '../components/ui/Skeleton';
import {
    MonitorSmartphone,
    Wifi,
    ArrowUpRight,
    ArrowDownLeft,
    CheckCircle2,
    XCircle,
    Clock,
    Laptop
} from 'lucide-react';
import { discoveryApi, transfersApi, auditApi } from '../api';
import { wsManager } from '../realtime/ws';
import type { Device, Transfer, AuditLog } from '../types';
import './Dashboard.css';

export function Dashboard() {
    const navigate = useNavigate();
    const [devices, setDevices] = useState<Device[]>([]);
    const [transfers, setTransfers] = useState<Transfer[]>([]);
    const [recentLogs, setRecentLogs] = useState<AuditLog[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [networkStatus, setNetworkStatus] = useState<'good' | 'poor' | 'offline'>('good');

    // Get device ID from localStorage or generate one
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
        // Connect to WebSocket
        wsManager.connect(deviceId);

        // Subscribe to transfer updates
        wsManager.on('TRANSFER_PROGRESS', (data) => {
            console.log('Transfer progress:', data);
        });

        wsManager.on('TRANSFER_COMPLETE', (data) => {
            console.log('Transfer complete:', data);
            fetchData();
        });

        wsManager.on('DEVICE_ONLINE', () => {
            setNetworkStatus('good');
        });

        wsManager.on('DEVICE_OFFLINE', () => {
            setNetworkStatus('poor');
        });

        return () => {
            wsManager.disconnect();
        };
    }, [deviceId]);

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        setLoading(true);
        setError(null);
        
        try {
            // Fetch devices
            const devicesData = await discoveryApi.listDevices();
            setDevices(devicesData);

            // Fetch transfers - for now use empty device ID since we need the current device
            try {
                const transfersData = await transfersApi.getOutgoingTransfers(deviceId);
                setTransfers(transfersData);
            } catch {
                setTransfers([]);
            }

            // Fetch recent audit logs
            try {
                const logsData = await auditApi.getAuditLogs({ limit: 10 });
                setRecentLogs(logsData.logs);
            } catch {
                setRecentLogs([]);
            }

            setNetworkStatus(wsManager.isConnected() ? 'good' : 'poor');
        } catch (err) {
            console.error('Error fetching dashboard data:', err);
            setError('Failed to load dashboard data');
        } finally {
            setLoading(false);
        }
    };

    const formatBytes = (bytes: number): string => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    };

    const formatTimeAgo = (dateStr: string): string => {
        const date = new Date(dateStr);
        const now = new Date();
        const diffMs = now.getTime() - date.getTime();
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);

        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins}m ago`;
        if (diffHours < 24) return `${diffHours}h ago`;
        return `${diffDays}d ago`;
    };

    const getTotalReceivedToday = (): string => {
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        
        const todayLogs = recentLogs.filter(log => 
            new Date(log.created_at) >= today && 
            (log.action_type === 'receive' || log.action_type === 'transfer_received')
        );
        
        // Sum up sizes from logs - assuming details contains size info
        let total = 0;
        todayLogs.forEach(log => {
            const match = log.details.match(/(\d+)\s*bytes?/i);
            if (match) total += parseInt(match[1]);
        });
        
        return formatBytes(total);
    };

    const getTotalSentToday = (): string => {
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        
        const todayLogs = recentLogs.filter(log => 
            new Date(log.created_at) >= today && 
            (log.action_type === 'send' || log.action_type === 'transfer_sent')
        );
        
        let total = 0;
        todayLogs.forEach(log => {
            const match = log.details.match(/(\d+)\s*bytes?/i);
            if (match) total += parseInt(match[1]);
        });
        
        return formatBytes(total);
    };

    const activeTransfersCount = transfers.filter(t => 
        !t.is_cancelled && !t.is_rejected && !t.is_accepted
    ).length;

    if (loading) {
        return (
            <div className="page-container animate-fade-in">
                <div className="dashboard-header">
                    <div>
                        <h2>Dashboard</h2>
                        <p className="text-secondary">Overview of your network and transfers</p>
                    </div>
                </div>
                <div className="stats-grid">
                    {[1, 2, 3, 4].map(i => (
                        <Card key={i}>
                            <CardContent className="stat-card">
                                <Skeleton className="h-12 w-12 rounded-full" />
                                <div className="stat-info">
                                    <Skeleton className="h-4 w-24" />
                                    <Skeleton className="h-8 w-12" />
                                </div>
                            </CardContent>
                        </Card>
                    ))}
                </div>
            </div>
        );
    }

    return (
        <div className="page-container animate-fade-in">
            <div className="dashboard-header">
                <div>
                    <h2>Dashboard</h2>
                    <p className="text-secondary">Overview of your network and transfers</p>
                </div>
            </div>

            <div className="stats-grid">
                <Card>
                    <CardContent className="stat-card">
                        <div className="stat-icon-wrapper blue">
                            <MonitorSmartphone size={24} />
                        </div>
                        <div className="stat-info">
                            <p className="stat-label">Connected Devices</p>
                            <h3 className="stat-value">{devices.length}</h3>
                        </div>
                    </CardContent>
                </Card>

                <Card>
                    <CardContent className="stat-card">
                        <div className="stat-icon-wrapper teal">
                            <ActivityIcon />
                        </div>
                        <div className="stat-info">
                            <p className="stat-label">Active Transfers</p>
                            <h3 className="stat-value">{activeTransfersCount}</h3>
                        </div>
                    </CardContent>
                </Card>

                <Card>
                    <CardContent className="stat-card">
                        <div className="stat-icon-wrapper green">
                            <ArrowDownLeft size={24} />
                        </div>
                        <div className="stat-info">
                            <p className="stat-label">Received Today</p>
                            <h3 className="stat-value">{getTotalReceivedToday()}</h3>
                        </div>
                    </CardContent>
                </Card>

                <Card>
                    <CardContent className="stat-card">
                        <div className="stat-icon-wrapper orange">
                            <ArrowUpRight size={24} />
                        </div>
                        <div className="stat-info">
                            <p className="stat-label">Sent Today</p>
                            <h3 className="stat-value">{getTotalSentToday()}</h3>
                        </div>
                    </CardContent>
                </Card>

                <Card>
                    <CardContent className="stat-card">
                        <div className="stat-icon-wrapper purple">
                            <Wifi size={24} />
                        </div>
                        <div className="stat-info">
                            <p className="stat-label">Network Status</p>
                            <h3 className="stat-value">{networkStatus === 'good' ? 'Good' : networkStatus === 'poor' ? 'Poor' : 'Offline'}</h3>
                        </div>
                    </CardContent>
                </Card>
            </div>

            <div className="dashboard-main-grid">
                <Card className="devices-panel">
                    <CardHeader>
                        <CardTitle>Available Devices</CardTitle>
                        <Button variant="ghost" size="sm" onClick={() => navigate('/devices')}>View All</Button>
                    </CardHeader>
                    <CardContent>
                        {devices.length === 0 ? (
                            <p className="text-secondary text-center py-8">No devices found. Scan the network to discover devices.</p>
                        ) : (
                            <ul className="device-list">
                                {devices.slice(0, 5).map(device => (
                                    <li key={device.id} className="device-item">
                                        <div className="device-info">
                                            <div className={`device-icon ${device.ip_address.includes('phone') || device.name.toLowerCase().includes('phone') ? 'phone' : 'laptop'}`}>
                                                <Laptop size={20} />
                                                <span className="status-indicator online"></span>
                                            </div>
                                            <div>
                                                <h4 className="device-name">{device.name}</h4>
                                                <p className="device-ip">{device.ip_address}</p>
                                            </div>
                                        </div>
                                        <div className="device-actions">
                                            {device.is_trusted ? (
                                                <Badge variant="success">Trusted</Badge>
                                            ) : device.is_blocked ? (
                                                <Badge variant="error">Blocked</Badge>
                                            ) : null}
                                            <Button variant="secondary" size="sm" onClick={() => navigate('/send', { state: { selectedDevice: device } })}>Send</Button>
                                        </div>
                                    </li>
                                ))}
                            </ul>
                        )}
                    </CardContent>
                </Card>

                <Card className="recent-transfers-panel">
                    <CardHeader>
                        <CardTitle>Recent Activity</CardTitle>
                        <Button variant="ghost" size="sm" onClick={() => navigate('/transfers')}>History</Button>
                    </CardHeader>
                    <CardContent>
                        {recentLogs.length === 0 ? (
                            <p className="text-secondary text-center py-8">No recent activity. Start a transfer to see activity here.</p>
                        ) : (
                            <ul className="transfer-list">
                                {recentLogs.slice(0, 5).map(log => (
                                    <li key={log.id} className={`transfer-item ${log.status === 'failed' ? 'failed' : ''}`}>
                                        <div className={`transfer-icon ${log.action_type.includes('receive') ? 'receiving' : 'sending'}`}>
                                            {log.action_type.includes('receive') ? <ArrowDownLeft size={16} /> : <ArrowUpRight size={16} />}
                                        </div>
                                        <div className="transfer-details">
                                            <h4 className="file-name">{log.details.split(' ')[0] || 'File'}</h4>
                                            <p className="transfer-meta">{log.action_type} • {formatBytes(0)}</p>
                                        </div>
                                        <div className="transfer-status">
                                            {log.status === 'success' ? (
                                                <CheckCircle2 size={18} className="text-success" />
                                            ) : log.status === 'failed' ? (
                                                <XCircle size={18} className="text-error" />
                                            ) : (
                                                <Clock size={18} className="text-warning" />
                                            )}
                                            <span className="time-ago">{formatTimeAgo(log.created_at)}</span>
                                        </div>
                                    </li>
                                ))}
                            </ul>
                        )}
                    </CardContent>
                </Card>
            </div>

            {error && (
                <div className="error-banner">
                    <p>{error}</p>
                    <Button variant="secondary" size="sm" onClick={fetchData}>Retry</Button>
                </div>
            )}
        </div>
    );
}

function ActivityIcon() {
    return (
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
        </svg>
    );
}
