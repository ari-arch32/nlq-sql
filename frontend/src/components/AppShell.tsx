import { Database, MessageSquare, UploadCloud } from 'lucide-react';
import { NavLink, Outlet } from 'react-router-dom';

export function AppShell() {
  return (
    <main className="app-shell">
      <aside className="sidebar" aria-label="Main navigation">
        <div className="brand">
          <Database aria-hidden="true" />
          <span>NLQ SQL</span>
        </div>
        <nav>
          <NavLink to="/upload">
            <UploadCloud aria-hidden="true" />
            Upload
          </NavLink>
          <NavLink to="/chat">
            <MessageSquare aria-hidden="true" />
            Chat
          </NavLink>
        </nav>
      </aside>
      <section className="workspace">
        <Outlet />
      </section>
    </main>
  );
}
