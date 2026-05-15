import { useEffect, useMemo, useState } from 'react';
import { io } from 'socket.io-client';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
} from 'recharts';
import { API_BASE, apiGet, apiPost } from '../api';

const CHART_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#a855f7', '#ef4444'];

/**
 * Admin dashboard: login with default seeded user, then live stats over Socket.io
 * plus REST snapshot. Shows total votes, per-nominee counts, bar and pie charts.
 */
export default function AdminPage() {
  const [token, setToken] = useState(() => localStorage.getItem('pollAdminToken') || '');
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('');
  const [loginError, setLoginError] = useState('');
  const [stats, setStats] = useState(null);
  const [socketError, setSocketError] = useState('');

  const chartData = useMemo(() => {
    if (!stats?.nominees) return [];
    return stats.nominees.map((n) => ({ name: n.name, votes: n.voteCount }));
  }, [stats]);

  useEffect(() => {
    if (!token) return undefined;

    let socket;
    async function snapshot() {
      try {
        const data = await apiGet('/api/stats', {
          headers: { Authorization: `Bearer ${token}` },
        });
        setStats(data);
      } catch {
        localStorage.removeItem('pollAdminToken');
        setToken('');
      }
    }

    snapshot();

    const url = API_BASE || window.location.origin;
    socket = io(url, {
      path: '/socket.io',
      auth: { token },
      transports: ['websocket', 'polling'],
    });

    socket.on('connect', () => setSocketError(''));
    socket.on('connect_error', (err) => {
      setSocketError(err.message || 'Socket connection failed');
    });
    socket.on('stats', (payload) => setStats(payload));

    return () => {
      socket.disconnect();
    };
  }, [token]);

  async function onLogin(e) {
    e.preventDefault();
    setLoginError('');
    try {
      const res = await apiPost('/api/auth/login', { username, password });
      localStorage.setItem('pollAdminToken', res.token);
      setToken(res.token);
      setPassword('');
    } catch (err) {
      setLoginError(err.message || 'Login failed');
    }
  }

  function logout() {
    localStorage.removeItem('pollAdminToken');
    setToken('');
    setStats(null);
  }

  if (!token) {
    return (
      <section className="card narrow">
        <h1>Admin sign in</h1>
        <p className="lede">Use the default admin account from the README after seeding.</p>
        <form onSubmit={onLogin} className="stack">
          <label className="field">
            <span>Username</span>
            <input value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" />
          </label>
          <label className="field">
            <span>Password</span>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
            />
          </label>
          {loginError ? (
            <p className="banner error" role="alert">
              {loginError}
            </p>
          ) : null}
          <button type="submit" className="btn primary">
            Sign in
          </button>
        </form>
      </section>
    );
  }

  return (
    <section className="card admin">
      <div className="admin-header">
        <div>
          <h1>Live results</h1>
          <p className="lede">Updates in real time when audience members vote.</p>
        </div>
        <button type="button" className="btn ghost" onClick={logout}>
          Sign out
        </button>
      </div>

      {socketError ? (
        <p className="banner error" role="status">
          {socketError}
        </p>
      ) : null}

      {stats ? (
        <>
          <div className="stat-total">
            <span className="stat-label">Total votes</span>
            <span className="stat-value">{stats.totalVotes}</span>
          </div>

          <h2 className="h2">Votes by nominee</h2>
          <ul className="count-grid">
            {stats.nominees.map((n) => (
              <li key={n.id} className="count-pill">
                <span className="count-name">{n.name}</span>
                <span className="count-num">{n.voteCount}</span>
              </li>
            ))}
          </ul>

          <div className="charts">
            <div className="chart-box">
              <h3 className="h3">Horizontal bar chart</h3>
              <div className="chart-inner tall">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} layout="vertical" margin={{ left: 8, right: 16 }}>
                    <XAxis type="number" allowDecimals={false} />
                    <YAxis type="category" dataKey="name" width={120} tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="votes" fill="#3b82f6" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className="chart-box">
              <h3 className="h3">Pie chart</h3>
              <div className="chart-inner">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={chartData}
                      dataKey="votes"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={100}
                      label
                    >
                      {chartData.map((_, i) => (
                        <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </>
      ) : (
        <p className="muted">Loading stats…</p>
      )}
    </section>
  );
}
