from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
import json, time
from pathlib import Path

app = FastAPI()

# CORS – wszystkie domeny dozwolone
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = Path("data.json")

def load_data():
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# Middleware – pomiar czasu
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(round(time.time() - start_time, 4))
    return response

@app.get("/health")
async def health_check():
    return {"status": "ok"}

# CRUD
@app.get("/books")
async def get_books():
    return load_data()

@app.get("/books/{book_id}")
async def get_book(book_id: int):
    books = load_data()
    for book in books:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")

@app.post("/books")
async def add_book(book: dict):
    books = load_data()
    new_id = max([b["id"] for b in books] or [0]) + 1
    book["id"] = new_id
    books.append(book)
    save_data(books)
    return book

@app.put("/books/{book_id}")
async def update_book(book_id: int, new_data: dict):
    books = load_data()
    for i, book in enumerate(books):
        if book["id"] == book_id:
            books[i].update(new_data)
            save_data(books)
            return books[i]
    raise HTTPException(status_code=404, detail="Book not found")

@app.delete("/books/{book_id}")
async def delete_book(book_id: int):
    books = load_data()
    for book in books:
        if book["id"] == book_id:
            books.remove(book)
            save_data(books)
            return {"deleted": book_id}
    raise HTTPException(status_code=404, detail="Book not found")
