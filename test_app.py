from fastapi import FastAPI

app = FastAPI()

@app.get("/hello")
def say_hello():
    """Greet the user."""
    return {"message": "Hello World"}

@app.post("/items")
def create_item(name: str, price: float):
    """Create a new item."""
    return {"name": name, "price": price}
