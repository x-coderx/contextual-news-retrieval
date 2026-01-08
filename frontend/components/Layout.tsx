import Link from "next/link";
import { ReactNode } from "react";

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-950 to-rose-950 px-6 py-8">
      <header className="flex flex-col gap-6 rounded-3xl border border-rose-500/20 bg-slate-950/60 p-6 shadow-lg shadow-rose-500/10 backdrop-blur md:flex-row md:items-center md:justify-between">
        <div className="space-y-2">
          <Link href="/" className="text-2xl font-semibold tracking-tight">
            Contextual News
          </Link>
          <p className="text-sm text-slate-400">
            Signal-first headlines for founders, creators, and the chaos-curious.
          </p>
        </div>
        <nav className="flex flex-wrap gap-3 text-sm font-medium">
          <Link
            href="/search"
            className="rounded-full border border-rose-500/30 bg-rose-500/10 px-4 py-2 text-rose-100 hover:border-rose-400"
          >
            Search
          </Link>
          <Link
            href="/sources"
            className="rounded-full border border-slate-700 px-4 py-2 text-slate-200 hover:border-slate-500"
          >
            Sources
          </Link>
        </nav>
      </header>
      <main className="mt-10">{children}</main>
    </div>
  );
}
