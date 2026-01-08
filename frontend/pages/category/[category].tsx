import { useRouter } from "next/router";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import Layout from "../../components/Layout";
import { ArticleList, fetchJson } from "../../components/api";

export default function CategoryPage() {
  const router = useRouter();
  const category = router.query.category as string | undefined;

  const { data, isLoading, error } = useQuery({
    queryKey: ["category", category],
    queryFn: () => fetchJson<ArticleList>(`/v1/articles?category=${category}`),
    enabled: Boolean(category)
  });

  return (
    <Layout>
      <div className="rounded-3xl border border-slate-800 bg-slate-950/70 p-6">
        <h2 className="text-lg font-semibold">Category: {category}</h2>
        <p className="mt-2 text-sm text-slate-400">
          Curated momentum in {category ?? "your feed"}.
        </p>
      </div>
      {isLoading && <p className="mt-4 text-slate-400">Loading...</p>}
      {error && <p className="mt-4 text-red-400">Failed to load.</p>}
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
