import { useMutation, useQuery } from "@tanstack/react-query";
import { useRouter } from "next/router";
import Layout from "../../components/Layout";
import type { ArticleDetail } from "../../components/api";
import { fetchJson, API_BASE } from "../../components/api";

export default function ArticleDetail() {
  const router = useRouter();
  const id = router.query.id as string | undefined;

  const { data, isLoading, error } = useQuery({
    queryKey: ["article", id],
    queryFn: () => fetchJson<ArticleDetail>(`/v1/articles/${id}`),
    enabled: Boolean(id)
  });

  const summaryMutation = useMutation({
    mutationFn: async () => {
      const response = await fetch(`${API_BASE}/v1/articles/${id}/summarize`, {
        method: "POST"
      });
      if (!response.ok) {
        throw new Error("Failed to summarize");
      }
      return response.json();
    }
  });

  return (
    <Layout>
      {isLoading && <p className="text-slate-400">Loading article...</p>}
      {error && <p className="text-red-400">Failed to load article.</p>}
      {data && (
        <div className="space-y-6">
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-rose-200/70">
              {data.source}
            </p>
            <h1 className="mt-3 text-3xl font-semibold">{data.title}</h1>
            <p className="mt-2 text-sm text-slate-400">
              {new Date(data.published_at).toLocaleString()}
            </p>
          </div>
          {data.image_url && (
            <img src={data.image_url} alt={data.title} className="rounded-2xl shadow-lg" />
          )}
          <p className="text-base text-slate-200">{data.description}</p>
          <div className="rounded-3xl border border-slate-800 bg-slate-950/70 p-6">
            <button
              className="rounded-full bg-rose-500 px-5 py-2 text-sm font-semibold text-white shadow-lg shadow-rose-500/40"
              onClick={() => summaryMutation.mutate()}
            >
              Generate Summary
            </button>
            {summaryMutation.isPending && (
              <p className="mt-3 text-sm text-slate-400">Generating summary...</p>
            )}
            {summaryMutation.data && (
              <div className="mt-4 whitespace-pre-line rounded-2xl border border-rose-500/20 bg-rose-500/5 p-4 text-sm">
                {summaryMutation.data.summary_text}
              </div>
            )}
          </div>
        </div>
      )}
    </Layout>
  );
}
