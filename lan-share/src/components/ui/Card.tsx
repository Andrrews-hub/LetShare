import React from 'react';
import './Card.css';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
    children: React.ReactNode;
}

export function Card({ children, className = '', ...props }: CardProps) {
    return (
        <div className={`card ${className}`} {...props}>
            {children}
        </div>
    );
}

export function CardHeader({ children, className = '', ...props }: CardProps) {
    return <div className={`card-header ${className}`} {...props}>{children}</div>;
}

export function CardTitle({ children, className = '', ...props }: CardProps) {
    return <h3 className={`card-title ${className}`} {...props}>{children}</h3>;
}

export function CardContent({ children, className = '', ...props }: CardProps) {
    return <div className={`card-content ${className}`} {...props}>{children}</div>;
}

export function CardFooter({ children, className = '', ...props }: CardProps) {
    return <div className={`card-footer ${className}`} {...props}>{children}</div>;
}
