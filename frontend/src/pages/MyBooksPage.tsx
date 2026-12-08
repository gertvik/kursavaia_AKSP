import { useEffect, useState } from "react";
import { api, fmtDate, Loan, Reservation } from "../api";

const RES_STATUS: Record<string, string> = {
  active: "ожидает выдачи", fulfilled: "выдана", cancelled: "отменена",
};

export function MyBooksPage() {
  const [loans, setLoans] = useState<Loan[]>([]);
  const [res, setRes] = useState<Reservation[]>([]);
  const [error, setError] = useState("");

  const load = () => {
    api<Loan[]>("/loans/loans/my").then(setLoans);
    api<Reservation[]>("/loans/reservations/my").then(setRes);
  };
  useEffect(load, []);

  const act = async (path: string, method = "POST") => {
    setError("");
    try { await api(path, method); load(); }
    catch (e) { setError((e as Error).message); }
  };

  const active = loans.filter((l) => l.status === "active");

  return (
    <section>
      <h1>Мои книги</h1>
      {error && <div className="note err">{error}</div>}
      <h2>На руках ({active.length})</h2>
      <table>
        <thead><tr><th>Книга</th><th>Инв. номер</th><th>Выдана</th>
          <th>Вернуть до</th><th>Состояние</th><th /></tr></thead>
        <tbody>
          {active.map((l) => (
            <tr key={l.id}>
              <td>{l.book_title}</td><td>{l.inventory_number}</td>
              <td>{fmtDate(l.issued_at)}</td><td>{fmtDate(l.due_at)}</td>
              <td>{l.overdue_days
                ? <span className="badge no">просрочка {l.overdue_days} дн.</span>
                : <span className="badge ok">в срок</span>}</td>
              <td>{l.renewals === 0 && (
                <button className="small"
                        onClick={() => act(`/loans/loans/${l.id}/renew`)}>
                  Продлить</button>)}</td>
            </tr>
          ))}
          {!active.length && <tr><td colSpan={6} className="muted">
            Книг на руках нет</td></tr>}
        </tbody>
      </table>
      <h2>Брони</h2>
      <table>
        <thead><tr><th>Книга</th><th>Создана</th><th>Действует до</th>
          <th>Статус</th><th /></tr></thead>
        <tbody>
          {res.map((r) => (
            <tr key={r.id}>
              <td>{r.book_title}</td><td>{fmtDate(r.created_at)}</td>
              <td>{fmtDate(r.expires_at)}</td>
              <td>{RES_STATUS[r.status] ?? r.status}</td>
              <td>{r.status === "active" && (
                <button className="small ghost" onClick={() =>
                  act(`/loans/reservations/${r.id}`, "DELETE")}>
                  Отменить</button>)}</td>
            </tr>
          ))}
          {!res.length && <tr><td colSpan={5} className="muted">
            Броней нет</td></tr>}
        </tbody>
      </table>
    </section>
  );
}
