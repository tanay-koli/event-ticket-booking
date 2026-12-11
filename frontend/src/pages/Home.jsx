import { Link } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function Home() {
  const { isAuthenticated, user } = useAuth();

  return (
    <main className="mx-auto max-w-6xl px-4 py-12">
      <section className="rounded-4xl bg-lavender-200 p-10 sm:p-16">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-ink/60">
          Live events, effortlessly
        </p>
        <h1 className="mt-4 font-display text-5xl font-semibold leading-[1.05] tracking-tight sm:text-7xl">
          Find your next great night out.
        </h1>
        <p className="mt-5 max-w-xl text-lg text-ink/70">
          Browse concerts, conferences, sports and theatre. Book in seconds,
          and cancel when plans change.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          {isAuthenticated ? (
            <Link to="/events" className="btn-primary">
              Browse events
            </Link>
          ) : (
            <>
              <Link to="/register" className="btn-primary">
                Create an account
              </Link>
              <Link to="/login" className="btn-ghost">
                Log in
              </Link>
            </>
          )}
        </div>
        {isAuthenticated && (
          <p className="mt-6 text-sm text-ink/60">
            Signed in as {user?.name}.
          </p>
        )}
      </section>
    </main>
  );
}
