import uvicorn
from fastapi import FastAPI
from starlette.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from routers import chart_routers, candle_routers, bot_routers,analysis


app = FastAPI()

origins = ['http://3.36.52.205','121.133.55.203', 'http://3.34.184.26', 'http://localhost:8080','http://.35.102.157','http://54.180.45.28','https://edgesolutions.online']

app.add_middleware(CORSMiddleware,
                   allow_origins=origins,
                   allow_credentials=True,
                   allow_methods=["*"],
                   allow_headers=["*"])

app.include_router(bot_routers.router, prefix='/bot')
app.include_router(candle_routers.router, prefix='/candle')
app.include_router(chart_routers.router, prefix='/signal')
app.include_router(analysis.router, prefix='/analysis', tags=['분석 API'])

# 메인 화면
@app.get('/', tags=['Main'], summary='메인 화면 200 지정', deprecated=True)
async def root():
    return JSONResponse(dict(tickers='Good'), status_code=200)

@app.get('/siba-list', tags=['Main'], summary='List')
async def root():
    return JSONResponse(dict(tickers=[]), status_code=200)


if __name__ == "__main__":
    uvicorn.run(app="main:app", host="0.0.0.0", port=8000, reload=True)