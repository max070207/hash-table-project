Пример 1. Разрешение коллизий
Ввод         | Вывод
1            | Course work for option 3.13, created by Maksim Slomchinskii.
6            | OK
PUT 1 1 10   | OK
PUT 1 10 20  | VALUE 10
GET 1 1      | VALUE 20
GET 1 10     | OK
DEL 1 10     | VALUE 1
COUNT        |
Пример 2. Обновление значения
Ввод      | Вывод
1         | Course work for option 3.13, created by Maksim Slomchinskii.
6         | OK
PUT 1 2 5 | OK
PUT 1 2 0 | VALUE 0
GET 1 2   | VALUE 1
COUNT     | OK
DEL 1 2   | NONE
GET 1 2   |
Пример 3. Различные размерности блоков
Ввод             | Вывод
1                | Course work for option 3.13, created by Maksim Slomchinskii.
5                | OK
PUT 1 1 10       | OK
PUT 2 1 0 0 0 20 | VALUE 10
GET 1 1          | VALUE 20
GET 2 1 0 0 0    | VALUE 2
COUNT            |
Пример 4. Обработка ошибочных команд
Ввод          | Вывод
1             | Course work for option 3.13, created by Maksim Slomchinskii.
6             | OK
PUT 1 3 15    | Error: RANGE
PUT 0 3 20    | Error: RANGE
PUT 1 1001 20 | Error: INPUT
GET 1 abc     | VALUE 15
GET 1 3       | VALUE 1
COUNT         |