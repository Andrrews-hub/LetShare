import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Skeleton } from '../components/ui/Skeleton';
import {
    Link as LinkIcon,
    Copy,
    QrCode,
    Trash2,
    Clock,
    Download,
    Plus,
    Loader2,
    Check
} from 'lucide-react';
import { sharesApi, filesApi } from '../api';
import type { ShareLink, FileRecord } from '../types';
import './ShareLinks.css';

export function ShareLinks() {
    const [shares, setShares] = useState<ShareLink[]>([]);
    const [files, setFiles] = useState<FileRecord[]>([]);
    const [loading, setLoading] = useState(true);
    const [showCreateModal, setShowCreateModal] = useState(false);
    const [selectedFile, setSelectedFile] = useState<FileRecord | null>(null);
    const [creating, setCreating] = useState(false);
    const [deletingId, setDeletingId] = useState<number | null>(null);
    const [copiedId, setCopiedId] = useState<number | null>(null);

    const deviceIdNum = 1; // This would need to be fetched from the device registration

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        setLoading(true);
        try {
            // Get files for this device
            const filesData = await filesApi.listFiles({ limit: 100 });
            setFiles(filesData.files);

            // Get share links
            const sharesData = await sharesApi.listShareLinks(deviceIdNum);
            setShares(sharesData.links);
        } catch (err) {
            console.error('Error fetching data:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleCreateLink = async () => {
        if (!selectedFile) return;

        setCreating(true);
        try {
            await sharesApi.createShareLink({
                owner_device_id: deviceIdNum,
                file_record_id: selectedFile.id,
                allow_download: true,
                allow_upload: false,
                title: selectedFile.filename,
            });
            await fetchData();
            setShowCreateModal(false);
            setSelectedFile(null);
        } catch (err) {
            console.error('Error creating share link:', err);
        } finally {
            setCreating(false);
        }
    };

    const handleDeleteLink = async (shareId: number) => {
        setDeletingId(shareId);
        try {
            await sharesApi.deleteShareLink(shareId, deviceIdNum);
            await fetchData();
        } catch (err) {
            console.error('Error deleting share link:', err);
        } finally {
            setDeletingId(null);
        }
    };

    const copyToClipboard = async (share: ShareLink) => {
        const url = `${window.location.origin}/share/${share.token}`;
        await navigator.clipboard.writeText(url);
        setCopiedId(share.id);
        setTimeout(() => setCopiedId(null), 2000);
    };

    const formatBytes = (bytes: number): string => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    };

    const getTimeRemaining = (expiresAt: string | null): string => {
        if (!expiresAt) return 'No expiry';
        
        const now = new Date();
        const expiry = new Date(expiresAt);
        const diff = expiry.getTime() - now.getTime();
        
        if (diff < 0) return 'Expired';
        
        const hours = Math.floor(diff / 3600000);
        const days = Math.floor(hours / 24);
        
        if (days > 0) return `Expires in ${days}d`;
        if (hours > 0) return `Expires in ${hours}h`;
        return 'Expiring soon';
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

    const activeShares = shares.filter(s => s.is_active);

    return (
        <div className="page-container animate-fade-in">
            <div className="page-header">
                <div>
                    <h2>Share Links</h2>
                    <p className="text-secondary">Generate local links to share files without the app</p>
                </div>
                <div className="header-actions">
                    <Button variant="primary" icon={<Plus size={18} />} onClick={() => setShowCreateModal(true)}>
                        Create Link
                    </Button>
                </div>
            </div>

            {showCreateModal && (
                <Card className="mb-4">
                    <CardHeader>
                        <CardTitle>Create Share Link</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="form-group">
                            <label className="text-sm font-medium">Select File</label>
                            <div className="file-list mt-2">
                                {files.map(file => (
                                    <div 
                                        key={file.id}
                                        className={`file-option ${selectedFile?.id === file.id ? 'selected' : ''}`}
                                        onClick={() => setSelectedFile(file)}
                                    >
                                        <LinkIcon size={16} />
                                        <span>{file.filename}</span>
                                        <span className="text-secondary text-sm">{formatBytes(file.size_bytes)}</span>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </CardContent>
                    <CardFooter>
                        <Button variant="outline" onClick={() => setShowCreateModal(false)}>Cancel</Button>
                        <Button 
                            variant="primary" 
                            disabled={!selectedFile || creating}
                            onClick={handleCreateLink}
                            icon={creating ? <Loader2 size={18} className="animate-spin" /> : undefined}
                        >
                            {creating ? 'Creating...' : 'Create Link'}
                        </Button>
                    </CardFooter>
                </Card>
            )}

            <div className="share-links-layout">
                <div className="share-links-main">
                    <h3>Active Links ({activeShares.length})</h3>

                    {loading ? (
                        <div className="links-grid mt-4">
                            {[1, 2, 3].map(i => (
                                <Card key={i} className="link-card">
                                    <CardContent className="p-4">
                                        <Skeleton className="h-20 w-full" />
                                    </CardContent>
                                </Card>
                            ))}
                        </div>
                    ) : activeShares.length === 0 ? (
                        <Card className="mt-4">
                            <CardContent className="p-8 text-center">
                                <p className="text-secondary">No share links yet. Create one to share files.</p>
                            </CardContent>
                        </Card>
                    ) : (
                        <div className="links-grid mt-4">
                            {activeShares.map(share => (
                                <Card key={share.id} className="link-card">
                                    <CardHeader className="link-header">
                                        <div className="link-title-wrapper">
                                            <div className="link-icon">
                                                <LinkIcon size={20} />
                                            </div>
                                            <div>
                                                <CardTitle className="link-title">{share.title || 'Shared File'}</CardTitle>
                                                <p className="link-meta">ID: {share.file_record_id}</p>
                                            </div>
                                        </div>
                                        <Badge variant={share.expires_at ? 'warning' : 'success'}>
                                            {getTimeRemaining(share.expires_at)}
                                        </Badge>
                                    </CardHeader>
                                    <CardContent>
                                        <div className="link-url-container">
                                            <span className="link-url">http://192.168.1.x:8080/s/{share.token}</span>
                                            <button 
                                                className="icon-btn ghost"
                                                onClick={() => copyToClipboard(share)}
                                            >
                                                {copiedId === share.id ? <Check size={16} className="text-success" /> : <Copy size={16} />}
                                            </button>
                                        </div>

                                        <div className="link-stats mt-4">
                                            <div className="stat-pill">
                                                <Download size={14} className="text-secondary" />
                                                <span className="text-sm">{share.access_count} Downloads</span>
                                            </div>
                                            <div className="stat-pill">
                                                <Clock size={14} className="text-secondary" />
                                                <span className="text-sm">Created {formatTimeAgo(share.created_at)}</span>
                                            </div>
                                        </div>
                                    </CardContent>
                                    <CardFooter className="link-footer">
                                        <Button variant="outline" size="sm" icon={<QrCode size={16} />}>QR Code</Button>
                                        <Button 
                                            variant="ghost" 
                                            size="sm" 
                                            className="text-error" 
                                            icon={deletingId === share.id ? <Loader2 size={16} className="animate-spin" /> : <Trash2 size={16} />}
                                            disabled={deletingId !== null}
                                            onClick={() => handleDeleteLink(share.id)}
                                        >
                                            Revoke
                                        </Button>
                                    </CardFooter>
                                </Card>
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
