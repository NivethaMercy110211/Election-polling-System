import { useEffect, useState } from 'react';
import { apiGet, apiPost } from '../api';

/**
 * Audience view: list nominees, enforce one vote per session via server session + DB.
 */
export default function VotePage() {
  const [nominees, setNominees] = useState([]);
  const [hasVoted, setHasVoted] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [selectedId, setSelectedId] = useState(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoading(true);
      setError('');
      try {
        const [list, status] = await Promise.all([
          apiGet('/api/nominees'),
          apiGet('/api/vote-status'),
        ]);
        if (!cancelled) {
          setNominees(list);
          setHasVoted(status.hasVoted);
        }
      } catch (e) {
        if (!cancelled) setError(e.message || 'Failed to load');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  async function onVote(e) {
    e.preventDefault();
    if (selectedId == null || hasVoted) return;
    setSubmitting(true);
    setError('');
    try {
      await apiPost('/api/vote', { nomineeId: selectedId });
      setHasVoted(true);
    } catch (err) {
      setError(err.message || 'Vote failed');
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return <p className="muted">Loading nominees…</p>;
  }

  return (
    <section className="card">
      <h1>Cast your vote</h1>
      <p className="lede">Select one nominee. You may vote only once per browser session.</p>

      {hasVoted ? (
        <div className="banner success" role="status">
          Thank you — your vote has been recorded.
        </div>
      ) : (
        <form onSubmit={onVote} className="vote-form">
          <ul className="nominee-list">
            {nominees.map((n) => (
              <li key={n.id}>
                <label className="nominee-option">
                  <input
                    type="radio"
                    name="nominee"
                    value={n.id}
                    checked={selectedId === n.id}
                    onChange={() => setSelectedId(n.id)}
                  />
                  <span>{n.name}</span>
                </label>
              </li>
            ))}
          </ul>
          {error ? (
            <p className="banner error" role="alert">
              {error}
            </p>
          ) : null}
          <button type="submit" className="btn primary" disabled={selectedId == null || submitting}>
            {submitting ? 'Submitting…' : 'Submit vote'}
          </button>
        </form>
      )}
    </section>
  );
}
