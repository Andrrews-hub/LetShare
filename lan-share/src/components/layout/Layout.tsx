import { useState, useCallback, useEffect } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { TopBar } from './TopBar';
import { UploadCloud } from 'lucide-react';
import './Layout.css';

export function Layout() {
    const [isDraggingOverall, setIsDraggingOverall] = useState(false);
    const navigate = useNavigate();
    const location = useLocation();

    // Set up global drag listeners on the window object
    const handleDragEnter = useCallback((e: DragEvent) => {
        // Only show overlay if it's files being dragged, and we aren't already on the send page
        if (e.dataTransfer?.types.includes('Files') && location.pathname !== '/send') {
            e.preventDefault();
            setIsDraggingOverall(true);
        }
    }, [location.pathname]);

    const handleDragOver = useCallback((e: DragEvent) => {
        if (location.pathname !== '/send') {
            e.preventDefault(); // Necessary to allow dropping
        }
    }, [location.pathname]);

    const handleDragLeave = useCallback((e: DragEvent) => {
        if (location.pathname !== '/send') {
            e.preventDefault();
            // If the mouse leaves the window (client coordinates 0,0)
            if (e.clientX === 0 && e.clientY === 0) {
                setIsDraggingOverall(false);
            }
        }
    }, [location.pathname]);

    const handleDrop = useCallback((e: DragEvent) => {
        if (location.pathname !== '/send') {
            e.preventDefault();
            setIsDraggingOverall(false);

            if (e.dataTransfer?.files && e.dataTransfer.files.length > 0) {
                // Navigate to the send page and pass the files
                navigate('/send', { state: { droppedFiles: Array.from(e.dataTransfer.files) } });
            }
        }
    }, [navigate, location.pathname]);

    useEffect(() => {
        window.addEventListener('dragenter', handleDragEnter);
        window.addEventListener('dragover', handleDragOver);
        window.addEventListener('dragleave', handleDragLeave);
        window.addEventListener('drop', handleDrop);

        return () => {
            window.removeEventListener('dragenter', handleDragEnter);
            window.removeEventListener('dragover', handleDragOver);
            window.removeEventListener('dragleave', handleDragLeave);
            window.removeEventListener('drop', handleDrop);
        };
    }, [handleDragEnter, handleDragOver, handleDragLeave, handleDrop]);

    return (
        <div className="app-container">
            {isDraggingOverall && (
                <div className="global-drag-overlay animate-fade-in">
                    <div className="global-drag-content animate-scale-in">
                        <UploadCloud size={64} className="text-primary mb-4" />
                        <h2>Drop to Send File</h2>
                        <p className="text-secondary">Release your mouse to select devices and send</p>
                    </div>
                </div>
            )}

            <Sidebar />
            <div className="main-content">
                <TopBar />
                <main className="page-scroll-area">
                    <Outlet />
                </main>
            </div>
        </div>
    );
}
