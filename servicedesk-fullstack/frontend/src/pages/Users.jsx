import { useEffect, useState } from "react";
import { api } from "../api";

const EMPTY = { username: "", first_name: "", last_name: "", email: "", role: "end_user", department: "General", password: "" };

export default function Users() {
  const [users, setUsers] = useState([]);
  const [f, setF] = useState(EMPTY);
  const [msg, setMsg] = useState("");
  const load = () => api.get("/users/").then(setUsers).catch((e) => setMsg(e.message));
  useEffect(() => { load(); }, []);

  const add = async (e) => {
    e.preventDefault();
    try { await api.post("/users/", f); setF(EMPTY); setMsg("User added."); load(); } catch (x) { setMsg(x.message); }
  };
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  return (
    <>
      <h2>Users</h2>
      {msg && <div className="msg">{msg}</div>}
      <div className="card" style={{ overflowX: "auto" }}><table><thead><tr><th>Username</th><th>Name</th><th>Email</th><th>Role</th><th>Department</th></tr></thead><tbody>
        {users.map((u) => <tr key={u.id}><td>{u.username}</td><td>{u.name}</td><td>{u.email}</td><td>{u.role.replace("_", " ")}</td><td>{u.department}</td></tr>)}</tbody></table></div>
      <form className="card" onSubmit={add} style={{ maxWidth: 720 }}><h3>Add a user</h3>
        <div className="row">
          <div><label htmlFor="un">Username</label><input id="un" value={f.username} onChange={set("username")} required /></div>
          <div><label htmlFor="em">Email</label><input id="em" type="email" value={f.email} onChange={set("email")} /></div></div>
        <div className="row">
          <div><label htmlFor="fn">First name</label><input id="fn" value={f.first_name} onChange={set("first_name")} /></div>
          <div><label htmlFor="ln">Last name</label><input id="ln" value={f.last_name} onChange={set("last_name")} /></div></div>
        <div className="row">
          <div><label htmlFor="ro">Role</label><select id="ro" value={f.role} onChange={set("role")}><option value="end_user">End user</option><option value="agent">Agent</option><option value="admin">Admin</option></select></div>
          <div><label htmlFor="de">Department</label><input id="de" value={f.department} onChange={set("department")} /></div>
          <div><label htmlFor="pw">Temporary password</label><input id="pw" type="password" minLength={6} value={f.password} onChange={set("password")} required /></div></div>
        <p><button>Add user</button></p>
      </form>
    </>
  );
}
