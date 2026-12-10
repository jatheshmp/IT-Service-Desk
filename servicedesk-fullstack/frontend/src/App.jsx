import { Navigate, NavLink, Outlet, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth";
import { api } from "./api";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Tickets from "./pages/Tickets";
import NewTicket from "./pages/NewTicket";
import TicketDetail from "./pages/TicketDetail";
import KnowledgeBase from "./pages/KnowledgeBase";
import Users from "./pages/Users";

function Layout() {
  const { user, ready, logout, isSupport } = useAuth();
  if (!ready) return <p className="loading" style={{ padding: 30 }}>Loading…</p>;
  if (!user) return <Navigate to="/login" replace />;
  return (
    <>
      <nav>
        <h1>IT Service Desk</h1>
        <NavLink to="/" end>Dashboard</NavLink>
        <NavLink to="/tickets" end>Tickets</NavLink>
        <NavLink to="/tickets/new">New ticket</NavLink>
        <NavLink to="/kb">Knowledge base</NavLink>
        {isSupport && <a href="#export" onClick={(e) => { e.preventDefault(); api.download("/tickets/export/", "tickets.csv").catch((x) => alert(x.message)); }}>Export CSV</a>}
        {user.role === "admin" && <NavLink to="/users">Users</NavLink>}
        {user.role === "admin" && <a href="/admin/">Admin site</a>}
        <div className="who">{user.name}<br />{user.role.replace("_", " ")}<br />
          <button className="linkbtn" onClick={logout}>Sign out</button></div>
      </nav>
      <main><Outlet /></main>
    </>
  );
}

function AdminOnly({ children }) {
  const { user } = useAuth();
  return user?.role === "admin" ? children : <p className="err">Admins only.</p>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<Layout />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/tickets" element={<Tickets />} />
        <Route path="/tickets/new" element={<NewTicket />} />
        <Route path="/tickets/:id" element={<TicketDetail />} />
        <Route path="/kb" element={<KnowledgeBase />} />
        <Route path="/users" element={<AdminOnly><Users /></AdminOnly>} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
