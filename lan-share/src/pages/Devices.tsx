import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Modal } from '../components/ui/Modal';
import { Input } from '../components/ui/Input';
import { Skeleton } from '../components/ui/Skeleton';
import {
    ScanSearch,
    Smartphone,
    Laptop,
    MoreVertical,
    ShieldCheck,
    ShieldAlert,
    QrCode,
    Link as LinkIcon,
    Loader2
} from 'lucide-react';
import { discoveryApi, pairingApi } from '../api';
import { wsManager } from '../realtime/ws';
import type { Device } from '../types';
import './Devices.css';

export function Devices() {
    const navigate = useNavigate();
    const [devices, setDevices] = useState<Device[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [isScanning, setIsScanning] = useState(false);
    const [deviceToBlock, setDeviceToBlock] = useState<string | null>(null);
    const [deviceToUnpair, setDeviceToUnpair] = useState<Device | null>(null);
    const [isPairing, setIsPairing] = useState(false);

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
        // Connect to WebSocket for device discovery
        wsManager.connect(deviceId);

        wsManager.on('DEVICE_ONLINE', () => {
            fetchDevices();
        });

        wsManager.on('DEVICE_OFFLINE', () => {
            fetchDevices();
        });

        fetchDevices();

        return () => {
            wsManager.disconnect();
        };
    }, [deviceId]);

    const fetchDevices = async () => {
        setLoading(true);
        setError(null);
        try {
            const data = await discoveryApi.listDevices();
            setDevices(data);
        } catch (err) {
            console.error('Error fetching devices:', err);
            setError('Failed to load devices');
        } finally {
            setLoading(false);
        }
    };

    const handleScan = async () => {
        setIsScanning(true);
        try {
            // Refresh device list
            await fetchDevices();
        } finally {
            setTimeout(() => setIsScanning(false), 2000);
        }
    };

    const handleBlock = async () => {
        if (!deviceToBlock) return;
        
        try {
            const device = devices.find(d => d.name === deviceToBlock);
            if (device) {
                await pairingApi.blockDevice({
                    actor_device_id: deviceId,
                    target_device_id: device.device_id,
                });
                await fetchDevices();
            }
        } catch (err) {
            console.error('Error blocking device:', err);
        }
        setDeviceToBlock(null);
    };

    const handleUnpair = async () => {
        if (!deviceToUnpair) return;
        
        try {
            // Delete pairing - we'll use block to unpair for now
            await pairingApi.blockDevice({
                actor_device_id: deviceId,
                target_device_id: deviceToUnpair.device_id,
            });
            await fetchDevices();
        } catch (err) {
            console.error('Error unpairing device:', err);
        }
        setDeviceToUnpair(null);
    };

    const handlePair = async (targetDevice: Device) => {
        setIsPairing(true);
        try {
            await pairingApi.requestPairing({
                requester_device_id: deviceId,
                receiver_device_id: targetDevice.device_id,
            });
            // The pairing will be completed when the other device accepts
        } catch (err) {
            console.error('Error requesting pairing:', err);
        } finally {
            setIsPairing(false);
        }
    };

    const handleSendFile = (device: Device) => {
        navigate('/send', { state: { selectedDevice: device } });
    };

    const trustedDevices = devices.filter(d => d.is_trusted);
    const unpairedDevices = devices.filter(d => !d.is_trusted && !d.is_blocked);
    const blockedDevices = devices.filter(d => d.is_blocked);

    return (
        <div className="page-container animate-fade-in">
            <div className="page-header">
                <div>
                    <h2>Devices</h2>
                    <p className="text-secondary">Discover and pair with devices on your network</p>
                </div>
                <div className="header-actions">
                    <Button
                        variant="primary"
                        onClick={handleScan}
                        disabled={isScanning}
                        icon={isScanning ? <Loader2 size={18} className="animate-spin" /> : <ScanSearch size={18} className={isScanning ? 'is-scanning' : ''} />}
                    >
                        {isScanning ? 'Scanning...' : 'Scan Network'}
                    </Button>
                </div>
            </div>

            {error && (
                <div className="error-banner mb-4">
                    <p>{error}</p>
                    <Button variant="secondary" size="sm" onClick={fetchDevices}>Retry</Button>
                </div>
            )}

            <div className="devices-layout">
                <div className="devices-main">
                    <h3>Trusted Devices ({trustedDevices.length})</h3>
                    {loading ? (
                        <div className="devices-grid">
                            {[1, 2, 3].map(i => (
                                <Card key={i} className="device-card">
                                    <CardContent className="device-card-content">
                                        <Skeleton className="h-16 w-16 rounded-full" />
                                        <Skeleton className="h-6 w-32 mt-4" />
                                        <Skeleton className="h-4 w-24 mt-2" />
                                    </CardContent>
                                </Card>
                            ))}
                        </div>
                    ) : trustedDevices.length === 0 ? (
                        <p className="text-secondary py-8 text-center">No trusted devices. Scan the network to find devices.</p>
                    ) : (
                        <div className="devices-grid">
                            {trustedDevices.map(device => (
                                <Card key={device.id} className="device-card">
                                    <CardContent className="device-card-content">
                                        <div className="device-card-header">
                                            <div className="device-icon-large phone">
                                                <Smartphone size={32} />
                                                <span className="status-indicator online"></span>
                                            </div>
                                            <button className="icon-btn ghost"><MoreVertical size={20} /></button>
                                        </div>
                                        <div className="device-card-body">
                                            <h4 className="device-name-large">{device.name}</h4>
                                            <p className="device-ip">{device.ip_address}</p>
                                            <div className="device-tags">
                                                <Badge variant="success"><ShieldCheck size={12} style={{ marginRight: '4px' }} /> Trusted</Badge>
                                            </div>
                                        </div>
                                    </CardContent>
                                    <CardFooter className="device-card-footer">
                                        <Button variant="outline" size="sm" fullWidth onClick={() => setDeviceToUnpair(device)}>Unpair</Button>
                                        <Button variant="primary" size="sm" fullWidth onClick={() => handleSendFile(device)}>Send File</Button>
                                    </CardFooter>
                                </Card>
                            ))}
                        </div>
                    )}

                    <h3 className="mt-8">Available on Network ({unpairedDevices.length})</h3>
                    {unpairedDevices.length === 0 ? (
                        <p className="text-secondary py-8 text-center">No unpaired devices found on the network.</p>
                    ) : (
                        <div className="devices-grid">
                            {unpairedDevices.map(device => (
                                <Card key={device.id} className="device-card unverified">
                                    <CardContent className="device-card-content">
                                        <div className="device-card-header">
                                            <div className="device-icon-large laptop">
                                                <Laptop size={32} />
                                                <span className="status-indicator online"></span>
                                            </div>
                                            <button className="icon-btn ghost"><MoreVertical size={20} /></button>
                                        </div>
                                        <div className="device-card-body">
                                            <h4 className="device-name-large">{device.name}</h4>
                                            <p className="device-ip">{device.ip_address}</p>
                                            <div className="device-tags">
                                                <Badge variant="warning"><ShieldAlert size={12} style={{ marginRight: '4px' }} /> Not Paired</Badge>
                                            </div>
                                        </div>
                                    </CardContent>
                                    <CardFooter className="device-card-footer">
                                        <Button variant="outline" size="sm" fullWidth onClick={() => setDeviceToBlock(device.name)}>Block</Button>
                                        <Button variant="primary" size="sm" fullWidth onClick={() => handlePair(device)} disabled={isPairing}>Pair</Button>
                                    </CardFooter>
                                </Card>
                            ))}
                        </div>
                    )}

                    {blockedDevices.length > 0 && (
                        <>
                            <h3 className="mt-8">Blocked Devices ({blockedDevices.length})</h3>
                            <div className="devices-grid">
                                {blockedDevices.map(device => (
                                    <Card key={device.id} className="device-card blocked">
                                        <CardContent className="device-card-content">
                                            <div className="device-card-header">
                                                <div className="device-icon-large laptop">
                                                    <Laptop size={32} />
                                                    <span className="status-indicator offline"></span>
                                                </div>
                                            </div>
                                            <div className="device-card-body">
                                                <h4 className="device-name-large">{device.name}</h4>
                                                <p className="device-ip">{device.ip_address}</p>
                                                <div className="device-tags">
                                                    <Badge variant="error"><ShieldAlert size={12} style={{ marginRight: '4px' }} /> Blocked</Badge>
                                                </div>
                                            </div>
                                        </CardContent>
                                        <CardFooter className="device-card-footer">
                                            <Button variant="primary" size="sm" fullWidth onClick={async () => {
                                                try {
                                                    await pairingApi.unblockDevice({
                                                        actor_device_id: deviceId,
                                                        target_device_id: device.device_id,
                                                    });
                                                    await fetchDevices();
                                                } catch (err) {
                                                    console.error('Error unblocking device:', err);
                                                }
                                            }}>Unblock</Button>
                                        </CardFooter>
                                    </Card>
                                ))}
                            </div>
                        </>
                    )}
                </div>

                <div className="devices-sidebar">
                    <Card className="manual-connect-card">
                        <CardHeader>
                            <CardTitle>Manual Connect</CardTitle>
                        </CardHeader>
                        <CardContent>
                            <p className="text-secondary" style={{ marginBottom: '1rem', fontSize: '0.875rem' }}>
                                Enter IP address and port to connect to a device that isn't broadcasting.
                            </p>
                            <form className="manual-connect-form" onSubmit={(e) => {
                                e.preventDefault();
                                const formData = new FormData(e.currentTarget);
                                const ip = formData.get('ip') as string;
                                console.log('Manual connect to:', ip);
                            }}>
                                <Input
                                    name="ip"
                                    placeholder="192.168.1.x:8080"
                                    leftIcon={<LinkIcon size={16} />}
                                />
                                <Button variant="primary" className="mt-4" fullWidth>Connect</Button>
                            </form>
                        </CardContent>
                    </Card>

                    <Card className="qr-pair-card mt-6">
                        <CardHeader>
                            <CardTitle>Quick Pair</CardTitle>
                        </CardHeader>
                        <CardContent className="text-center">
                            <div className="qr-placeholder">
                                <QrCode size={64} className="text-tertiary" />
                                <p className="text-sm mt-2 text-secondary">Scan from LAN Share Mobile App</p>
                            </div>
                            <Button variant="secondary" fullWidth className="mt-4" icon={<ScanSearch size={16} />}>
                                Scan QR Code
                            </Button>
                        </CardContent>
                    </Card>
                </div>
            </div>

            <Modal
                isOpen={!!deviceToBlock}
                onClose={() => setDeviceToBlock(null)}
                title="Block Device"
                description={`Are you sure you want to block "${deviceToBlock}"? This device will no longer be able to send you files or discover you on the network.`}
                primaryActionLabel="Block Device"
                primaryActionVariant="danger"
                onPrimaryAction={handleBlock}
                icon={<ShieldAlert size={24} />}
            />

            <Modal
                isOpen={!!deviceToUnpair}
                onClose={() => setDeviceToUnpair(null)}
                title="Unpair Device"
                description={`Are you sure you want to unpair "${deviceToUnpair?.name}"? You will need to pair again to transfer files.`}
                primaryActionLabel="Unpair"
                primaryActionVariant="danger"
                onPrimaryAction={handleUnpair}
                icon={<ShieldAlert size={24} />}
            />
        </div>
    );
}
