from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from amazon.scrape_amazon import scrape_amazon_product

app = FastAPI()

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "FastAPI backend running"}

@app.get("/api/scrape")
def scrape(url: str = Query(..., description="Amazon product URL")):
    result = scrape_amazon_product(url)
    return result
