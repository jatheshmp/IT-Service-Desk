import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, fmt } from "../api";
import { useAuth } from "../auth";

const STATUSES = ["New", "Assigned", "In Progress", "On Hold", "Resolved", "Closed"];

export default function Tickets() {
  const { isSupport } = useAuth();
  const [f, setF] = useState({ q: "", status: "", priority: "", mine: "" });
  const [tickets, setTickets] = useState(null);
  const [error, setError] = useState("");

  const load = (filters = f) => {
    const qs = new URLSearchParams(Object.entries(filters).filter(([, v]) => v)).toString();
    api.get("/tickets/?" + qs).then(setTickets).catch((e) => setError(e.message));
  };
  useEffect(() => { load(); /* initial load */ }, []); // eslint-disable-line

  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  return (
    <>
      <h2>Tickets</h2>
      <form className="card filters row" onSubmit={(e) => { e.preventDefault(); load(); }}>
        <div><label htmlFor="q">Search</label><input id="q" value={f.q} onChange={set("q")} placeholder="Title or description" /></div>
        <div><label htmlFor="s">Status</label><select id="s" value={f.status} onChange={set("status")}>
          <option value="">All</option>{STATUSES.map((s) => <option key={s}>{s}</option>)}</select></div>
        <div><label htmlFor="p">Priority</label><select id="p" value={f.priority} onChange={set("priority")}>
          <option value="">All</option>{["P1", "P2", "P3", "P4"].map((p) => <option key={p}>{p}</option>)}</select></div>
        {isSupport && <div><label htmlFor="m">Show</label><select id="m" value={f.mine} onChange={set("mine")}>
          <option value="">All tickets</option><option value="1">Assigned to me</option></select></div>}
        <button>Filter</button>
      </form>
      {error && <p className="err">{error}</p>}
      <div className="card" style={{ overflowX: "auto" }}>
        {!tickets ? <p className="loading">Loading…</p> : tickets.length ? (
          <table><thead><tr><th>#</th><th>Title</th><th>Type</th><th>Priority</th><th>Status</th><th>Assignee</th><th>SLA</th></tr></thead><tbody>
            {tickets.map((t) => (
              <tr key={t.id}><td>{t.id}</td>
                <td><Link to={`/tickets/${t.id}`}>{t.title}</Link><br /><span className="muted">{t.requester_name} · {t.category}</span></td>
                <td>{t.type}</td><td><span className={"tag " + t.priority}>{t.priority}</span></td><td>{t.status}</td>
                <td>{t.assignee_name || "Unassigned"}</td>
                <td>{t.breached ? <span className="breach">Breached</span> : <span className="fine">{t.is_open ? "Due " + fmt(t.sla_due_at) : "Met"}</span>}</td></tr>
            ))}</tbody></table>
        ) : <p className="muted">No tickets match. Clear the filters or <Link to="/tickets/new">create a ticket</Link>.</p>}
      </div>
    </>
  );
}
