import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Skeleton } from '../components/ui/Skeleton';
import {
    Monitor,
    FolderIcon,
    ShieldCheck,
    Wifi,
    Moon,
    Save,
    Loader2
} from 'lucide-react';
import { discoveryApi } from '../api';
import './Settings.css';

interface AppSettings {
    deviceName: string;
    downloadFolder: string;
    autoAccept: boolean;
    encryptionEnabled: boolean;
    visible: boolean;
    theme: 'light' | 'dark' | 'system';
}

const DEFAULT_SETTINGS: AppSettings = {
    deviceName: '',
    downloadFolder: '',
    autoAccept: false,
    encryptionEnabled: true,
    visible: true,
    theme: 'light'
};

export function Settings() {
    const [theme, setTheme] = useState<'light' | 'dark' | 'system'>(
        (localStorage.getItem('theme') as 'light' | 'dark' | 'system') || 'light'
    );
    const [activeTab, setActiveTab] = useState('general');
    const [settings, setSettings] = useState<AppSettings>(DEFAULT_SETTINGS);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [deviceId, setDeviceId] = useState<string | null>(null);

    useEffect(() => {
        loadSettings();
    }, []);

    const loadSettings = async () => {
        setLoading(true);
        
        // Load device ID
        let storedDeviceId = localStorage.getItem('device_id');
        if (!storedDeviceId) {
            storedDeviceId = `device-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
            localStorage.setItem('device_id', storedDeviceId);
        }
        setDeviceId(storedDeviceId);

        // Load local settings
        const storedSettings = localStorage.getItem('app_settings');
        if (storedSettings) {
            setSettings({ ...DEFAULT_SETTINGS, ...JSON.parse(storedSettings) });
        }

        // Try to get device info from backend
        try {
            const devices = await discoveryApi.listDevices();
            const currentDevice = devices.find(d => d.device_id === storedDeviceId);
            if (currentDevice) {
                setSettings(prev => ({
                    ...prev,
                    deviceName: currentDevice.name,
                    visible: true
                }));
            }
        } catch (err) {
            console.error('Error loading device settings:', err);
        }

        // Apply theme
        applyTheme(theme);

        setLoading(false);
    };

    const applyTheme = (newTheme: 'light' | 'dark' | 'system') => {
        if (newTheme === 'system') {
            const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            document.body.setAttribute('data-theme', prefersDark ? 'dark' : 'light');
        } else {
            document.body.setAttribute('data-theme', newTheme);
        }
    };

    const scrollToSection = (id: string) => {
        setActiveTab(id);
        const element = document.getElementById(id);
        if (element) {
            element.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    };

    useEffect(() => {
        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        setActiveTab(entry.target.id);
                    }
                });
            },
            { rootMargin: '-20% 0px -70% 0px' }
        );

        const sections = document.querySelectorAll('.settings-section');
        sections.forEach((section) => observer.observe(section));

        return () => observer.disconnect();
    }, []);

    const handleThemeChange = (newTheme: 'light' | 'dark' | 'system') => {
        setTheme(newTheme);
        localStorage.setItem('theme', newTheme);
        applyTheme(newTheme);
    };

    const handleSave = async () => {
        setSaving(true);
        
        try {
            // Save to localStorage
            localStorage.setItem('app_settings', JSON.stringify(settings));
            localStorage.setItem('theme', settings.theme);

            // Try to register/update device in backend
            if (deviceId) {
                try {
                    await discoveryApi.register({
                        device_id: deviceId,
                        name: settings.deviceName || 'My Device',
                        ip_address: '127.0.0.1'
                    });
                } catch (err) {
                    console.error('Error updating device:', err);
                }
            }

            // Show success feedback
            setTimeout(() => {
                setSaving(false);
            }, 1000);
        } catch (err) {
            console.error('Error saving settings:', err);
            setSaving(false);
        }
    };

    const updateSetting = <K extends keyof AppSettings>(key: K, value: AppSettings[K]) => {
        setSettings(prev => ({ ...prev, [key]: value }));
    };

    if (loading) {
        return (
            <div className="page-container animate-fade-in">
                <div className="page-header">
                    <div>
                        <h2>Settings</h2>
                        <p className="text-secondary">Configure LAN Share preferences</p>
                    </div>
                </div>
                <div className="settings-layout">
                    <div className="settings-nav">
                        <Skeleton className="h-64 w-full" />
                    </div>
                    <div className="settings-content">
                        <Skeleton className="h-96 w-full" />
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="page-container animate-fade-in">
            <div className="page-header">
                <div>
                    <h2>Settings</h2>
                    <p className="text-secondary">Configure LAN Share preferences</p>
                </div>
                <div className="header-actions">
                    <Button 
                        variant="primary" 
                        icon={saving ? <Loader2 size={18} className="animate-spin" /> : <Save size={18} />}
                        disabled={saving}
                        onClick={handleSave}
                    >
                        {saving ? 'Saving...' : 'Save Changes'}
                    </Button>
                </div>
            </div>

            <div className="settings-layout">
                <div className="settings-nav">
                    <ul className="settings-tabs">
                        <li className={activeTab === 'general' ? 'active' : ''} onClick={() => scrollToSection('general')}><Monitor size={18} /> General</li>
                        <li className={activeTab === 'file' ? 'active' : ''} onClick={() => scrollToSection('file')}><FolderIcon size={18} /> File Management</li>
                        <li className={activeTab === 'security' ? 'active' : ''} onClick={() => scrollToSection('security')}><ShieldCheck size={18} /> Security</li>
                        <li className={activeTab === 'network' ? 'active' : ''} onClick={() => scrollToSection('network')}><Wifi size={18} /> Network</li>
                        <li className={activeTab === 'appearance' ? 'active' : ''} onClick={() => scrollToSection('appearance')}><Moon size={18} /> Appearance</li>
                    </ul>
                </div>

                <div className="settings-content">
                    <Card id="general" className="settings-section">
                        <CardHeader>
                            <CardTitle>General Settings</CardTitle>
                        </CardHeader>
                        <CardContent className="settings-form">
                            <div className="form-group-row">
                                <div className="form-group-info">
                                    <span className="font-medium">Device Name</span>
                                    <span className="text-sm text-secondary">This is how you appear to others on the network.</span>
                                </div>
                                <div className="form-group-input">
                                    <Input 
                                        value={settings.deviceName}
                                        onChange={(e) => updateSetting('deviceName', e.target.value)}
                                        placeholder="Enter device name"
                                    />
                                </div>
                            </div>

                            <div className="form-group-row">
                                <div className="form-group-info">
                                    <span className="font-medium">Broadcast Visibility</span>
                                    <span className="text-sm text-secondary">Allow others to see your device when they scan.</span>
                                </div>
                                <div className="form-group-input">
                                    <div 
                                        className={`toggle-switch ${settings.visible ? 'active' : ''}`}
                                        onClick={() => updateSetting('visible', !settings.visible)}
                                    ></div>
                                </div>
                            </div>
                        </CardContent>
                    </Card>

                    <Card id="file" className="settings-section">
                        <CardHeader>
                            <CardTitle>File Management</CardTitle>
                        </CardHeader>
                        <CardContent className="settings-form">
                            <div className="form-group-row">
                                <div className="form-group-info">
                                    <span className="font-medium">Download Folder</span>
                                    <span className="text-sm text-secondary">Where received files are saved.</span>
                                </div>
                                <div className="form-group-input">
                                    <Input 
                                        value={settings.downloadFolder}
                                        onChange={(e) => updateSetting('downloadFolder', e.target.value)}
                                        placeholder="/Downloads/LANShare"
                                    />
                                </div>
                            </div>

                            <div className="form-group-row">
                                <div className="form-group-info">
                                    <span className="font-medium">Auto-accept from trusted devices</span>
                                    <span className="text-sm text-secondary">Automatically accept files from paired devices.</span>
                                </div>
                                <div className="form-group-input">
                                    <div 
                                        className={`toggle-switch ${settings.autoAccept ? 'active' : ''}`}
                                        onClick={() => updateSetting('autoAccept', !settings.autoAccept)}
                                    ></div>
                                </div>
                            </div>
                        </CardContent>
                    </Card>

                    <Card id="security" className="settings-section">
                        <CardHeader>
                            <CardTitle>Security</CardTitle>
                        </CardHeader>
                        <CardContent className="settings-form">
                            <div className="form-group-row">
                                <div className="form-group-info">
                                    <span className="font-medium">End-to-End Encryption</span>
                                    <span className="text-sm text-secondary">Encrypt files during transfer for extra security.</span>
                                </div>
                                <div className="form-group-input">
                                    <div 
                                        className={`toggle-switch ${settings.encryptionEnabled ? 'active' : ''}`}
                                        onClick={() => updateSetting('encryptionEnabled', !settings.encryptionEnabled)}
                                    ></div>
                                </div>
                            </div>
                        </CardContent>
                    </Card>

                    <Card id="network" className="settings-section">
                        <CardHeader>
                            <CardTitle>Network</CardTitle>
                        </CardHeader>
                        <CardContent className="settings-form">
                            <div className="form-group-row">
                                <div className="form-group-info">
                                    <span className="font-medium">Device ID</span>
                                    <span className="text-sm text-secondary">Unique identifier for this device.</span>
                                </div>
                                <div className="form-group-input">
                                    <Input 
                                        value={deviceId || ''}
                                        disabled
                                        className="text-secondary"
                                    />
                                </div>
                            </div>
                        </CardContent>
                    </Card>

                    <Card id="appearance" className="settings-section">
                        <CardHeader>
                            <CardTitle>Appearance</CardTitle>
                        </CardHeader>
                        <CardContent className="settings-form">
                            <div className="form-group-row">
                                <div className="form-group-info">
                                    <span className="font-medium">Theme</span>
                                    <span className="text-sm text-secondary">Choose your preferred color scheme.</span>
                                </div>
                                <div className="form-group-input">
                                    <div className="theme-selector">
                                        <button 
                                            className={`theme-option ${theme === 'light' ? 'active' : ''}`}
                                            onClick={() => handleThemeChange('light')}
                                        >
                                            <Moon size={18} />
                                            Light
                                        </button>
                                        <button 
                                            className={`theme-option ${theme === 'dark' ? 'active' : ''}`}
                                            onClick={() => handleThemeChange('dark')}
                                        >
                                            <Moon size={18} />
                                            Dark
                                        </button>
                                        <button 
                                            className={`theme-option ${theme === 'system' ? 'active' : ''}`}
                                            onClick={() => handleThemeChange('system')}
                                        >
                                            <Monitor size={18} />
                                            System
                                        </button>
                                    </div>
                                </div>
                            </div>
                        </CardContent>
                    </Card>
                </div>
            </div>
        </div>
    );
}
