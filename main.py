from fastapi import FastAPI, Request, HTTPException, Depends
import redis

app = FastAPI()
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

def endpoint_rate_limiter(request: Request):
    endpoint = request.url.path                      # → e.g. "/search"
    key = f"endpoint_rate:{endpoint}"
    
    LIMITS = {
        "/login": 3,
        "/search": 20,
        "/profile": 5,
    }

    limit = LIMITS.get(endpoint, 10)  # default 10

    count = r.incr(key)

    if count == 1:
        r.expire(key, 60)

    if count > limit:
        ttl = r.ttl(key)
        raise HTTPException(
            status_code=429,
            detail={
                "message": f"Rate limit exceeded for {endpoint}",
                "limit": limit,
                "retry_after": ttl,
            }
        )

    return {"endpoint": endpoint, "count": count}


@app.get("/login")
def login(info=Depends(endpoint_rate_limiter)):
    return {"message": "Login OK", "info": info}

@app.get("/search")
def search(info=Depends(endpoint_rate_limiter)):
    return {"message": "Search OK", "info": info}

@app.get("/profile")
def profile(info=Depends(endpoint_rate_limiter)):
    return {"message": "Profile OK", "info": info}
