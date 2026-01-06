from fastapi import APIRouter
from starlette.responses import JSONResponse
from utils import signal_func
from utils.ticker_list import TickerAdapter
from utils.signal_count import MySQLAdapter
# from models.models import IntervalModel
from utils import candle

router = APIRouter()
@router.get('/ticker_list', summary='티커리스트 분석 시그널 API')
async def signal_mark():

    res = TickerAdapter()
    res.get_ticker_list()

    return JSONResponse(res.return_dict_data, status_code=200)

@router.get('/ticker_list_year', summary='상위70개 티커리스트 분석 시그널 API')
async def signal_mark():

    res = TickerAdapter()
    res.get_ticker_list1()

    return JSONResponse(res.return_dict_data, status_code=200)

@router.get('/signal', summary='vwma 분석 시그널 API')
async def signal_mark(ticker : str, limit: int = 0):

    res = signal_func.signal_func(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)


@router.get('/vwma', summary='vwma 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = candle.candle_candle_func(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)


@router.get('/rmasignal', summary='rma 분석 시그널 API')
async def signal_mark(ticker : str, limit: int = 0):

    res = signal_func.signal_func1(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)


@router.get('/rma', summary='rma 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = candle.candle_candle_func1(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/hmasignal', summary='hma 분석 시그널 API')
async def signal_mark(ticker : str, limit: int = 0):

    res = signal_func.signal_func2(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)


@router.get('/hma', summary='hma 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = candle.candle_candle_func2(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/tmasignal', summary='tma 분석 시그널 API')
async def signal_mark(ticker : str, limit: int = 0):

    res = signal_func.signal_func3(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)


@router.get('/tma', summary='tma 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = candle.candle_candle_func3(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/temasignal', summary='tema 분석 시그널 API')
async def signal_mark(ticker : str, limit: int = 0):

    res = signal_func.signal_func5(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)


@router.get('/tema', summary='tema 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = candle.candle_candle_func4(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)


@router.get('/demasignal', summary='dema 분석 시그널 API')
async def signal_mark(ticker : str, limit: int = 0):

    res = signal_func.signal_func6(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)


@router.get('/dema', summary='dema 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = candle.candle_candle_func5(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/tma_rma', summary=' 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func7(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)


@router.get('/signal_count', summary=' 시그널 API')
async def signal_count_d(symbol:str):
    res = MySQLAdapter()
    data=res.find_user(symbol)
    
    
    
    return JSONResponse(dict(result=data), status_code=200)



@router.get('/test_signal', summary='test 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func8(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/test_signal_og', summary='test 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func9(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/test_signal_rm', summary='test 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func10(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/test_signal_og_rm', summary='test 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func11(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/test_signal_8h_rm', summary='test 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func12(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/test_signal_8h', summary='test 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func13(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/test_signal_8h_og_rm', summary='test 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func14(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/test_signal_og_8h', summary='test 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func15(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/candle_data', summary='캔들데이터 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = candle.candle_candle_func_year(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)



@router.get('/rma_rm_signal', summary='RMA L1,S1 삭제 시그널 API')
async def sar_candle(ticker : str, limit: int = 0):

    res = signal_func.signal_func16(ticker, limit)

    return JSONResponse(dict(result=res), status_code=200)

