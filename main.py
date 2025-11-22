from fastapi import FastAPI
import redis

app = FastAPI()

# Connect to Redis
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

@app.get("/visit/{page_name}")
def visit(page_name: str):
    # Redis counter
    count = r.incr(f"page_visit:{page_name}")
    return {"page": page_name, "visits": count}

@app.get("/stats")
def stats():
    keys = r.keys("page_visit:*")
    data = {}
    
    for key in keys:
        page = key.split(":")[1]
        data[page] = r.get(key)

    return data
