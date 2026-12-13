import { Link, NavLink, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

const navLinkClass = ({ isActive }) =>
  `rounded-full px-4 py-2 text-sm font-medium transition ${
    isActive
      ? "bg-white text-[#0B1745] shadow-sm"
      : "text-white/80 hover:bg-white/10 hover:text-white"
  }`;

export default function NavBar() {
  const { isAuthenticated, isAdmin, user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-gradient-to-r from-[#0D1D5C] via-[#1B3FB5] to-[#112673] backdrop-blur">
      <nav className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3.5">
        <Link
          to="/"
          className="flex items-center gap-2.5 font-display text-2xl font-bold tracking-tight text-white"
        >
          <span className="inline-flex h-8 w-8 items-center justify-center rounded-xl bg-white text-sm font-bold text-[#1B3FB5] shadow-sm">
            T
          </span>
          <span>tixly</span>
        </Link>

        <div className="flex flex-wrap items-center gap-1.5">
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
              <span className="ml-2 hidden rounded-full border border-white/15 bg-white/10 px-3 py-1.5 text-xs font-medium text-white/90 sm:inline-flex">
                {user?.name}
              </span>
              <button
                type="button"
                onClick={handleLogout}
                className="ml-1 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-sm font-medium text-white transition hover:bg-white/20"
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
                className="ml-1 rounded-full bg-white px-5 py-2 text-sm font-semibold text-[#112673] transition hover:bg-white/90"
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
