import React, { useEffect, useRef } from 'react';
import { X } from 'lucide-react';
import { Button } from './Button';
import './Modal.css';

interface ModalProps {
    isOpen: boolean;
    onClose: () => void;
    title: string;
    description?: string;
    children?: React.ReactNode;
    primaryActionLabel?: string;
    primaryActionVariant?: 'primary' | 'danger' | 'warning' | 'success';
    onPrimaryAction?: () => void;
    secondaryActionLabel?: string;
    onSecondaryAction?: () => void;
    icon?: React.ReactNode;
}

export function Modal({
    isOpen,
    onClose,
    title,
    description,
    children,
    primaryActionLabel,
    primaryActionVariant = 'primary',
    onPrimaryAction,
    secondaryActionLabel = 'Cancel',
    onSecondaryAction,
    icon
}: ModalProps) {
    const modalRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const handleEscape = (e: KeyboardEvent) => {
            if (e.key === 'Escape') {
                onClose();
            }
        };

        if (isOpen) {
            document.addEventListener('keydown', handleEscape);
            document.body.style.overflow = 'hidden'; // Prevent background scrolling
        }

        return () => {
            document.removeEventListener('keydown', handleEscape);
            document.body.style.overflow = '';
        };
    }, [isOpen, onClose]);

    if (!isOpen) return null;

    const handleBackdropClick = (e: React.MouseEvent<HTMLDivElement>) => {
        if (e.target === e.currentTarget) {
            onClose();
        }
    };

    const handleSecondary = () => {
        if (onSecondaryAction) {
            onSecondaryAction();
        } else {
            onClose();
        }
    };

    return (
        <div className="modal-backdrop animate-fade-in" onClick={handleBackdropClick}>
            <div
                className="modal-container animate-scale-in"
                ref={modalRef}
                role="dialog"
                aria-modal="true"
                aria-labelledby="modal-title"
            >
                <div className="modal-header">
                    <div className="modal-title-group">
                        {icon && <div className={`modal-icon ${primaryActionVariant}`}>{icon}</div>}
                        <h3 id="modal-title" className="modal-title">{title}</h3>
                    </div>
                    <button className="icon-btn close-btn" onClick={onClose} aria-label="Close modal">
                        <X size={20} />
                    </button>
                </div>

                <div className="modal-content">
                    {description && <p className="modal-description">{description}</p>}
                    {children}
                </div>

                <div className="modal-footer">
                    {secondaryActionLabel && (
                        <Button variant="outline" onClick={handleSecondary}>
                            {secondaryActionLabel}
                        </Button>
                    )}
                    {primaryActionLabel && onPrimaryAction && (
                        <Button variant={primaryActionVariant === 'danger' ? 'primary' : primaryActionVariant} className={primaryActionVariant === 'danger' ? 'bg-error text-white hover-bg-error-dark' : ''} onClick={onPrimaryAction}>
                            {primaryActionLabel}
                        </Button>
                    )}
                </div>
            </div>
        </div>
    );
}
