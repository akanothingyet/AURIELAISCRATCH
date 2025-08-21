"""Hashtag Optimizer Service"""
from fastapi import FastAPI
import uvicorn
app = FastAPI(title="Hashtag Optimizer Service")
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "hashtag-optimizer"}
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8022)