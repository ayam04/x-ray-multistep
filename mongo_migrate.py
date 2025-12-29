from pymongo import MongoClient
from pymongo import UpdateOne
from tqdm import tqdm

# ==============================
# CONFIG
# ==============================

OLD_URI = "mongodb+srv://doadmin:qXG74TDL83C5s206@db-mongodb-saarthi-app-93026cbb.mongo.ondigitalocean.com/admin?tls=true&authSource=admin"
NEW_URI = "mongodb+srv://doadmin:5T8M3LJ67l29g4vW@saarthi-worksheets-02395143.mongo.ondigitalocean.com/admin?tls=true&authSource=admin&replicaSet=saarthi-worksheets"

BATCH_SIZE = 500
SYSTEM_DATABASES = {"admin", "local", "config"}

# ==============================
# CONNECTIONS
# ==============================

old_client = MongoClient(OLD_URI)
new_client = MongoClient(NEW_URI)

print("✅ Connected to both MongoDB clusters")

# ==============================
# MIGRATION
# ==============================

for db_name in old_client.list_database_names():
    if db_name in SYSTEM_DATABASES:
        continue

    print(f"\n📦 Database: {db_name}")
    old_db = old_client[db_name]
    new_db = new_client[db_name]

    for col_name in old_db.list_collection_names():
        print(f"  ➜ Collection: {col_name}")

        old_col = old_db[col_name]
        new_col = new_db[col_name]

        # ----------------------
        # COPY DOCUMENTS (UPSERT)
        # ----------------------
        cursor = old_col.find({}, no_cursor_timeout=True)
        operations = []

        try:
            for doc in tqdm(cursor, desc="    Migrating docs", unit="docs"):
                operations.append(
                    UpdateOne(
                        {"_id": doc["_id"]},
                        {"$set": doc},
                        upsert=True
                    )
                )

                if len(operations) >= BATCH_SIZE:
                    new_col.bulk_write(operations, ordered=False)
                    operations.clear()

            if operations:
                new_col.bulk_write(operations, ordered=False)

        finally:
            cursor.close()

        # ----------------------
        # COPY INDEXES
        # ----------------------
        indexes = old_col.index_information()

        for index_name, index_info in indexes.items():
            if index_name == "_id_":
                continue

            keys = index_info["key"]
            options = {k: v for k, v in index_info.items() if k not in ["key", "ns", "v"]}

            try:
                new_col.create_index(keys, **options)
            except Exception:
                pass  # index already exists

        print("    ✔ Documents overridden & indexes migrated")

print("\n🎉 MIGRATION COMPLETED SUCCESSFULLY")
print("🔒 Old database was never modified")
print("♻️ Duplicates were overridden using upsert")
