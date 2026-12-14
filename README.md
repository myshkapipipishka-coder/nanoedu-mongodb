# Города Центрального федерального округа в MongoDB

В коллекции `nanoedu.mytable` хранится **1 113 документов** по одному на каждый город. Запрос возвращает **312 городов из 18 регионов** Центрального ФО. [Полный список городов и регионов](central.csv) совпадает с выборкой из SQLite.

## 1. Импорт из SQLite

Источник — [nanoedu.db из репозитория junaart/ForStudents](https://github.com/junaart/ForStudents/blob/ef9f7e6732fac95843a3b1e28c2fd68f7ac772cb/nanoedu.db). Названия и состав регионов сохранены в том виде, в котором они приведены в учебной базе.

[`export.py`](export.py) объединяет таблицы `sp_fo → sp_region → sp_city` и сохраняет [массив документов](mytable.json). Идентификатор города становится полем `_id`. Поля `region_id` и `fo_id` сохраняют связи с регионом и округом.

```sql
SELECT c.id AS _id, c.name AS city, r.id AS region_id, r.name AS region,
       f.id AS fo_id, f.name AS fo
FROM sp_fo AS f
JOIN sp_region AS r ON r.sp_fo_id = f.id
JOIN sp_city AS c ON c.sp_region_id = r.id
ORDER BY c.id;
```

[`import.js`](import.js) загружает документы через `insertMany` и проверяет число записей. Если в коллекции уже есть документы, скрипт останавливается без изменений.

![Вывод mongosh после импорта и документ Белгорода](import.png)

## 2. Запрос в mongosh

```javascript
db = db.getSiblingDB("nanoedu")
db.mytable.find(
  { fo: "Центральный" },
  { _id: 0, region: 1, city: 1 }
).sort({ region: 1, city: 1 }).toArray()
```

[`query.js`](query.js) выводит весь массив в JSON. Снимок экрана показывает начало результата в локальном просмотрщике.

![Первые строки результата запроса к nanoedu.mytable](query.png)

Для проверки количества городов и регионов выполните в той же базе:

```javascript
db.mytable.countDocuments({ fo: "Центральный" })
db.mytable.distinct("region_id", { fo: "Центральный" }).length
```

## Как повторить

Откройте каталог репозитория. В нём уже есть `mytable.json`. Чтобы заново получить его из SQLite, запустите `python3 export.py` (в Windows — `py export.py`). Понадобится только стандартная библиотека Python 3. Скрипт использует локальную `nanoedu.db` или скачивает указанную выше версию и проверяет SHA-256. Путь к своей копии можно передать первым аргументом.

### Если MongoDB уже запущена

```sh
mongosh mongodb://127.0.0.1:27017/nanoedu --quiet --file import.js
mongosh mongodb://127.0.0.1:27017/nanoedu --quiet --file query.js
```

### Запуск через Docker с образом mongo:8.0

Команды для Linux с работающим Docker. Для контейнера и тома используются отдельные имена. Порт доступен только на локальном компьютере.

```sh
sudo docker run -d --name nanoedu-mongodb -p 127.0.0.1:27017:27017 -v nanoedu_mongodb_data:/data/db mongo:8.0
sudo docker cp mytable.json nanoedu-mongodb:/tmp/mytable.json
sudo docker cp import.js nanoedu-mongodb:/tmp/import.js
sudo docker cp query.js nanoedu-mongodb:/tmp/query.js
sudo docker exec -w /tmp nanoedu-mongodb mongosh --quiet --file import.js
sudo docker exec -w /tmp nanoedu-mongodb mongosh --quiet --file query.js
```

Для интерактивного выполнения запроса используйте `sudo docker exec -it nanoedu-mongodb mongosh nanoedu`. Остановить контейнер с сохранением данных в томе можно командой `sudo docker stop nanoedu-mongodb`.

## Проверка результата

При локальном запуске на MongoDB 8.0.40 проверены все 1 113 документов, включая идентификаторы 85 регионов и 9 округов. Для Центрального ФО все 312 пар «регион, город» совпали с независимой выборкой из SQLite по идентификатору округа 7.

```sql
SELECT r.name, c.name
FROM sp_city AS c
JOIN sp_region AS r ON r.id = c.sp_region_id
WHERE r.sp_fo_id = 7
ORDER BY r.name, c.name;
```
