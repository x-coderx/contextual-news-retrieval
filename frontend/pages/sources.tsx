import { useQuery } from "@tanstack/react-query";
import Layout from "../components/Layout";
import { fetchJson } from "../components/api";

type SourceOut = { source: string; count: number };

export default function SourcesPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["sources"],
    queryFn: () => fetchJson<SourceOut[]>("/v1/sources")
  });

  return (
    <Layout>
      <div className="rounded-3xl border border-slate-800 bg-slate-950/70 p-6">
        <h2 className="text-lg font-semibold">Sources</h2>
        <p className="mt-2 text-sm text-slate-400">
          A pulse check on the outlets feeding your feed.
        </p>
      </div>
      {isLoading && <p className="mt-4 text-slate-400">Loading...</p>}
      {error && <p className="mt-4 text-red-400">Failed to load sources.</p>}
      <ul className="mt-6 grid gap-3 md:grid-cols-2">
        {data?.map((source) => (
          <li
            key={source.source}
            className="rounded-2xl border border-slate-800 bg-slate-950/70 p-4"
          >
            <p className="text-sm text-slate-400">Source</p>
            <p className="text-lg font-semibold">{source.source}</p>
            <p className="text-sm text-rose-200">{source.count} articles</p>
          </li>
        ))}
      </ul>
    </Layout>
  );
}
