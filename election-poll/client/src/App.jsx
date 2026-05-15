import { Routes, Route, Link, Navigate } from 'react-router-dom';
import VotePage from './pages/VotePage';
import AdminPage from './pages/AdminPage';

/**
 * Two sections: public voting and admin dashboard (login-gated inside AdminPage).
 */
export default function App() {
  return (
    <div className="app-shell">
      <header className="top-bar">
        <Link to="/" className="brand">
          Election Poll
        </Link>
        <nav className="nav-links">
          <Link to="/">Vote</Link>
          <Link to="/admin">Admin</Link>
        </nav>
      </header>
      <main className="main-content">
        <Routes>
          <Route path="/" element={<VotePage />} />
          <Route path="/admin" element={<AdminPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  );
}
