# Cache-Aside Pattern on AWS

A production-style implementation of the **Cache-Aside pattern** using
FastAPI, PostgreSQL (AWS RDS), and Redis (AWS ElastiCache).

This project focuses on **correctness, failure handling, and real AWS behavior**
rather than toy caching examples.

---

## Architecture

Client  
→ FastAPI (EC2)  
→ Redis (ElastiCache) — cache hit  
→ PostgreSQL (RDS) — cache miss  

- PostgreSQL is the source of truth  
- Redis is best-effort and disposable  
- Application is stateless  

---

## How Cache-Aside Works

1. Read from Redis  
2. On miss, read from PostgreSQL  
3. Populate Redis with TTL  
4. Return response  

Cache failures do **not** break the system.

---

## Tech Stack

- FastAPI
- PostgreSQL (RDS)
- Redis (ElastiCache, TLS enabled)
- AWS EC2

---

## Run Locally

pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000

## API Example

GET /items/{item_id}

sql
Copy code

First request:
{ "source": "db", "data": { "id": 1, "name": "Redis Book" } }

yaml
Copy code

Subsequent request:
{ "source": "cache", "data": { "id": 1, "name": "Redis Book" } }
