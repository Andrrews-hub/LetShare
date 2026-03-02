import React from 'react';
import './Button.css';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger' | 'success';
    size?: 'sm' | 'md' | 'lg';
    icon?: React.ReactNode;
    fullWidth?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
    ({ className = '', variant = 'primary', size = 'md', icon, fullWidth, children, ...props }, ref) => {
        return (
            <button
                ref={ref}
                className={`btn btn-${variant} btn-${size} ${fullWidth ? 'w-full' : ''} ${className}`}
                {...props}
            >
                {icon && <span className="btn-icon">{icon}</span>}
                {children}
            </button>
        );
    }
);

Button.displayName = 'Button';
