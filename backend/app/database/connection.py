import os
import json
from typing import Dict, Any, List, Optional
import datetime

# Check if pymongo is available and try to connect
try:
    import pymongo
    from bson import ObjectId
    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    # Ping database to check if actually running
    client.server_info()
    db = client["ticket_auto_resolution"]
    USE_MONGO = True
    print("[DATABASE] Connected to MongoDB successfully.")
except Exception as e:
    USE_MONGO = False
    print(f"[DATABASE] MongoDB connection failed or not installed ({str(e)}). Falling back to JSON-based persistence.")

# Mock MongoDB Collection interface for file-based fallback
class MockCollection:
    def __init__(self, filename: str):
        self.filepath = os.path.join("backend", "app", "database", f"{filename}.json")
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w") as f:
                json.dump([], f)

    def _read(self) -> List[Dict[str, Any]]:
        try:
            with open(self.filepath, "r") as f:
                return json.load(f)
        except Exception:
            return []

    def _write(self, data: List[Dict[str, Any]]):
        with open(self.filepath, "w") as f:
            json.dump(data, f, default=str)

    def insert_one(self, document: Dict[str, Any]):
        data = self._read()
        if "_id" not in document:
            document["_id"] = str(len(data) + 1)
        data.append(document)
        self._write(data)
        return type("InsertResult", (object,), {"inserted_id": document["_id"]})

    def find(self, query: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        data = self._read()
        if not query:
            return data
        
        results = []
        for doc in data:
            match = True
            for k, v in query.items():
                if k == "status" and doc.get("status") != v:
                    match = False
                elif k == "priority" and doc.get("priority") != v:
                    match = False
                elif k == "ticketId" and str(doc.get("ticketId")) != str(v):
                    match = False
            if match:
                results.append(doc)
        return results

    def find_one(self, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        results = self.find(query)
        # Check by _id
        if "_id" in query:
            id_val = str(query["_id"])
            for doc in self._read():
                if str(doc.get("_id")) == id_val or str(doc.get("ticketId")) == id_val:
                    return doc
        return results[0] if results else None

    def update_one(self, query: Dict[str, Any], update: Dict[str, Any]):
        data = self._read()
        target = self.find_one(query)
        if not target:
            return None
        
        for doc in data:
            if doc["_id"] == target["_id"]:
                set_fields = update.get("$set", {})
                for k, v in set_fields.items():
                    doc[k] = v
                break
        self._write(data)
        return type("UpdateResult", (object,), {"modified_count": 1})

    def delete_one(self, query: Dict[str, Any]):
        data = self._read()
        target = self.find_one(query)
        if not target:
            return type("DeleteResult", (object,), {"deleted_count": 0})
        
        data = [doc for doc in data if doc["_id"] != target["_id"]]
        self._write(data)
        return type("DeleteResult", (object,), {"deleted_count": 1})

    def count_documents(self, query: Dict[str, Any] = None) -> int:
        return len(self.find(query))

# Get collection references
def get_collection(name: str):
    if USE_MONGO:
        return db[name]
    return MockCollection(name)

tickets_col = get_collection("tickets")
kb_col = get_collection("knowledge_base")
analytics_col = get_collection("analytics")
