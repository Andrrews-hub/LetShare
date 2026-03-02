import { Link, useLocation } from 'react-router-dom';
import { 
  LayoutDashboard, 
  MonitorSmartphone, 
  Send, 
  DownloadCloud, 
  Activity, 
  Link as LinkIcon, 
  FolderSearch, 
  History, 
  Settings 
} from 'lucide-react';
import './Sidebar.css';

const NAV_ITEMS = [
  { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  { name: 'Devices', path: '/devices', icon: MonitorSmartphone },
  { name: 'Send', path: '/send', icon: Send },
  { name: 'Receive', path: '/receive', icon: DownloadCloud },
  { name: 'Transfers', path: '/transfers', icon: Activity },
  { name: 'Share Links', path: '/share-links', icon: LinkIcon },
  { name: 'File Library', path: '/library', icon: FolderSearch },
  { name: 'History', path: '/history', icon: History },
];

export function Sidebar() {
  const location = useLocation();

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-logo">
          <Send size={24} className="brand-icon" />
        </div>
        <span className="brand-name">LAN Share</span>
      </div>

      <nav className="sidebar-nav">
        <ul>
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path || (item.path !== '/' && location.pathname.startsWith(item.path));
            return (
              <li key={item.path}>
                <Link to={item.path} className={`nav-link ${isActive ? 'active' : ''}`}>
                  <Icon size={20} className="nav-icon" />
                  <span className="nav-text">{item.name}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>

      <div className="sidebar-footer">
        <Link to="/settings" className={`nav-link ${location.pathname === '/settings' ? 'active' : ''}`}>
          <Settings size={20} className="nav-icon" />
          <span className="nav-text">Settings</span>
        </Link>
      </div>
    </aside>
  );
}
