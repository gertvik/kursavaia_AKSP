import { useEffect, useState } from "react";
import { useAuth } from "./auth";
import { CatalogPage } from "./pages/CatalogPage";
import { LoginPage } from "./pages/LoginPage";
import { MyBooksPage } from "./pages/MyBooksPage";
import { LibrarianPage } from "./pages/LibrarianPage";

// простая маршрутизация по хешу адреса: #/catalog, #/my, ...
const useRoute = () => {
  const get = () => window.location.hash.slice(1) || "/catalog";
  const [route, setRoute] = useState(get);
  useEffect(() => {
    const on = () => setRoute(get());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  return route;
};

export function App() {
  const route = useRoute();
  const { session, logout } = useAuth();
  const isLib = session?.role === "librarian";

  let page = <CatalogPage />;
  if (route === "/login") page = <LoginPage />;
  if (route === "/my" && session) page = <MyBooksPage />;
  if (route === "/desk" && isLib) page = <LibrarianPage />;

  const link = (to: string, text: string) => (
    <a href={`#${to}`} className={route === to ? "active" : ""}>{text}</a>
  );

  return (
    <>
      <header className="topbar">
        <div className="brand">📚 Библиотека</div>
        <nav>
          {link("/catalog", "Каталог")}
          {session && !isLib && link("/my", "Мои книги")}
          {isLib && link("/desk", "Кафедра выдачи")}
        </nav>
        <div className="user">
          {session ? (
            <>
              <span>{session.fullName}
                <small>{isLib ? "библиотекарь" : "читатель"}</small>
              </span>
              <button className="ghost" onClick={() => {
                logout(); window.location.hash = "/catalog"; }}>
                Выйти</button>
            </>
          ) : link("/login", "Войти")}
        </div>
      </header>
      <main>{page}</main>
    </>
  );
}
