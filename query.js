// Весь результат в порядке регионов и городов. Ограничения limit нет.
{
  db = db.getSiblingDB("nanoedu");
  const result = db.mytable.find(
    { fo: "Центральный" },
    { _id: 0, region: 1, city: 1 }
  ).sort({ region: 1, city: 1 }).toArray();

  print(JSON.stringify(result, null, 2));
}
