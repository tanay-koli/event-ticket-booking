import { Link, NavLink, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

const navLinkClass = ({ isActive }) =>
  `rounded-full px-4 py-2 text-sm font-medium transition ${
    isActive ? "bg-ink text-white" : "text-muted hover:text-ink"
  }`;

export default function NavBar() {
  const { isAuthenticated, isAdmin, user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <header className="sticky top-0 z-40 border-b border-ink/5 bg-bg/80 backdrop-blur">
      <nav className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
        <Link
          to="/"
          className="font-display text-xl font-semibold tracking-tight"
        >
          Tixly
        </Link>

        <div className="flex items-center gap-1">
          {isAuthenticated ? (
            <>
              <NavLink to="/" className={navLinkClass} end>
                Home
              </NavLink>
              <NavLink to="/events" className={navLinkClass}>
                Events
              </NavLink>
              <NavLink to="/bookings" className={navLinkClass}>
                My Bookings
              </NavLink>
              {isAdmin && (
                <NavLink to="/admin" className={navLinkClass}>
                  Admin
                </NavLink>
              )}
              <span className="ml-3 hidden text-sm text-muted sm:inline">
                {user?.name}
              </span>
              <button
                type="button"
                onClick={handleLogout}
                className="ml-2 rounded-full border border-ink/10 px-4 py-2 text-sm font-medium text-ink transition hover:bg-lavender-100"
              >
                Log out
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login" className={navLinkClass}>
                Log in
              </NavLink>
              <NavLink
                to="/register"
                className="ml-1 rounded-full bg-ink px-5 py-2 text-sm font-semibold text-white transition hover:bg-ink/90"
              >
                Sign up
              </NavLink>
            </>
          )}
        </div>
      </nav>
    </header>
  );
}
