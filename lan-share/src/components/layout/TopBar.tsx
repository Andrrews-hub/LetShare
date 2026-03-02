import { Search, Bell, HelpCircle, User } from 'lucide-react';
import './TopBar.css';

export function TopBar() {
    return (
        <header className="topbar">
            <div className="topbar-search">
                <div className="search-input-wrapper">
                    <Search size={18} className="search-icon" />
                    <input
                        type="text"
                        placeholder="Search devices, files, or history..."
                        className="search-input"
                    />
                </div>
            </div>

            <div className="topbar-actions">
                <div className="device-status">
                    <span className="status-dot online"></span>
                    <span className="device-name">My MacBook Pro</span>
                </div>

                <button className="action-button icon-btn" aria-label="Notifications">
                    <Bell size={20} />
                    <span className="notification-badge"></span>
                </button>

                <button className="action-button icon-btn" aria-label="Help">
                    <HelpCircle size={20} />
                </button>

                <div className="user-profile">
                    <div className="avatar">
                        <User size={18} />
                    </div>
                </div>
            </div>
        </header>
    );
}
