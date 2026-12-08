import { FormEvent, useEffect, useState } from "react";
import { api, Book, BookPage } from "../api";
import { useAuth } from "../auth";

const SIZE = 6;

export function CatalogPage() {
  const { session } = useAuth();
  const [q, setQ] = useState("");
  const [genre, setGenre] = useState("");
  const [genres, setGenres] = useState<string[]>([]);
  const [page, setPage] = useState(1);
  const [data, setData] = useState<BookPage | null>(null);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);

  const load = (p = page) => {
    const params = new URLSearchParams({ page: String(p),
                                         size: String(SIZE) });
    if (q) params.set("q", q);
    if (genre) params.set("genre", genre);
    api<BookPage>(`/catalog/books?${params}`).then(setData);
  };

  useEffect(() => { api<string[]>("/catalog/genres").then(setGenres); },
            []);
  useEffect(() => { load(page); }, [page, genre]);

  const search = (e: FormEvent) => {
    e.preventDefault();
    setPage(1);
    load(1);
  };

  const reserve = async (book: Book) => {
    try {
      await api("/loans/reservations", "POST", { book_id: book.id });
      setMsg({ ok: true,
               text: `Книга «${book.title}» забронирована на 3 дня` });
    } catch (e) {
      setMsg({ ok: false, text: (e as Error).message });
    }
  };

  const pages = data ? Math.max(1, Math.ceil(data.total / SIZE)) : 1;

  return (
    <section>
      <h1>Электронный каталог</h1>
      <form className="toolbar" onSubmit={search}>
        <input value={q} onChange={(e) => setQ(e.target.value)}
               placeholder="Название, автор или ISBN" />
        <select value={genre} onChange={(e) => {
          setGenre(e.target.value); setPage(1); }}>
          <option value="">Все разделы</option>
          {genres.map((g) => <option key={g}>{g}</option>)}
        </select>
        <button>Найти</button>
      </form>
      {msg && <div className={msg.ok ? "note ok" : "note err"}>
        {msg.text}</div>}
      {data && <p className="muted">Найдено: {data.total}</p>}
      <div className="grid">
        {data?.items.map((b) => (
          <article key={b.id} className="card">
            <div className="genre">{b.genre}</div>
            <h3>{b.title}</h3>
            <div className="authors">{b.authors.join(", ")}</div>
            <div className="meta">{b.publisher}, {b.year} · ISBN {b.isbn}</div>
            <div className="card-foot">
              <span className={b.available ? "badge ok" : "badge no"}>
                {b.available
                  ? `В наличии: ${b.available} из ${b.total}`
                  : "Все экземпляры выданы"}
              </span>
              {session?.role === "reader" && (
                <button onClick={() => reserve(b)}>Забронировать</button>
              )}
            </div>
          </article>
        ))}
      </div>
      {pages > 1 && (
        <div className="pager">
          <button className="ghost" disabled={page === 1}
                  onClick={() => setPage(page - 1)}>← Назад</button>
          <span>Страница {page} из {pages}</span>
          <button className="ghost" disabled={page === pages}
                  onClick={() => setPage(page + 1)}>Вперёд →</button>
        </div>
      )}
    </section>
  );
}
