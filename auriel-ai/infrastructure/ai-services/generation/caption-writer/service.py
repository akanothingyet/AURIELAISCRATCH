"""Caption Writer Service"""
from fastapi import FastAPI
import uvicorn
app = FastAPI(title="Caption Writer Service")
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "caption-writer"}
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8021)