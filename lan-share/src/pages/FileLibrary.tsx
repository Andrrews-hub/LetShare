import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/Table';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Modal } from '../components/ui/Modal';
import { Skeleton } from '../components/ui/Skeleton';
import {
    FileText,
    Image as ImageIcon,
    Film,
    Search,
    Grid,
    List,
    Download,
    Trash2,
    HardDrive,
    Folder as FolderIcon,
    ChevronRight,
    Home,
    Loader2,
    Edit
} from 'lucide-react';
import { filesApi } from '../api';
import type { FileRecord } from '../types';
import './FileLibrary.css';

type BreadcrumbNode = {
    id: number | null;
    name: string;
};

export function FileLibrary() {
    const [files, setFiles] = useState<FileRecord[]>([]);
    const [loading, setLoading] = useState(true);
    const [currentFolderId, setCurrentFolderId] = useState<number | null>(null);
    const [breadcrumbs, setBreadcrumbs] = useState<BreadcrumbNode[]>([{ id: null, name: 'Root' }]);
    const [fileToDelete, setFileToDelete] = useState<FileRecord | null>(null);
    const [viewMode, setViewMode] = useState<'list' | 'grid'>('list');
    const [searchQuery, setSearchQuery] = useState('');
    const [downloadingId, setDownloadingId] = useState<number | null>(null);
    const [editingFile, setEditingFile] = useState<FileRecord | null>(null);
    const [editName, setEditName] = useState('');

    useEffect(() => {
        fetchFiles();
    }, [currentFolderId]);

    const fetchFiles = async () => {
        setLoading(true);
        try {
            const data = await filesApi.browseFiles(currentFolderId || undefined);
            setFiles(data.files);
        } catch (err) {
            console.error('Error fetching files:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleDownload = async (file: FileRecord) => {
        setDownloadingId(file.id);
        try {
            const blob = await filesApi.downloadFile(file.id);
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = file.filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        } catch (err) {
            console.error('Error downloading file:', err);
        } finally {
            setDownloadingId(null);
        }
    };

    const handleDeleteClick = (file: FileRecord) => {
        setFileToDelete(file);
    };

    const confirmDelete = async () => {
        if (!fileToDelete) return;
        
        try {
            await filesApi.deleteFile(fileToDelete.id);
            await fetchFiles();
        } catch (err) {
            console.error('Error deleting file:', err);
        }
        setFileToDelete(null);
    };

    const handleNavigate = (file: FileRecord) => {
        if (file.is_directory) {
            setCurrentFolderId(file.id);
            setBreadcrumbs((prev) => [...prev, { id: file.id, name: file.filename }]);
        }
    };

    const handleBreadcrumbClick = (index: number, breadcrumb: BreadcrumbNode) => {
        setCurrentFolderId(breadcrumb.id);
        setBreadcrumbs((prev) => prev.slice(0, index + 1));
    };

    const handleEditStart = (file: FileRecord) => {
        setEditingFile(file);
        setEditName(file.filename);
    };

    const handleEditSave = async () => {
        if (!editingFile || !editName.trim()) return;

        try {
            await filesApi.updateFile(editingFile.id, { filename: editName.trim() });
            await fetchFiles();
        } catch (err) {
            console.error('Error renaming file:', err);
        }
        setEditingFile(null);
        setEditName('');
    };

    const getFileIcon = (mimeType: string, isDirectory: boolean) => {
        if (isDirectory) {
            return (
                <div className="file-type-icon folder">
                    <FolderIcon size={18} />
                </div>
            );
        }
        if (mimeType.startsWith('image/')) {
            return (
                <div className="file-type-icon image">
                    <ImageIcon size={18} />
                </div>
            );
        }
        if (mimeType.startsWith('video/')) {
            return (
                <div className="file-type-icon video">
                    <Film size={18} />
                </div>
            );
        }
        if (mimeType.includes('pdf') || mimeType.includes('document') || mimeType.includes('text')) {
            return (
                <div className="file-type-icon document">
                    <FileText size={18} />
                </div>
            );
        }
        return (
            <div className="file-type-icon">
                <FileText size={18} />
            </div>
        );
    };

    const formatBytes = (bytes: number): string => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    };

    const formatDate = (dateStr: string): string => {
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-US', { 
            month: 'short', 
            day: 'numeric', 
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    const filteredFiles = searchQuery 
        ? files.filter(f => f.filename.toLowerCase().includes(searchQuery.toLowerCase()))
        : files;

    const totalSize = files.reduce((acc, f) => acc + f.size_bytes, 0);

    return (
        <div className="page-container animate-fade-in">
            <div className="page-header">
                <div>
                    <h2>File Library</h2>
                    <p className="text-secondary">Browse and manage your received files</p>
                </div>
            </div>

            <div className="file-library-controls">
                <div className="search-box">
                    <Input
                        placeholder="Search files..."
                        leftIcon={<Search size={18} />}
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                    />
                </div>
                <div className="view-toggle">
                    <button 
                        className={`view-btn ${viewMode === 'list' ? 'active' : ''}`}
                        onClick={() => setViewMode('list')}
                    >
                        <List size={18} />
                    </button>
                    <button 
                        className={`view-btn ${viewMode === 'grid' ? 'active' : ''}`}
                        onClick={() => setViewMode('grid')}
                    >
                        <Grid size={18} />
                    </button>
                </div>
            </div>

            <div className="file-library-content">
                <Card>
                    <CardHeader>
                        <CardTitle>Files</CardTitle>
                    </CardHeader>
                    <CardContent className="p-0">
                        <div className="breadcrumbs">
                            {breadcrumbs.map((crumb, index) => (
                                <span key={index}>
                                    {index > 0 && <ChevronRight size={14} className="breadcrumb-sep" />}
                                    <button 
                                        className={`breadcrumb-item ${index === breadcrumbs.length - 1 ? 'active' : ''}`}
                                        onClick={() => handleBreadcrumbClick(index, crumb)}
                                    >
                                        {index === 0 ? <Home size={14} /> : null}
                                        {crumb.name}
                                    </button>
                                </span>
                            ))}
                        </div>

                        {loading ? (
                            <div className="loading-state">
                                {[1, 2, 3, 4, 5].map(i => (
                                    <div key={i} className="skeleton-row">
                                        <Skeleton className="h-12 w-full" />
                                    </div>
                                ))}
                            </div>
                        ) : filteredFiles.length === 0 ? (
                            <div className="empty-state p-8 text-center">
                                <p className="text-secondary">No files in this folder. Received files will appear here.</p>
                            </div>
                        ) : viewMode === 'list' ? (
                            <Table>
                                <TableHeader>
                                    <TableRow>
                                        <TableHead>Name</TableHead>
                                        <TableHead>Size</TableHead>
                                        <TableHead>Type</TableHead>
                                        <TableHead>Date</TableHead>
                                        <TableHead className="text-right">Actions</TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {filteredFiles.map(file => (
                                        <TableRow 
                                            key={file.id} 
                                            onClick={() => handleNavigate(file)}
                                            className={file.is_directory ? 'clickable' : ''}
                                        >
                                            <TableCell>
                                                <div className="file-name-cell">
                                                    {getFileIcon(file.mime_type, file.is_directory)}
                                                    <span>{file.filename}</span>
                                                </div>
                                            </TableCell>
                                            <TableCell>
                                                {file.is_directory ? '--' : formatBytes(file.size_bytes)}
                                            </TableCell>
                                            <TableCell>
                                                <Badge variant="neutral">
                                                    {file.is_directory ? 'Folder' : file.mime_type.split('/')[1] || 'File'}
                                                </Badge>
                                            </TableCell>
                                            <TableCell>{formatDate(file.created_at)}</TableCell>
                                            <TableCell className="text-right">
                                                <div className="action-buttons">
                                                    {!file.is_directory && (
                                                        <Button 
                                                            variant="ghost" 
                                                            size="sm"
                                                            icon={downloadingId === file.id ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} />}
                                                            disabled={downloadingId === file.id}
                                                            onClick={(e) => {
                                                                e.stopPropagation();
                                                                handleDownload(file);
                                                            }}
                                                        />
                                                    )}
                                                    <Button 
                                                        variant="ghost" 
                                                        size="sm"
                                                        icon={<Edit size={16} />}
                                                        onClick={(e) => {
                                                            e.stopPropagation();
                                                            handleEditStart(file);
                                                        }}
                                                    />
                                                    <Button 
                                                        variant="ghost" 
                                                        size="sm" 
                                                        className="text-error"
                                                        icon={<Trash2 size={16} />}
                                                        onClick={(e) => {
                                                            e.stopPropagation();
                                                            handleDeleteClick(file);
                                                        }}
                                                    />
                                                </div>
                                            </TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        ) : (
                            <div className="files-grid">
                                {filteredFiles.map(file => (
                                    <Card 
                                        key={file.id} 
                                        className="file-grid-item"
                                        onClick={() => handleNavigate(file)}
                                    >
                                        <CardContent className="file-grid-content">
                                            {getFileIcon(file.mime_type, file.is_directory)}
                                            <span className="file-grid-name">{file.filename}</span>
                                            <span className="file-grid-size">
                                                {file.is_directory ? 'Folder' : formatBytes(file.size_bytes)}
                                            </span>
                                        </CardContent>
                                    </Card>
                                ))}
                            </div>
                        )}
                    </CardContent>
                </Card>

                <div className="storage-info">
                    <HardDrive size={16} className="text-secondary" />
                    <span className="text-sm text-secondary">
                        {files.length} items • {formatBytes(totalSize)} used
                    </span>
                </div>
            </div>

            <Modal
                isOpen={!!fileToDelete}
                onClose={() => setFileToDelete(null)}
                title="Delete File"
                description={`Are you sure you want to delete "${fileToDelete?.filename}"? This action cannot be undone.`}
                primaryActionLabel="Delete"
                primaryActionVariant="danger"
                onPrimaryAction={confirmDelete}
                icon={<Trash2 size={24} />}
            />

            <Modal
                isOpen={!!editingFile}
                onClose={() => setEditingFile(null)}
                title="Rename File"
                description="Enter a new name for the file."
                primaryActionLabel="Save"
                onPrimaryAction={handleEditSave}
                icon={<Edit size={24} />}
            >
                <Input
                    value={editName}
                    onChange={(e) => setEditName(e.target.value)}
                    placeholder="File name"
                />
            </Modal>
        </div>
    );
}
