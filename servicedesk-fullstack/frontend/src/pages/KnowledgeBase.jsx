import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";

const CATEGORIES = ["Hardware", "Software", "Network", "Access & Accounts", "Email", "General"];

export default function KnowledgeBase() {
  const { isSupport } = useAuth();
  const [params, setParams] = useSearchParams();
  const q = params.get("q") || "";
  const [text, setText] = useState(q);
  const [articles, setArticles] = useState(null);
  const [f, setF] = useState({ title: "", category: "General", body: "" });
  const [msg, setMsg] = useState("");

  const load = () => api.get("/kb/?q=" + encodeURIComponent(q)).then(setArticles).catch((e) => setMsg(e.message));
  useEffect(() => { setText(q); load(); }, [q]); // eslint-disable-line

  const publish = async (e) => {
    e.preventDefault();
    try { await api.post("/kb/", f); setF({ title: "", category: "General", body: "" }); setMsg("Article published."); load(); }
    catch (x) { setMsg(x.message); }
  };
  return (
    <>
      <h2>Knowledge base</h2>
      <form className="card row" onSubmit={(e) => { e.preventDefault(); setParams(text ? { q: text } : {}); }}>
        <div><label htmlFor="q">Search articles</label><input id="q" value={text} onChange={(e) => setText(e.target.value)} placeholder="e.g. printer, VPN, password" /></div>
        <button>Search</button>
      </form>
      {msg && <div className="msg">{msg}</div>}
      {articles?.map((a) => <div className="card" key={a.id}><h3>{a.title}</h3><span className="tag">{a.category}</span><p style={{ whiteSpace: "pre-wrap" }}>{a.body}</p></div>)}
      {articles?.length === 0 && <div className="card muted">No articles match. Create a ticket and an agent will help.</div>}
      {isSupport && (
        <form className="card" onSubmit={publish} style={{ maxWidth: 720 }}><h3>Add an article</h3>
          <label htmlFor="t">Title</label><input id="t" value={f.title} onChange={(e) => setF({ ...f, title: e.target.value })} required />
          <label htmlFor="c">Category</label><select id="c" value={f.category} onChange={(e) => setF({ ...f, category: e.target.value })}>{CATEGORIES.map((c) => <option key={c}>{c}</option>)}</select>
          <label htmlFor="b">Content</label><textarea id="b" value={f.body} onChange={(e) => setF({ ...f, body: e.target.value })} required />
          <p><button>Publish article</button></p>
        </form>
      )}
    </>
  );
}
