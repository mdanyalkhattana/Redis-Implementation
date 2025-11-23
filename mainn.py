from fastapi import FastAPI
import time
import redis
import json

app = FastAPI()

r = redis.Redis(host="localhost", port=6379, decode_responses=True)


# ------- FAKE DATABASE FUNCTION -------
def fake_db_query(student_id: int):
    # Heavy query simulation
    time.sleep(2)  # pretend slow DB
    return {
        "id": student_id,
        "name": f"Student {student_id}",
        "course": "Computer Science",
        "year": "2nd",
        "timestamp": time.time()  # just to see DB hit
    }


# ------- CACHED API ENDPOINT -------
@app.get("/students/{student_id}")
def get_student(student_id: int):
    key = f"student:{student_id}"

    # 1) Check cache first
    cached_data = r.get(key)

    if cached_data:
        return {
            "source": "redis-cache",
            "data": json.loads(cached_data)
        }

    # 2) If not found in cache → hit fake DB
    result = fake_db_query(student_id)

    # 3) Save to Redis with expiry
    r.set(key, json.dumps(result), ex=30)  # cache for 30 seconds

    return {
        "source": "database",
        "data": result
    }
