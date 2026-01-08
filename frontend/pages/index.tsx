import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import Layout from "../components/Layout";
import { ArticleList, fetchJson } from "../components/api";

export default function HomePage() {
  const { data: latest, isLoading: loadingLatest, error: latestError } = useQuery({
    queryKey: ["latest"],
    queryFn: () => fetchJson<ArticleList>("/v1/articles?page=1&page_size=10")
  });
  const { data: trending, isLoading: loadingTrending, error: trendingError } = useQuery({
    queryKey: ["trending"],
    queryFn: () => fetchJson<ArticleList>("/v1/trending?limit=10")
  });

  return (
    <Layout>
      <section className="rounded-3xl border border-rose-500/20 bg-gradient-to-r from-rose-500/10 via-amber-400/10 to-fuchsia-500/10 p-8">
        <div className="flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
          <div className="space-y-3">
            <p className="text-xs uppercase tracking-[0.3em] text-rose-200/70">
              Live Signal Feed
            </p>
            <h1 className="text-3xl font-semibold md:text-4xl">
              News momentum, filtered for the next bold move.
            </h1>
            <p className="text-sm text-slate-300">
              Catch what changed, why it matters, and who&apos;s moving the needle.
            </p>
          </div>
          <div className="glow rounded-2xl border border-rose-500/40 bg-slate-950/80 p-6 text-sm text-slate-200">
            <p className="text-rose-200">Today&apos;s vibe</p>
            <p className="mt-2 text-2xl font-semibold">🔥 Fast, fresh, fearless</p>
            <p className="mt-2 text-slate-400">Auto-ranked by recency and source weight.</p>
          </div>
        </div>
      </section>
      <section className="mt-10 grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <div className="rounded-3xl border border-slate-800 bg-slate-950/70 p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">Latest drop</h2>
            <span className="text-xs uppercase tracking-[0.2em] text-slate-500">Fresh</span>
          </div>
          {loadingLatest && <p className="mt-4 text-slate-400">Loading...</p>}
          {latestError && <p className="mt-4 text-red-400">Failed to load latest.</p>}
          <div className="mt-6 space-y-4">
            {latest?.items.map((article) => (
              <Link
                key={article.id}
                href={`/article/${article.id}`}
                className="group block rounded-2xl border border-slate-800 bg-slate-950/60 p-4 transition hover:-translate-y-0.5 hover:border-rose-400/60"
              >
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <h3 className="font-semibold text-slate-100 group-hover:text-rose-100">
                      {article.title}
                    </h3>
                    <p className="mt-2 text-sm text-slate-400">{article.source}</p>
                  </div>
                  <span className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-400">
                    {article.language ?? "global"}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </div>
        <div className="rounded-3xl border border-slate-800 bg-slate-950/70 p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">Trending heat</h2>
            <span className="text-xs uppercase tracking-[0.2em] text-amber-300">Hot</span>
          </div>
          {loadingTrending && <p className="mt-4 text-slate-400">Loading...</p>}
          {trendingError && <p className="mt-4 text-red-400">Failed to load trending.</p>}
          <div className="mt-6 space-y-4">
            {trending?.items.map((article) => (
              <Link
                key={article.id}
                href={`/article/${article.id}`}
                className="group block rounded-2xl border border-amber-500/20 bg-gradient-to-br from-amber-500/10 to-transparent p-4 hover:border-amber-400"
              >
                <h3 className="font-semibold text-slate-100 group-hover:text-amber-100">
                  {article.title}
                </h3>
                <p className="mt-2 text-sm text-slate-400">Score {article.score}</p>
              </Link>
            ))}
          </div>
        </div>
      </section>
    </Layout>
  );
}
