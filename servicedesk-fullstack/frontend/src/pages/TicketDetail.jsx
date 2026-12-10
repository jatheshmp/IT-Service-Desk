import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api, fmt } from "../api";
import { useAuth } from "../auth";

const LEVEL = { 1: "High", 2: "Medium", 3: "Low" };

export default function TicketDetail() {
  const { id } = useParams();
  const { isSupport } = useAuth();
  const [t, setT] = useState(null);
  const [agents, setAgents] = useState([]);
  const [body, setBody] = useState("");
  const [internal, setInternal] = useState(false);
  const [upd, setUpd] = useState({ status: "", assignee_id: "" });
  const [error, setError] = useState("");

  const load = useCallback(() => api.get(`/tickets/${id}/`).then(setT).catch((e) => setError(e.message)), [id]);
  useEffect(() => { load(); }, [load]);
  useEffect(() => { if (isSupport) api.get("/agents/").then(setAgents).catch(() => {}); }, [isSupport]);

  const run = async (fn) => { setError(""); try { setT(await fn()); } catch (x) { setError(x.message); } };
  const reply = (e) => { e.preventDefault(); run(() => api.post(`/tickets/${id}/comments/`, { body, is_internal: internal })).then(() => setBody("")); };
  const update = (e) => { e.preventDefault(); run(() => api.post(`/tickets/${id}/update/`, upd)).then(() => setUpd({ status: "", assignee_id: "" })); };

  if (!t) return error ? <p className="err">{error}</p> : <p className="loading">Loading…</p>;
  return (
    <>
      <h2>#{t.id} {t.title}</h2>
      {error && <p className="msg error">{error}</p>}
      <div className="two">
        <div>
          <div className="card"><h3>Description</h3><p style={{ whiteSpace: "pre-wrap" }}>{t.description}</p>
            {t.attachments.map((a) => <p key={a.id}><a href="#dl" onClick={(e) => { e.preventDefault(); api.download(`/attachments/${a.id}/`, a.filename).catch((x) => setError(x.message)); }}>{a.filename}</a></p>)}
          </div>
          <div className="card"><h3>Conversation</h3>
            {t.comments.length === 0 && <p className="muted">No replies yet.</p>}
            {t.comments.map((c) => (
              <div key={c.id} className={"comment " + (c.is_internal ? "internal" : "")}>
                <b>{c.author_name}</b> <span className="muted">{fmt(c.created_at)}{c.is_internal && " · internal note"}</span>
                <div style={{ whiteSpace: "pre-wrap" }}>{c.body}</div></div>
            ))}
            <form onSubmit={reply}>
              <label htmlFor="body">Add a reply</label>
              <textarea id="body" value={body} onChange={(e) => setBody(e.target.value)} required />
              {isSupport && <label style={{ fontWeight: 400 }}><input type="checkbox" style={{ width: "auto" }} checked={internal} onChange={(e) => setInternal(e.target.checked)} /> Internal note (hidden from requester)</label>}
              <p><button>Post reply</button></p>
            </form>
          </div>
          <div className="card" style={{ overflowX: "auto" }}><h3>Audit trail</h3>
            <table><thead><tr><th>When</th><th>Who</th><th>Change</th></tr></thead><tbody>
              {t.history.map((h) => <tr key={h.id}><td>{fmt(h.created_at)}</td><td>{h.actor_name}</td><td>{h.field}: {h.old || "–"} → {h.new || "–"}</td></tr>)}
            </tbody></table></div>
        </div>
        <div>
          <div className="card"><h3>Details</h3>
            <p>Status: <b>{t.status}</b><br />
              Priority: <span className={"tag " + t.priority}>{t.priority}</span> (impact {LEVEL[t.impact]}, urgency {LEVEL[t.urgency]})<br />
              Type: {t.type}<br />Category: {t.category}<br />
              Requester: {t.requester_name} ({t.requester_department})<br />
              Assignee: {t.assignee_name || "Unassigned"}<br />
              Created: {fmt(t.created_at)}<br />
              SLA: {t.breached ? <span className="breach">Breached (due {fmt(t.sla_due_at)})</span> : <span className="fine">{t.is_open ? "Due " + fmt(t.sla_due_at) : "Met"}</span>}</p>
          </div>
          {isSupport && (
            <form className="card" onSubmit={update}><h3>Update ticket</h3>
              <label htmlFor="st">Status</label>
              <select id="st" value={upd.status} onChange={(e) => setUpd({ ...upd, status: e.target.value })}>
                <option value="">Keep {t.status}</option>{t.allowed_next.map((s) => <option key={s}>{s}</option>)}</select>
              <label htmlFor="as">Assign to</label>
              <select id="as" value={upd.assignee_id} onChange={(e) => setUpd({ ...upd, assignee_id: e.target.value })}>
                <option value="">Keep current</option>{agents.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}</select>
              <p><button>Save changes</button></p>
            </form>
          )}
        </div>
      </div>
    </>
  );
}
