import React from 'react';
import './Input.css';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
    label?: string;
    error?: string;
    leftIcon?: React.ReactNode;
    rightIcon?: React.ReactNode;
    fullWidth?: boolean;
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
    ({ label, error, leftIcon, rightIcon, fullWidth, className = '', ...props }, ref) => {
        return (
            <div className={`input-wrapper ${fullWidth ? 'w-full' : ''} ${className}`}>
                {label && <label className="input-label">{label}</label>}
                <div className={`input-container ${error ? 'has-error' : ''}`}>
                    {leftIcon && <span className="input-icon left">{leftIcon}</span>}
                    <input
                        ref={ref}
                        className={`input-field ${leftIcon ? 'has-left-icon' : ''} ${rightIcon ? 'has-right-icon' : ''}`}
                        {...props}
                    />
                    {rightIcon && <span className="input-icon right">{rightIcon}</span>}
                </div>
                {error && <span className="input-error-text">{error}</span>}
            </div>
        );
    }
);

Input.displayName = 'Input';
