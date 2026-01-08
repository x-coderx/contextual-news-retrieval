export const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export type Article = {
  id: string;
  title: string;
  description?: string | null;
  content?: string | null;
  url: string;
  source: string;
  author?: string | null;
  published_at: string;
  image_url?: string | null;
  language?: string | null;
  country?: string | null;
  categories: string[];
  score: number;
};

export type Summary = {
  provider: string;
  summary_text: string;
  created_at: string;
  grounded_citations: string[];
  safety_flags: Record<string, unknown>;
};

export type ArticleDetail = Article & {
  summaries: Summary[];
};

export type ArticleList = {
  items: Article[];
  page: number;
  page_size: number;
  total: number;
};

export async function fetchJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}
