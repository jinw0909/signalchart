from fastapi import APIRouter
from starlette.responses import JSONResponse
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from utils.chart import MySQLAdapter
from fastapi import APIRouter, HTTPException, UploadFile, File
from utils import lee_signal
from utils import signal_func

router= APIRouter()



@router.get('/btc-signal', summary='SIGNAL', tags=['SIGNAL API'])
async def api_select(limit:int):
    """
    """
    mysql=MySQLAdapter()
    
    try:    
        mysql.get_signal(limit)
    except Exception as e:
        print(e)

    return JSONResponse(mysql.return_dict_data, status_code=mysql.status_code)


@router.get('/new-models-signal', summary='NEW MODELS SIGNAL', tags=['SIGNAL API'])
async def api_select(limit:int):
    """
    """
    mysql=MySQLAdapter()
    
    try:    
        mysql.get_new_signal(limit)
    except Exception as e:
        print(e)

    return JSONResponse(mysql.return_dict_data, status_code=mysql.status_code)

@router.get('/test-signal', summary='SIGNAL', tags=['SIGNAL API'])
async def api_select(limit: int):
    mysql = MySQLAdapter()

    try:
        mysql.get_signal1(limit)
    except Exception as e:
        print(e)

    return JSONResponse(mysql.return_dict_data, status_code=mysql.status_code)

@router.get('/new-signal', summary='NEW Signal', tags=['SIGNAL API'])
async def new_signal(ticker: str = 'BTC', limit: int = 0):
    try:
        client = lee_signal.SignalFunc()
        client.ichimoku_func(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/gpt-signal', summary='GPT SIGNAL', tags=['SIGNAL API'])
async def gpt_signal(ticker: str = 'BTC', limit: int = 0):
    try:
        client = lee_signal.SignalFunc()
        client.gpt_func(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/deep-signal', summary='DEEP SIGNAL', tags=['SIGNAL API'])
async def deep_signal(ticker: str = 'ETH', limit: int = 0):
    try:
        client = lee_signal.SignalFunc()
        client.deep_func(ticker, limit)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/ai-signal', summary='AI SIGNAL', tags=['SIGNAL API'])
async def ai_signal(ticker: str = 'ETH', limit: int = 0, interval: str = '6h'):
    """
        ticker : 현재 ETH만 제공
        interval : 현재 6h, 12h, 1d
    """
    try:
        client = lee_signal.SignalFunc()
        client.ai_func(ticker, limit, interval)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/cross-line', summary='Cross Line', tags=['SIGNAL API'])
async def cross_line(ticker: str = 'BTC', limit: int = 0, interval: str = '6h'):
    """
        ticker : 12개 Symbol
        interval : 현재 6h, 12h, 1d
    """
    try:
        client = lee_signal.SignalFunc()
        client.cross_func(ticker, limit, interval)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/cross-signal', summary='Cross Signal', tags=['SIGNAL API'])
async def cross_signal(ticker: str = 'BTC', limit: int = 0, interval: str = '1h'):
    try:
        client = lee_signal.SignalFunc()
        client.cross_signal_func(ticker, limit, interval)

    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/custom-signal', summary='Custom 시그널 API', tags=['SIGNAL API'])
async def custom_signal(ticker: str, interval: str, limit: int = 0):

    res = await signal_func.signal_func4(ticker, interval, limit)

    return JSONResponse(dict(result=res), status_code=200)

@router.get('/siba-signal', summary='Siba 시그널 API', tags=['SIGNAL API'])
async def siba_signal(ticker: str, limit: int = 0):

    res = signal_func.signal_func17(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)

@router.get('/ex-signal', summary='Ex 시그널 API', tags=['SIGNAL API'])
async def ex_signal(ticker: str, angle: int = 0, limit: int = 0):

    res = signal_func.signal_func18(ticker, angle, limit)

    return JSONResponse(dict(result=res), status_code=200)

@router.get('/angle-signal', summary='기울기 시그널 API', tags=['SIGNAL API'])
async def angle_signal(ticker: str, limit: int = 0):

    res = signal_func.signal_func19(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)

@router.get('/angle-signal2', summary='기울기 시그널2 API', tags=['SIGNAL API'])
async def angle_signal2(ticker: str, adx1: int = 11, adx2: int = 20, limit: int = 0):

    res = signal_func.signal_func20(ticker, adx1, adx2, limit)

    return JSONResponse(dict(result=res), status_code=200)