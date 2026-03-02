import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useEffect } from 'react';
import { Layout } from './components/layout/Layout';
import { Dashboard } from './pages/Dashboard';
import { Devices } from './pages/Devices';
import { Send } from './pages/Send';
import { Receive } from './pages/Receive';
import { Transfers } from './pages/Transfers';
import { ShareLinks } from './pages/ShareLinks';
import { FileLibrary } from './pages/FileLibrary';
import { History } from './pages/History';
import { Settings } from './pages/Settings';

function App() {
  // Initialize dark mode based on system preference or saved setting.
  // This triggers a save to help with TS Server module resolution.
  useEffect(() => {
    const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    if (isDark) {
      document.body.setAttribute('data-theme', 'dark');
    }
  }, []);

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="devices" element={<Devices />} />
          <Route path="send" element={<Send />} />
          <Route path="receive" element={<Receive />} />
          <Route path="transfers" element={<Transfers />} />
          <Route path="share-links" element={<ShareLinks />} />
          <Route path="library" element={<FileLibrary />} />
          <Route path="history" element={<History />} />
          <Route path="settings" element={<Settings />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
