from fastapi import FastAPI, Request, HTTPException, status, Depends
import redis

app = FastAPI()

# Redis connection (same as previous mini project)
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

RATE_LIMIT = 10      # allowed requests
WINDOW_SECONDS = 60  # time window (1 minute)


def rate_limiter(request: Request):
    # 1) Identify the client (yahan hum IP use kar rahe hain)
    client_ip = request.client.host

    # 2) Redis key bana lo
    key = f"rate_limit:{client_ip}"

    # 3) Counter increment karo
    current_count = r.incr(key)

    # 4) Agar yeh pehli request hai, to expiry set karo (1 minute)
    if current_count == 1:
        r.expire(key, WINDOW_SECONDS)

    # 5) Agar limit cross ho gayi
    if current_count > RATE_LIMIT:
        # Remaining time dekho (optional, sirf info ke liye)
        ttl = r.ttl(key)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "message": "Too many requests, please try again later.",
                "retry_after_seconds": ttl,
                "ip": client_ip,
            },
        )

    # (Optional) return some info if you want to use it in endpoint
    return {
        "client_ip": client_ip,
        "current_count": current_count,
        "remaining": RATE_LIMIT - current_count,
    }


@app.get("/protected")
def protected_endpoint(info=Depends(rate_limiter)):
    """
    This endpoint is rate limited:
    - Max 10 requests per 60 seconds per IP
    """
    return {
        "message": "You are allowed ✅",
        "rate_limit_info": info,
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}
