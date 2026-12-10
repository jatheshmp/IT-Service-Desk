import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";

export default function Dashboard() {
  const { isSupport } = useAuth();
  const [d, setD] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api.get("/dashboard/").then(setD).catch((e) => setError(e.message)); }, []);
  if (error) return <p className="err">{error}</p>;
  if (!d) return <p className="loading">Loading…</p>;
  const { stats } = d;
  return (
    <>
      <h2>{isSupport ? "Service desk overview" : "My requests"}</h2>
      <div className="grid">
        <div className="stat"><b>{stats.open}</b><span>Open tickets</span></div>
        <div className={"stat " + (stats.breached ? "bad" : "")}><b>{stats.breached}</b><span>Past SLA deadline</span></div>
        <div className={"stat " + (stats.unassigned ? "warn" : "")}><b>{stats.unassigned}</b><span>Unassigned</span></div>
        <div className="stat"><b>{stats.resolved}</b><span>Resolved or closed</span></div>
      </div>
      <div className="two">
        <div className="card">
          <h3>{isSupport ? "Assigned to me" : "My open tickets"}</h3>
          {d.mine.length ? (
            <table><thead><tr><th>#</th><th>Title</th><th>Priority</th><th>Status</th></tr></thead><tbody>
              {d.mine.map((t) => (
                <tr key={t.id}><td>{t.id}</td><td><Link to={`/tickets/${t.id}`}>{t.title}</Link></td>
                  <td><span className={"tag " + t.priority}>{t.priority}</span></td><td>{t.status}</td></tr>
              ))}</tbody></table>
          ) : <p className="muted">Nothing open. <Link to="/tickets/new">Create a ticket</Link> if you need help.</p>}
        </div>
        <div className="card">
          <h3>By status</h3>
          <table><tbody>{d.by_status.map((s) => <tr key={s.label}><td>{s.label}</td><td>{s.count}</td></tr>)}</tbody></table>
          <h3 style={{ marginTop: 16 }}>Open by priority</h3>
          <table><tbody>{d.by_priority.map((p) => <tr key={p.label}><td><span className={"tag " + p.label}>{p.label}</span></td><td>{p.count}</td></tr>)}</tbody></table>
        </div>
      </div>
    </>
  );
}
