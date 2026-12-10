import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";

const TYPES = ["Incident", "Service Request", "Problem", "Change"];
const CATEGORIES = ["Hardware", "Software", "Network", "Access & Accounts", "Email", "Other"];

export default function NewTicket() {
  const nav = useNavigate();
  const [f, setF] = useState({ title: "", description: "", type: "Incident", category: "Other", impact: "2", urgency: "2" });
  const [file, setFile] = useState(null);
  const [hints, setHints] = useState([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Live knowledge-base suggestions while the user types the title
  useEffect(() => {
    if (f.title.trim().length < 3) { setHints([]); return; }
    const t = setTimeout(() => api.get("/kb/suggest/?title=" + encodeURIComponent(f.title)).then(setHints).catch(() => {}), 300);
    return () => clearTimeout(t);
  }, [f.title]);

  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const submit = async (e) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      const form = new FormData();
      Object.entries(f).forEach(([k, v]) => form.append(k, v));
      if (file) form.append("attachment", file);
      const t = await api.postForm("/tickets/", form);
      nav(`/tickets/${t.id}`);
    } catch (x) { setError(x.message); setBusy(false); }
  };

  return (
    <>
      <h2>Create a ticket</h2>
      <form className="card" onSubmit={submit} style={{ maxWidth: 720 }}>
        {error && <p className="err">{error}</p>}
        <label htmlFor="title">What do you need help with?</label>
        <input id="title" value={f.title} onChange={set("title")} required maxLength={200} autoComplete="off" />
        {hints.length > 0 && (
          <div className="hint"><b>These articles might solve it:</b>
            {hints.map((a) => <Link key={a.id} to={`/kb?q=${encodeURIComponent(a.title)}`} target="_blank">{a.title}</Link>)}</div>
        )}
        <label htmlFor="d">Details</label>
        <textarea id="d" value={f.description} onChange={set("description")} required placeholder="What happened, when it started, any error messages" />
        <div className="row">
          <div><label htmlFor="t">Type</label><select id="t" value={f.type} onChange={set("type")}>{TYPES.map((x) => <option key={x}>{x}</option>)}</select></div>
          <div><label htmlFor="c">Category</label><select id="c" value={f.category} onChange={set("category")}>{CATEGORIES.map((x) => <option key={x}>{x}</option>)}</select></div>
        </div>
        <div className="row">
          <div><label htmlFor="i">Impact (who is affected)</label><select id="i" value={f.impact} onChange={set("impact")}>
            <option value="1">High: many people or a critical service</option><option value="2">Medium: a team</option><option value="3">Low: just me</option></select></div>
          <div><label htmlFor="u">Urgency (how soon)</label><select id="u" value={f.urgency} onChange={set("urgency")}>
            <option value="1">High: work is blocked now</option><option value="2">Medium: soon</option><option value="3">Low: can wait</option></select></div>
        </div>
        <label htmlFor="a">Attachment (optional, max 5 MB)</label>
        <input id="a" type="file" onChange={(e) => setFile(e.target.files[0] || null)} />
        <p><button disabled={busy}>{busy ? "Submitting…" : "Submit ticket"}</button></p>
      </form>
    </>
  );
}
