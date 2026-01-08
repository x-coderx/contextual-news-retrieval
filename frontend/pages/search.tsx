import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { useEffect, useState } from "react";
import Layout from "../components/Layout";
import { ArticleList, fetchJson } from "../components/api";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [debounced, setDebounced] = useState("");

  useEffect(() => {
    const handler = setTimeout(() => setDebounced(query), 400);
    return () => clearTimeout(handler);
  }, [query]);

  const { data, isLoading, error } = useQuery({
    queryKey: ["search", debounced],
    queryFn: () => fetchJson<ArticleList>(`/v1/search?q=${encodeURIComponent(debounced)}`),
    enabled: debounced.length > 1
  });

  return (
    <Layout>
      <div className="rounded-3xl border border-slate-800 bg-slate-950/70 p-6">
        <h2 className="text-lg font-semibold">Search the firehose</h2>
        <p className="mt-2 text-sm text-slate-400">
          Try “AI regulation”, “creator economy”, or a favorite outlet.
        </p>
        <div className="mt-4 flex items-center gap-3 rounded-2xl border border-rose-500/20 bg-slate-950/80 p-3">
          <span className="text-lg">🔍</span>
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            className="w-full bg-transparent text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none"
            placeholder="Search for topics, people, or outlets"
          />
          <span className="rounded-full border border-rose-500/30 px-3 py-1 text-xs text-rose-200">
            Beta
          </span>
        </div>
      </div>
      {debounced.length <= 1 && <p className="mt-4 text-slate-400">Type to search.</p>}
      {isLoading && <p className="mt-4 text-slate-400">Loading results...</p>}
      {error && <p className="mt-4 text-red-400">Search failed.</p>}
      <div className="mt-6 space-y-3">
        {data?.items.map((article) => (
          <Link
            key={article.id}
            href={`/article/${article.id}`}
            className="block rounded-2xl border border-slate-800 bg-slate-950/70 p-4 hover:border-rose-400/60"
          >
            <h3 className="font-semibold">{article.title}</h3>
            <p className="text-sm text-slate-400">{article.source}</p>
          </Link>
        ))}
      </div>
    </Layout>
  );
}
