// Запуск из каталога с mytable.json. Существующие документы не перезаписываются.
{
  const base = db.getSiblingDB("nanoedu");
  const collection = base.mytable;
  const docs = JSON.parse(require("fs").readFileSync("mytable.json", "utf8"));
  if (!docs.length || new Set(docs.map(d => d._id)).size !== docs.length) {
    throw new Error("Пустой набор или повторяющиеся идентификаторы городов");
  }
  if (collection.findOne() !== null) {
    throw new Error("nanoedu.mytable уже содержит данные. Импорт отменён.");
  }
  const res = collection.insertMany(docs);
  const total = collection.countDocuments({});
  if (!res.acknowledged || total !== docs.length) {
    throw new Error("Проверка количества документов не пройдена");
  }
  print("MongoDB", base.version(), collection.getFullName());
  print("insertMany: acknowledged =", res.acknowledged);
  print("countDocuments({}) =", total);
  print("Округов:", collection.distinct("fo_id").length);
  print("Регионов:", collection.distinct("region_id").length);
  printjson(collection.findOne({city: "Белгород"}));
}
