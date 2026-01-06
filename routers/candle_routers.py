from fastapi import APIRouter
from starlette.responses import JSONResponse
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from utils.chart import MySQLAdapter
from fastapi import APIRouter, HTTPException, UploadFile, File
from utils import candle_data

router= APIRouter()



@router.get('/candle-4h', summary='4h Candle', tags=['CANDLE API'])
async def candle_4h(ticker: str = 'BTC', limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.candle_func(ticker, limit, '4h')

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/candle-6h', summary='6h Candle', tags=['CANDLE API'])
async def candle_6h(ticker: str = 'BTC', limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.candle_func(ticker, limit, '6h')

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/candle-12h', summary='12h Candle', tags=['CANDLE API'])
async def candle_12h(ticker: str = 'BTC', limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.candle_func(ticker, limit, '12h')

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/candle-1d', summary='1D Candle', tags=['CANDLE API'])
async def candle_4h(ticker: str = 'BTC', limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.candle_func(ticker, limit, '1d')

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/candle', summary='기본 캔들 그래프 API')
async def candle_candle(ticker: str, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.candle_candle_func(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/senkoua-line', summary='선행 지표 라인 API')
async def senkoua_line(ticker : str, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.senkoua_line_func(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/ut-line', summary='UT 라인 API')
async def ut_line(ticker : str, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.ut_line_func(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/goya-upline', summary='고야 라인 상 API')
async def goya_upline(ticker : str, percent: float = 0.1, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.goya_upline_func(ticker, percent, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/goya-downline', summary='고야 라인 하 API')
async def goya_downline(ticker : str, percent: float = 0.1, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.goya_downline_func(ticker, percent, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/ema-line', summary='EMA 라인 API')
async def ema_line(ticker : str, interval: int = 0, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        client.ema_line_func(ticker, interval, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/custom-candle', summary='내가 선택한 인터벌 캔들 API')
async def custom_candle(ticker : str, interval: str, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.custom_candle_func(ticker, interval, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/angle', summary='캔들 별 각도 API')
async def candle_angle(ticker : str, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.candle_angle_func(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/profit-line', summary='시그널 익절 API')
async def profit_line(ticker : str, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.candle_angle_func2(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/angle-line', summary='라인 API')
async def angle_line(ticker : str, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.angle_line_func(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent', summary='깜박이는 구간 API')
async def transparent(ticker : str, filter: int, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.transparent_func(ticker, filter, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent2', summary='깜박이는 구간2 API')
async def transparent2(ticker : str, check: str, filter: int, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.transparent_func2(ticker, check, filter, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent3', summary='깜박이는 구간3 API')
async def transparent3(ticker : str, filter: int, interval: int = 0, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        
        if filter != 2:
            await client.transparent_renewal(ticker, filter, interval, limit)
        else:
            await client.transparent_renewal3(ticker, filter, interval, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent4', summary='깜박이는 구간4 API')
async def transparent4(ticker : str, filter: int, rsi: int = 0, premium: int = 0, 
                       smart: int = 0, angle: float = 0, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.transparent_func5(ticker, filter, rsi, premium, smart, angle, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent5', summary='깜박이는 구간5 API')
async def transparent5(ticker : str, filter: int, rsi: int = 0, premium: int = 0, 
                       smart: int = 0, angle: float = 0, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.transparent_func6(ticker, filter, rsi, premium, smart, angle, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent6', summary='깜박이는 구간6 API')
async def transparent6(ticker : str, filter: int, interval: int = 0, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        
        await client.transparent_renewal4(ticker, filter, interval, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent7', summary='깜박이는 구간7 API')
async def transparent7(ticker : str, filter: int = 0, sfilter: int = 0, nfilter: int = 0, utfilter: int = 0, 
                       up_percent: float=0.1, down_percent: float=0.1, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        
        await client.transparent7_func(ticker, filter, sfilter, nfilter, up_percent, down_percent, utfilter, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/signal-count', summary='시그널 개수 API')
async def signal_count(limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.signal_count_func(limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent4-profit', summary='시그널 개수 API')
async def transparent4_profit(ticker : str, filter: int, profit: float = 1, loss: float = 2.5, rsi: int = 0, 
                              premium: int = 0, smart: int = 0, angle: float = 0, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.transparent_profit(ticker, profit, loss, filter, rsi, premium, smart, angle, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent5-profit', summary='시그널 개수 API')
async def transparent5_profit(ticker : str, filter: int, profit: float = 1, loss: float = 2.5, rsi: int = 0, 
                              premium: int = 0, smart: int = 0, angle: float = 0, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.transparent_profit2(ticker, profit, loss, filter, rsi, premium, smart, angle, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent4-statistics', summary='시그널 통계 API')
async def transparent4_statistics(ticker : str, filter: int, profit: float = 1, loss: float = 0, rsi: int = 0, 
                                  premium: int = 0, smart: int = 0, angle: float = 0, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.transparent_statistics(ticker, profit, loss, filter, rsi, premium, smart, angle, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/transparent5-statistics', summary='시그널 통계2 API')
async def transparent5_statistics(ticker : str, filter: int, profit: float = 1, loss: float = 0, rsi: int = 0, 
                                  premium: int = 0, smart: int = 0, angle: float = 0, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.transparent_statistics2(ticker, profit, loss, filter, rsi, premium, smart, angle, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/oi', summary='캔들 별 OI API')
async def candle_oi(ticker : str, limit: int = 0):
    try:
        client = candle_data.CandleFunc()
        await client.candle_oi_func(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)