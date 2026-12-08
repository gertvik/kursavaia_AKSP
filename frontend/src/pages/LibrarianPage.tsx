import { FormEvent, useEffect, useState } from "react";
import { api, Book, fmtDate, Loan, Reservation } from "../api";

const EMPTY = { isbn: "", title: "", authors: "", year: "2025",
                publisher: "", genre: "", copies: "1" };

export function LibrarianPage() {
  const [queue, setQueue] = useState<Reservation[]>([]);
  const [loans, setLoans] = useState<Loan[]>([]);
  const [form, setForm] = useState(EMPTY);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);

  const load = () => {
    api<Reservation[]>("/loans/reservations").then(setQueue);
    api<Loan[]>("/loans/loans").then(setLoans);
  };
  useEffect(load, []);

  const run = async (fn: () => Promise<unknown>, ok: string) => {
    try { await fn(); setMsg({ ok: true, text: ok }); load(); }
    catch (e) { setMsg({ ok: false, text: (e as Error).message }); }
  };

  const addBook = (e: FormEvent) => {
    e.preventDefault();
    run(async () => {
      const book = await api<Book>("/catalog/books", "POST", {
        ...form, year: Number(form.year),
        authors: form.authors.split(",").map((a) => a.trim()),
      });
      for (let i = 1; i <= Number(form.copies); i++) {
        await api(`/catalog/books/${book.id}/copies`, "POST",
                  { inventory_number: `${form.isbn.slice(-4)}-${i}`,
                    location: "Новые поступления" });
      }
      setForm(EMPTY);
    }, "Книга добавлена в каталог");
  };

  const field = (key: keyof typeof EMPTY, label: string) => (
    <label>{label}<input required value={form[key]}
      onChange={(e) => setForm({ ...form, [key]: e.target.value })} />
    </label>
  );

  return (
    <section>
      <h1>Кафедра выдачи</h1>
      {msg && <div className={msg.ok ? "note ok" : "note err"}>
        {msg.text}</div>}
      <h2>Очередь броней ({queue.length})</h2>
      <table>
        <thead><tr><th>№</th><th>Книга</th><th>Читатель (id)</th>
          <th>Создана</th><th /></tr></thead>
        <tbody>
          {queue.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td><td>{r.book_title}</td><td>{r.user_id}</td>
              <td>{fmtDate(r.created_at)}</td>
              <td><button className="small" onClick={() => run(
                () => api("/loans/loans", "POST",
                          { reservation_id: r.id }),
                `Выдано: «${r.book_title}»`)}>Выдать</button></td>
            </tr>
          ))}
          {!queue.length && <tr><td colSpan={5} className="muted">
            Очередь пуста</td></tr>}
        </tbody>
      </table>
      <h2>Книги на руках ({loans.length})</h2>
      <table>
        <thead><tr><th>Книга</th><th>Инв. номер</th><th>Читатель (id)</th>
          <th>Вернуть до</th><th /></tr></thead>
        <tbody>
          {loans.map((l) => (
            <tr key={l.id} className={l.overdue_days ? "overdue" : ""}>
              <td>{l.book_title}</td><td>{l.inventory_number}</td>
              <td>{l.user_id}</td><td>{fmtDate(l.due_at)}</td>
              <td><button className="small ghost" onClick={() => run(
                () => api(`/loans/loans/${l.id}/return`, "POST"),
                `Возврат принят: «${l.book_title}»`)}>Принять возврат
              </button></td>
            </tr>
          ))}
          {!loans.length && <tr><td colSpan={5} className="muted">
            Выданных книг нет</td></tr>}
        </tbody>
      </table>
      <h2>Новое поступление</h2>
      <form className="form grid-form" onSubmit={addBook}>
        {field("isbn", "ISBN")}{field("title", "Название")}
        {field("authors", "Авторы (через запятую)")}
        {field("year", "Год")}{field("publisher", "Издательство")}
        {field("genre", "Раздел")}{field("copies", "Экземпляров")}
        <button>Добавить в каталог</button>
      </form>
    </section>
  );
}
