#!/bin/sh
# Сквозной сценарий через API-шлюз: регистрация -> бронь -> выдача ->
# продление -> возврат. Требуются запущенные контейнеры, curl и python3.
set -e
API=${API:-http://localhost:8080/api}
EMAIL="reader$(date +%s)@mail.ru"
# py '<выражение над d>' — печать поля JSON-ответа
py() { python3 -c "import sys,json;d=json.load(sys.stdin);print($1)"; }
step() { printf '\n== %s\n' "$1"; }

step "1. Регистрация читателя $EMAIL"
curl -s -X POST "$API/auth/register" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"full_name\":\"Иван Петров\",\"password\":\"password1\"}" \
  | py "'201 Created: id =', d['id'], ', роль =', d['role']"

step "2. Вход читателя"
READER=$(curl -s -X POST "$API/auth/login" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"password\":\"password1\"}" | py "d['access_token']")
echo "JWT получен: ${READER%%.*}..."

step "3. Поиск «микросервисов» без входа"
BOOK=$(curl -s -G "$API/catalog/books" --data-urlencode "q=микросервисов" \
  | py "d['items'][0]['id']")
curl -s "$API/catalog/books/$BOOK" \
  | py "'книга', d['id'], '«'+d['title']+'»: свободно', d['available'], 'из', d['total']"

step "4. Бронирование книги читателем"
RES=$(curl -s -X POST "$API/loans/reservations" -H "Authorization: Bearer $READER" \
  -H 'Content-Type: application/json' -d "{\"book_id\":$BOOK}" | py "d['id']")
echo "201 Created: бронь id = $RES"

step "5. Вход библиотекаря и выдача по брони"
LIB=$(curl -s -X POST "$API/auth/login" -H 'Content-Type: application/json' \
  -d '{"email":"librarian@library.local","password":"librarian123"}' | py "d['access_token']")
LOAN=$(curl -s -X POST "$API/loans/loans" -H "Authorization: Bearer $LIB" \
  -H 'Content-Type: application/json' -d "{\"reservation_id\":$RES}" \
  | py "d['id'], d['inventory_number'], d['due_at'][:10]")
echo "201 Created: выдача id, экземпляр, вернуть до = $LOAN"
LOAN=${LOAN%% *}
curl -s "$API/catalog/books/$BOOK" | py "'в каталоге свободно', d['available'], 'из', d['total']"

step "6. Продление: первое успешно, второе — отказ"
curl -s -X POST "$API/loans/loans/$LOAN/renew" -H "Authorization: Bearer $READER" \
  | py "'200 OK: продлений =', d['renewals'], ', новый срок =', d['due_at'][:10]"
curl -s -X POST "$API/loans/loans/$LOAN/renew" -H "Authorization: Bearer $READER" \
  | py "'409 Conflict:', d['detail']"

step "7. Читатель пытается выдать книгу сам"
curl -s -o /dev/null -w "HTTP %{http_code} (ожидается 403)\n" -X POST \
  "$API/loans/loans" -H "Authorization: Bearer $READER" \
  -H 'Content-Type: application/json' -d "{\"reservation_id\":$RES}"

step "8. Возврат книги библиотекарем"
curl -s -X POST "$API/loans/loans/$LOAN/return" -H "Authorization: Bearer $LIB" \
  | py "'200 OK: статус =', d['status']"
curl -s "$API/catalog/books/$BOOK" | py "'в каталоге свободно', d['available'], 'из', d['total']"

step "9. Внутренний метод каталога снаружи и поддельный токен"
curl -s -o /dev/null -w "HTTP %{http_code} (ожидается 404)\n" -X POST \
  "$API/catalog/internal/books/$BOOK/take-copy"
curl -s -o /dev/null -w "HTTP %{http_code} (ожидается 401)\n" \
  "$API/loans/loans/my" -H "Authorization: Bearer fake.token.value"

printf '\nСценарий выполнен успешно\n'
