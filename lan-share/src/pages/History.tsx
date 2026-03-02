import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/Table';
import { Badge } from '../components/ui/Badge';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';
import { Skeleton } from '../components/ui/Skeleton';
import {
    Download,
    Search,
    Filter,
    ArrowUpRight,
    ArrowDownLeft,
    Settings as SettingsIcon,
    UserPlus,
    Loader2
} from 'lucide-react';
import { auditApi, discoveryApi } from '../api';
import type { AuditLog, Device } from '../types';
import './History.css';

export function History() {
    const [logs, setLogs] = useState<AuditLog[]>([]);
    const [devices, setDevices] = useState<Device[]>([]);
    const [loading, setLoading] = useState(true);
    const [searchQuery, setSearchQuery] = useState('');
    const [actionFilter, setActionFilter] = useState<string | null>(null);
    const [exporting, setExporting] = useState(false);

    useEffect(() => {
        fetchData();
    }, [actionFilter]);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [logsData, devicesData] = await Promise.all([
                auditApi.getAuditLogs({ 
                    action_type: actionFilter || undefined,
                    limit: 100 
                }),
                discoveryApi.listDevices()
            ]);
            setLogs(logsData.logs);
            setDevices(devicesData);
        } catch (err) {
            console.error('Error fetching data:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleExport = async (format: 'json' | 'csv') => {
        setExporting(true);
        try {
            const blob = await auditApi.exportAuditLogs(format);
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `audit-logs.${format}`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        } catch (err) {
            console.error('Error exporting logs:', err);
        } finally {
            setExporting(false);
        }
    };

    const getDeviceName = (deviceId: number | null): string => {
        if (!deviceId) return 'System';
        const device = devices.find(d => d.id === deviceId);
        return device?.name || `Device ${deviceId}`;
    };

    const getEventIcon = (actionType: string) => {
        if (actionType.includes('receive') || actionType.includes('download')) {
            return <ArrowDownLeft size={16} className="text-success" />;
        }
        if (actionType.includes('send') || actionType.includes('upload')) {
            return <ArrowUpRight size={16} className="text-primary" />;
        }
        if (actionType.includes('pair') || actionType.includes('trust')) {
            return <UserPlus size={16} className="text-primary-500" />;
        }
        return <SettingsIcon size={16} className="text-secondary" />;
    };

    const getEventLabel = (actionType: string): string => {
        const labels: Record<string, string> = {
            'receive': 'File Received',
            'download': 'File Downloaded',
            'send': 'File Sent',
            'upload': 'File Uploaded',
            'pair': 'Device Paired',
            'trust': 'Trust Established',
            'block': 'Device Blocked',
            'unblock': 'Device Unblocked',
            'create': 'Created',
            'delete': 'Deleted',
        };
        
        for (const [key, label] of Object.entries(labels)) {
            if (actionType.includes(key)) return label;
        }
        return actionType;
    };

    const formatDate = (dateStr: string): string => {
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-US', { 
            month: 'short', 
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    const filteredLogs = searchQuery
        ? logs.filter(log => 
            log.details.toLowerCase().includes(searchQuery.toLowerCase()) ||
            getDeviceName(log.actor_device_id).toLowerCase().includes(searchQuery.toLowerCase()) ||
            getDeviceName(log.target_device_id).toLowerCase().includes(searchQuery.toLowerCase())
        )
        : logs;

    const actionTypes = [...new Set(logs.map(l => l.action_type))];

    return (
        <div className="page-container animate-fade-in">
            <div className="page-header">
                <div>
                    <h2>History & Audit</h2>
                    <p className="text-secondary">Log of all transfers, connections, and system events</p>
                </div>
                <div className="header-actions">
                    <Button 
                        variant="outline" 
                        icon={exporting ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} />}
                        disabled={exporting}
                        onClick={() => handleExport('csv')}
                    >
                        Export CSV
                    </Button>
                </div>
            </div>

            <Card className="history-card">
                <CardHeader className="history-header">
                    <CardTitle>Audit Log</CardTitle>
                    <div className="history-controls">
                        <div className="search-bar">
                            <Input
                                placeholder="Search logs by device, file or IP..."
                                leftIcon={<Search size={16} />}
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                            />
                        </div>
                        <div className="filter-controls">
                            <Button 
                                variant="outline" 
                                icon={<Filter size={16} />}
                                onClick={() => {
                                    const currentIndex = actionTypes.indexOf(actionFilter || '');
                                    const nextIndex = (currentIndex + 1) % (actionTypes.length + 1);
                                    setActionFilter(nextIndex === actionTypes.length ? null : actionTypes[nextIndex]);
                                }}
                            >
                                {actionFilter || 'All Events'}
                            </Button>
                        </div>
                    </div>
                </CardHeader>
                <CardContent className="p-0">
                    {loading ? (
                        <div className="p-4">
                            {[1, 2, 3, 4, 5].map(i => (
                                <Skeleton key={i} className="h-12 w-full mb-2" />
                            ))}
                        </div>
                    ) : filteredLogs.length === 0 ? (
                        <div className="empty-state p-8 text-center">
                            <p className="text-secondary">No audit logs found.</p>
                        </div>
                    ) : (
                        <Table>
                            <TableHeader>
                                <TableRow>
                                    <TableHead>Timestamp</TableHead>
                                    <TableHead>Event</TableHead>
                                    <TableHead>Device</TableHead>
                                    <TableHead>Details</TableHead>
                                    <TableHead>Status</TableHead>
                                </TableRow>
                            </TableHeader>
                            <TableBody>
                                {filteredLogs.map(log => (
                                    <TableRow key={log.id}>
                                        <TableCell className="text-secondary">
                                            {formatDate(log.created_at)}
                                        </TableCell>
                                        <TableCell>
                                            <div className="event-info">
                                                {getEventIcon(log.action_type)}
                                                <span>{getEventLabel(log.action_type)}</span>
                                            </div>
                                        </TableCell>
                                        <TableCell>
                                            <p className="font-medium">{getDeviceName(log.actor_device_id)}</p>
                                            <p className="text-xs text-tertiary">{log.ip_address || 'Local'}</p>
                                        </TableCell>
                                        <TableCell>
                                            <span className="truncate block max-w-sm">{log.details || '--'}</span>
                                        </TableCell>
                                        <TableCell>
                                            <Badge variant={log.status === 'success' ? 'success' : log.status === 'failed' ? 'error' : 'neutral'}>
                                                {log.status}
                                            </Badge>
                                        </TableCell>
                                    </TableRow>
                                ))}
                            </TableBody>
                        </Table>
                    )}
                </CardContent>
            </Card>
        </div>
    );
}
