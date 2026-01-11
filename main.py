from fastapi import FastAPI
import psycopg2
import redis
import json
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# ✅ Redis client with TLS (CRITICAL FIX)
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT")),
    ssl=True,
    ssl_cert_reqs=None,   # skip cert validation for demo
    decode_responses=True,
    socket_connect_timeout=5,
    socket_timeout=5
)

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        dbname=os.getenv("DB_NAME"),
        connect_timeout=5
    )

@app.get("/items/{item_id}")
def get_item(item_id: int):
    print("👉 Request received")

    cache_key = f"item:{item_id}"

    cached = redis_client.get(cache_key)
    if cached:
        print("👉 Cache hit")
        return {"source": "cache", "data": json.loads(cached)}

    print("👉 Cache miss, querying DB")

    conn = get_db_connection()
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute(
        "SELECT id, name FROM items WHERE id = %s",
        (item_id,)
    )
    row = cur.fetchone()

    cur.close()
    conn.close()

    if not row:
        return {"error": "Item not found"}

    data = {"id": row[0], "name": row[1]}
    redis_client.setex(cache_key, 60, json.dumps(data))

    return {"source": "db", "data": data}
