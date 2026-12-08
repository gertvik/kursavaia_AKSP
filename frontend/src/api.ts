// Клиент REST API: все запросы идут через шлюз по префиксу /api
export type Book = {
  id: number; isbn: string; title: string; authors: string[];
  year: number; publisher: string; genre: string;
  description: string; total: number; available: number;
};
export type BookPage = {
  items: Book[]; total: number; page: number; size: number;
};
export type Reservation = {
  id: number; user_id: number; book_id: number; book_title: string;
  created_at: string; expires_at: string; status: string;
};
export type Loan = {
  id: number; user_id: number; book_id: number; book_title: string;
  inventory_number: string; issued_at: string; due_at: string;
  returned_at: string | null; renewals: number; status: string;
  overdue_days: number;
};
export type Session = { token: string; role: string; fullName: string };

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

let token: string | null = null;
export const setToken = (t: string | null) => { token = t; };

export async function api<T>(path: string, method = "GET",
                             body?: unknown): Promise<T> {
  const headers: Record<string, string> = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(`/api${path}`, {
    method, headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = typeof data.detail === "string"
      ? data.detail : "Ошибка запроса";
    throw new ApiError(res.status, detail);
  }
  return data as T;
}

export const fmtDate = (iso: string) =>
  new Date(iso).toLocaleDateString("ru-RU");
