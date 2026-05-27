from fastapi import FastAPI, Depends, HTTPException, Request, Form

app = FastAPI()


@app.get("/users/{user_id}")
def get_user(user_id: int, request: Request):
    """Get user by id."""
    if user_id == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"id": user_id}


@app.post("/users")
def create_user(name: str = Form(...), token: str = Depends()):
    """Create a user."""
    return {"ok": True}, 201
