import pandas as pd
import httpx
import pandas_ta as ta
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta
from pytz import timezone
from time import mktime
from sqlalchemy.orm import Session
from sqlalchemy import select, asc
from copy import copy
from config import signal_data, now_signal_data, engine2,signal_data1, now_signal_data1, signal_data3, now_signal_data3,signal_data4, now_signal_data4,signal_data5, now_signal_data5,signal_data6, now_signal_data6,signal_data7,signal_data8,signal_data9,signal_data10,signal_data11,signal_data12,signal_data13,signal_data14,now_signal_data7,now_signal_data8,now_signal_data9,now_signal_data10,now_signal_data11,now_signal_data12,now_signal_data13,now_signal_data14, now_rma_signal_rm , rma_signal_rm, sibaginu_table, ex_signal_data_table, now_ex_signal_data_table, engine, angle_signal_table, test_line_table, b_ticker_price_table, now_b_ticker_price_table, arrangement_table
import time


# ✅ 헬퍼 함수: datetime 문자열 파싱 (10자리 또는 12자리 지원)
def parse_datetime_string(dt_str: str):
    try:
        if len(dt_str) == 10:  # YYYYMMDDHH
            return datetime.strptime(dt_str, "%Y%m%d%H")
        elif len(dt_str) == 12:  # YYYYMMDDHHMM
            return datetime.strptime(dt_str, "%Y%m%d%H%M")
        else:
            raise ValueError(f"Unsupported datetime format: {dt_str}")
    except Exception as e:
        print(f"Error parsing datetime '{dt_str}': {e}")
        raise


# ✅ 메인 함수
def signal_func(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data.c.symbol, 
            signal_data.c.basesignal, 
            signal_data.c.volsignal,
            signal_data.c.rsi,
            signal_data.c.datetime
        ).where(
            signal_data.c.symbol == symbol,
            signal_data.c.datetime >= start_now
        ).order_by(asc(signal_data.c.datetime))

        stsql2 = select(
            now_signal_data.c.symbol, 
            now_signal_data.c.basesignal, 
            now_signal_data.c.volsignal,
            now_signal_data.c.rsi,
            now_signal_data.c.datetime
        ).where(
            now_signal_data.c.symbol == symbol,
        ).order_by(asc(now_signal_data.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row
        
        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res


def signal_func1(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=52, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data1.c.symbol, 
            signal_data1.c.basesignal, 
            signal_data1.c.volsignal,
            signal_data1.c.rsi,
            signal_data1.c.datetime
        ).where(
            signal_data1.c.symbol == symbol,
            signal_data1.c.datetime >= start_now
        ).order_by(asc(signal_data1.c.datetime))

        stsql2 = select(
            now_signal_data1.c.symbol, 
            now_signal_data1.c.basesignal, 
            now_signal_data1.c.volsignal,
            now_signal_data1.c.rsi,
            now_signal_data1.c.datetime
        ).where(
            now_signal_data1.c.symbol == symbol,
        ).order_by(asc(now_signal_data1.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row
        print(df_1h)
        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res



def signal_func2(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data3.c.symbol, 
            signal_data3.c.basesignal, 
            signal_data3.c.volsignal,
            signal_data3.c.rsi,
            signal_data3.c.datetime
        ).where(
            signal_data3.c.symbol == symbol,
            signal_data3.c.datetime >= start_now
        ).order_by(asc(signal_data3.c.datetime))

        stsql2 = select(
            now_signal_data3.c.symbol, 
            now_signal_data3.c.basesignal, 
            now_signal_data3.c.volsignal,
            now_signal_data3.c.rsi,
            now_signal_data3.c.datetime
        ).where(
            now_signal_data3.c.symbol == symbol,
        ).order_by(asc(now_signal_data3.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res



def signal_func3(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data4.c.symbol, 
            signal_data4.c.basesignal, 
            signal_data4.c.volsignal,
            signal_data4.c.rsi,
            signal_data4.c.datetime
        ).where(
            signal_data4.c.symbol == symbol,
            signal_data4.c.datetime >= start_now
        ).order_by(asc(signal_data4.c.datetime))

        stsql2 = select(
            now_signal_data4.c.symbol, 
            now_signal_data4.c.basesignal, 
            now_signal_data4.c.volsignal,
            now_signal_data4.c.rsi,
            now_signal_data4.c.datetime
        ).where(
            now_signal_data4.c.symbol == symbol,
        ).order_by(asc(now_signal_data4.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res


async def signal_func4(symbol: str, interval: str, limit: int):
    res = {'check12' : [], 'check13' : [], 'check14' : [], 'check23' : [],
           'check24' : [], 'check34' : [], 'check123' : [], 'check124' : [],
           'check134' : [], 'check234' : [], 'check1234' : []}
    
    try:
        # 한국 기준 시간 수집
        seoul_tz = timezone('Asia/Seoul')
        now = datetime.now(seoul_tz)
        start_now = now - timedelta(weeks=4) - timedelta(hours=90)
        start_now = start_now.replace(hour=9, minute=0, second=0)

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        binance_list = list()
        base_url = f'https://fapi.binance.com/fapi/v1/klines'
        

        async with httpx.AsyncClient() as client:
            if interval in ['15m', '30m']:
                params = f'?symbol={symbol}USDT&interval=15m&limit=1500'
                start = int(start_now.timestamp())*1000
                start1 = start+(900000*1500)
                start2 = start1+(900000*1500)
                response = await client.get(base_url+params+f'&startTime={start}')
                response1 = await client.get(base_url+params+f'&startTime={start1}')
                response2 = await client.get(base_url+params+f'&startTime={start2}')
                
                binance_list = response.json() + response1.json() + response2.json()
            else:
                params = f'?symbol={symbol}USDT&interval=1h&limit=1500'
                start = int(start_now.timestamp())*1000
                response = await client.get(base_url+params+f'&startTime={start}')
                
                binance_list = response.json()
        
        # 수집한 Json 컬럼 생성
        columns = ['datetime', 'open', 'high', 'low', 'close', 'volume', 'Close time', 
                    'Quote asset volume', 'Number of trades', 'Taker buy base asset volume', 
                    'Taker buy quote asset volume', 'Ignore'
        ]

        # DataFrame 생성
        df = pd.DataFrame(data=binance_list, columns=columns)

        # Base Candle
        df_candle = df.astype({'open' : float, 'high' : float, 'low' : float, 'close' : float, 'volume' : float})
        df_candle.drop(['Close time', 'Quote asset volume', 'Number of trades', 
                        'Taker buy base asset volume', 'Taker buy quote asset volume', 'Ignore'], 
                        axis=1, inplace=True)
        
        df_candle['datetime'] = (pd.to_datetime(df_candle['datetime'], unit='ms', utc=True))
        df_candle.set_index(keys=['datetime'], inplace=True)
        
        if interval == '30m':
            df_candle = df_candle.resample('30min').agg(
                            {'open':'first', 'high':'max', 'low':'min','close':'last','volume':'sum'})
        elif interval not in ['30m', '15m', '1h']:
            df_candle = df_candle.resample(f'{interval.upper()}').agg(
                            {'open':'first', 'high':'max', 'low':'min','close':'last','volume':'sum'})
        
        df_candle['ema'] = ta.ema(close=df_candle['close'], length=24)
        df_candle['vwma'] = ta.vwma(close=df_candle['close'], volume=df_candle['volume'], length=24) # EMA 3
        df_candle['hma'] = ta.hma(close=df_candle['close'], length=24)
        df_candle['rma'] = ta.rma(close=df_candle['close'], length=24)
        df_candle.reset_index(inplace=True)
        df_candle['datetime'] = (pd.to_datetime(df_candle['datetime'], unit='ms') + timedelta(hours=9))

        for i in df_candle.index:
            for k, v in res.items():
                range_list = []                    
                if '3' in k:
                    range_list.append(df_candle['hma'].iloc[i])
                if '2' in k:
                    range_list.append(df_candle['vwma'].iloc[i])
                if '1' in k:
                    range_list.append(df_candle['ema'].iloc[i])
                if '4' in k:
                    range_list.append(df_candle['rma'].iloc[i])
                
                if range_list == sorted(range_list, reverse=True):
                    if not res[k] or res[k][-1]['signal'] == 'S':
                        res[k].append(dict(signal='L', 
                                           datetime=df_candle['datetime'].iloc[i].timestamp()))
                elif range_list == sorted(range_list):
                    if not res[k] or res[k][-1]['signal'] == 'L':
                        res[k].append(dict(signal='S', 
                                           datetime=df_candle['datetime'].iloc[i].timestamp()))
    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res



def signal_func5(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data5.c.symbol, 
            signal_data5.c.basesignal, 
            signal_data5.c.volsignal,
            signal_data5.c.rsi,
            signal_data5.c.datetime
        ).where(
            signal_data5.c.symbol == symbol,
            signal_data5.c.datetime >= start_now
        ).order_by(asc(signal_data5.c.datetime))

        stsql2 = select(
            now_signal_data5.c.symbol, 
            now_signal_data5.c.basesignal, 
            now_signal_data5.c.volsignal,
            now_signal_data5.c.rsi,
            now_signal_data5.c.datetime
        ).where(
            now_signal_data5.c.symbol == symbol,
        ).order_by(asc(now_signal_data5.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res



def signal_func6(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data6.c.symbol, 
            signal_data6.c.basesignal, 
            signal_data6.c.volsignal,
            signal_data6.c.rsi,
            signal_data6.c.datetime
        ).where(
            signal_data6.c.symbol == symbol,
            signal_data6.c.datetime >= start_now
        ).order_by(asc(signal_data6.c.datetime))

        stsql2 = select(
            now_signal_data6.c.symbol, 
            now_signal_data6.c.basesignal, 
            now_signal_data6.c.volsignal,
            now_signal_data6.c.rsi,
            now_signal_data6.c.datetime
        ).where(
            now_signal_data6.c.symbol == symbol,
        ).order_by(asc(now_signal_data6.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res





def signal_func7(symbol: str, limit: int):
    res = {'none': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data4.c.symbol, 
            signal_data4.c.basesignal, 
            signal_data4.c.volsignal,
            signal_data4.c.rsi,
            signal_data4.c.datetime
        ).where(
            signal_data4.c.symbol == symbol,
            signal_data4.c.datetime >= start_now
        ).order_by(asc(signal_data4.c.datetime))

        stsql2 = select(
            now_signal_data4.c.symbol, 
            now_signal_data4.c.basesignal, 
            now_signal_data4.c.volsignal,
            now_signal_data4.c.rsi,
            now_signal_data4.c.datetime
        ).where(
            now_signal_data4.c.symbol == symbol,
        ).order_by(asc(now_signal_data4.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            # if len(basesignal) > 1 and basesignal[1] != '' and in ('S1', 'S2', 'S3'):
            if len(basesignal) > 1 and basesignal[1]  in ('S1', 'S2', 'S3'):
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
        
        
        
        stsql3 = select(
            signal_data1.c.symbol, 
            signal_data1.c.basesignal, 
            signal_data1.c.volsignal,
            signal_data1.c.rsi,
            signal_data1.c.datetime
        ).where(
            signal_data1.c.symbol == symbol,
            signal_data1.c.datetime >= start_now
        ).order_by(asc(signal_data1.c.datetime))

        stsql4 = select(
            now_signal_data1.c.symbol, 
            now_signal_data1.c.basesignal, 
            now_signal_data1.c.volsignal,
            now_signal_data1.c.rsi,
            now_signal_data1.c.datetime
        ).where(
            now_signal_data1.c.symbol == symbol,
        ).order_by(asc(now_signal_data1.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql3))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql4).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())
            
            
            if len(basesignal) > 1 and basesignal[1]  in ('L1', 'L2', 'L3'):
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})

        
        sorted_data = sorted(res['none'], key=lambda x: x['time'], reverse=False)
        res['none'] = sorted_data
    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res




def signal_func8(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data7.c.symbol, 
            signal_data7.c.basesignal, 
            signal_data7.c.volsignal,
            signal_data7.c.rsi,
            signal_data7.c.datetime
        ).where(
            signal_data7.c.symbol == symbol,
            signal_data7.c.datetime >= start_now
        ).order_by(asc(signal_data7.c.datetime))

        stsql2 = select(
            now_signal_data7.c.symbol, 
            now_signal_data7.c.basesignal, 
            now_signal_data7.c.volsignal,
            now_signal_data7.c.rsi,
            now_signal_data7.c.datetime
        ).where(
            now_signal_data7.c.symbol == symbol,
        ).order_by(asc(now_signal_data7.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res




def signal_func9(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data8.c.symbol, 
            signal_data8.c.basesignal, 
            signal_data8.c.volsignal,
            signal_data8.c.rsi,
            signal_data8.c.datetime
        ).where(
            signal_data8.c.symbol == symbol,
            signal_data8.c.datetime >= start_now
        ).order_by(asc(signal_data8.c.datetime))

        stsql2 = select(
            now_signal_data8.c.symbol, 
            now_signal_data8.c.basesignal, 
            now_signal_data8.c.volsignal,
            now_signal_data8.c.rsi,
            now_signal_data8.c.datetime
        ).where(
            now_signal_data8.c.symbol == symbol,
        ).order_by(asc(now_signal_data8.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res




def signal_func10(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data9.c.symbol, 
            signal_data9.c.basesignal, 
            signal_data9.c.volsignal,
            signal_data9.c.rsi,
            signal_data9.c.datetime
        ).where(
            signal_data9.c.symbol == symbol,
            signal_data9.c.datetime >= start_now
        ).order_by(asc(signal_data9.c.datetime))

        stsql2 = select(
            now_signal_data9.c.symbol, 
            now_signal_data9.c.basesignal, 
            now_signal_data9.c.volsignal,
            now_signal_data9.c.rsi,
            now_signal_data9.c.datetime
        ).where(
            now_signal_data9.c.symbol == symbol,
        ).order_by(asc(now_signal_data9.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res




def signal_func11(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data10.c.symbol, 
            signal_data10.c.basesignal, 
            signal_data10.c.volsignal,
            signal_data10.c.rsi,
            signal_data10.c.datetime
        ).where(
            signal_data10.c.symbol == symbol,
            signal_data10.c.datetime >= start_now
        ).order_by(asc(signal_data10.c.datetime))

        stsql2 = select(
            now_signal_data10.c.symbol, 
            now_signal_data10.c.basesignal, 
            now_signal_data10.c.volsignal,
            now_signal_data10.c.rsi,
            now_signal_data10.c.datetime
        ).where(
            now_signal_data10.c.symbol == symbol,
        ).order_by(asc(now_signal_data10.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res






def signal_func12(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data11.c.symbol, 
            signal_data11.c.basesignal, 
            signal_data11.c.volsignal,
            signal_data11.c.rsi,
            signal_data11.c.datetime
        ).where(
            signal_data11.c.symbol == symbol,
            signal_data11.c.datetime >= start_now
        ).order_by(asc(signal_data11.c.datetime))

        stsql2 = select(
            now_signal_data11.c.symbol, 
            now_signal_data11.c.basesignal, 
            now_signal_data11.c.volsignal,
            now_signal_data11.c.rsi,
            now_signal_data11.c.datetime
        ).where(
            now_signal_data11.c.symbol == symbol,
        ).order_by(asc(now_signal_data11.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res




def signal_func13(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data12.c.symbol, 
            signal_data12.c.basesignal, 
            signal_data12.c.volsignal,
            signal_data12.c.rsi,
            signal_data12.c.datetime
        ).where(
            signal_data12.c.symbol == symbol,
            signal_data12.c.datetime >= start_now
        ).order_by(asc(signal_data12.c.datetime))

        stsql2 = select(
            now_signal_data12.c.symbol, 
            now_signal_data12.c.basesignal, 
            now_signal_data12.c.volsignal,
            now_signal_data12.c.rsi,
            now_signal_data12.c.datetime
        ).where(
            now_signal_data12.c.symbol == symbol,
        ).order_by(asc(now_signal_data12.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res




def signal_func14(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data13.c.symbol, 
            signal_data13.c.basesignal, 
            signal_data13.c.volsignal,
            signal_data13.c.rsi,
            signal_data13.c.datetime
        ).where(
            signal_data13.c.symbol == symbol,
            signal_data13.c.datetime >= start_now
        ).order_by(asc(signal_data13.c.datetime))

        stsql2 = select(
            now_signal_data13.c.symbol, 
            now_signal_data13.c.basesignal, 
            now_signal_data13.c.volsignal,
            now_signal_data13.c.rsi,
            now_signal_data13.c.datetime
        ).where(
            now_signal_data13.c.symbol == symbol,
        ).order_by(asc(now_signal_data13.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res



def signal_func15(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            signal_data14.c.symbol, 
            signal_data14.c.basesignal, 
            signal_data14.c.volsignal,
            signal_data14.c.rsi,
            signal_data14.c.datetime
        ).where(
            signal_data14.c.symbol == symbol,
            signal_data14.c.datetime >= start_now
        ).order_by(asc(signal_data14.c.datetime))

        stsql2 = select(
            now_signal_data14.c.symbol, 
            now_signal_data14.c.basesignal, 
            now_signal_data14.c.volsignal,
            now_signal_data14.c.rsi,
            now_signal_data14.c.datetime
        ).where(
            now_signal_data14.c.symbol == symbol,
        ).order_by(asc(now_signal_data14.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res




def signal_func16(symbol: str, limit: int):
    res = {'none': [], 'vol': [], 'du': [], 'voldu': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=52, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            rma_signal_rm.c.symbol, 
            rma_signal_rm.c.basesignal, 
            rma_signal_rm.c.volsignal,
            rma_signal_rm.c.rsi,
            rma_signal_rm.c.datetime
        ).where(
            rma_signal_rm.c.symbol == symbol,
            rma_signal_rm.c.datetime >= start_now
        ).order_by(asc(rma_signal_rm.c.datetime))

        stsql2 = select(
            now_rma_signal_rm.c.symbol, 
            now_rma_signal_rm.c.basesignal, 
            now_rma_signal_rm.c.volsignal,
            now_rma_signal_rm.c.rsi,
            now_rma_signal_rm.c.datetime
        ).where(
            now_rma_signal_rm.c.symbol == symbol,
        ).order_by(asc(now_rma_signal_rm.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            if limit > 0:
                df_1h = df_1h.iloc[-limit:]
            now_row = session.execute(stsql2).first()
            if now_row:
                df_1h.loc[len(df_1h)] = now_row
        
        print(df_1h)
        df_1h['datetime'] = df_1h['datetime'].astype(str).str.slice(0, 10)
        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'basesignal'].split(',')
            volsignal = df_1h.loc[i, 'volsignal'].split(',')
            rsi = df_1h.loc[i, 'rsi']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            if len(basesignal) > 1 and basesignal[1] != '':
                res['none'].append({'time': timestamp, 'signal': basesignal[1]})
                if basesignal[1][0] == rsi:
                    res['du'].append({'time': timestamp, 'signal': basesignal[1]})

            # volsignal[0]
            if len(volsignal) > 0 and volsignal[0] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[0]})
                if volsignal[0][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[0]})

            # volsignal[1]
            if len(volsignal) > 1 and volsignal[1] != '':
                res['vol'].append({'time': timestamp, 'signal': volsignal[1]})
                if volsignal[1][0] == rsi:
                    res['voldu'].append({'time': timestamp, 'signal': volsignal[1]})

    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res

def signal_func17(symbol: str, limit: int):
    res = {'none': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            sibaginu_table.c.symbol, 
            sibaginu_table.c.base_signal, 
            sibaginu_table.c.status_signal,
            sibaginu_table.c.datetime
        ).where(
            sibaginu_table.c.symbol == symbol,
            sibaginu_table.c.datetime >= start_now
        ).order_by(asc(sibaginu_table.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'base_signal']
            angle = df_1h.loc[i, 'status_signal']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            # if len(basesignal) > 1 and basesignal[1] != '' and in ('S1', 'S2', 'S3'):
            if basesignal:
                res['none'].append({'time': timestamp, 'signal': basesignal+basesignal, 'angle': angle})
        
    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res

def signal_func18(symbol: str, angle: int, limit: int):
    res = {'none': [], 'filter': [], 'filter2': []}
    
    try:        
        # 시작일 지정
        start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")
            
        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # Select SQL
        stsql = select(ex_signal_data_table.c.symbol, 
                       ex_signal_data_table.c.basesignal, 
                       ex_signal_data_table.c.volsignal,
                       ex_signal_data_table.c.rsi,
                       ex_signal_data_table.c.datetime).where(
                       ex_signal_data_table.c.symbol == symbol,
                       ex_signal_data_table.c.datetime >= start_now
        ).order_by(asc(ex_signal_data_table.c.datetime))

        stsql2 = select(now_ex_signal_data_table.c.symbol, 
                        now_ex_signal_data_table.c.basesignal, 
                        now_ex_signal_data_table.c.volsignal,
                        now_ex_signal_data_table.c.rsi,
                        now_ex_signal_data_table.c.datetime).where(
                        now_ex_signal_data_table.c.symbol == symbol
        ).order_by(asc(now_ex_signal_data_table.c.datetime))

        stsql3 = select(test_line_table.c.new_smart, 
                        test_line_table.c.test_line, 
                        test_line_table.c.test_line2,
                        test_line_table.c.test_line3,
                        test_line_table.c.test_line4,
                        test_line_table.c.datetime).where(
                        test_line_table.c.symbol == symbol,
                        test_line_table.c.datetime >= start_now
        ).order_by(asc(test_line_table.c.datetime))

        stsql4 = select(arrangement_table.c.arrangement_1h, 
                        arrangement_table.c.arrangement_2h, 
                        arrangement_table.c.arrangement_4h,
                        arrangement_table.c.datetime).where(
                        arrangement_table.c.symbol == symbol,
                        arrangement_table.c.datetime >= start_now
        ).order_by(asc(arrangement_table.c.datetime))
            
        # Limit 지정
        if limit == 0:
            with Session(engine) as session:
                df_1h = pd.DataFrame(session.execute(stsql))
                new_now_data = pd.DataFrame(session.execute(stsql2))
                new_now_data['datetime'] = new_now_data['datetime'].apply(lambda x: x[:10])  # 시까지만 남김
                df_1h.loc[len(df_1h)] = new_now_data.iloc[0]
            
            with Session(engine2) as session:
                df2_1h = pd.DataFrame(session.execute(stsql3))
                df3_1h = pd.DataFrame(session.execute(stsql4))
        elif limit > 0:
            with Session(engine) as session:
                if limit == 1500:
                    df_1h = pd.DataFrame(session.execute(stsql)).iloc[:]    
                else:
                    df_1h = pd.DataFrame(session.execute(stsql)).iloc[-limit:]
                new_now_data = pd.DataFrame(session.execute(stsql2))
                new_now_data['datetime'] = new_now_data['datetime'].apply(lambda x: x[:10])  # 시까지만 남김
                df_1h.loc[len(df_1h)] = new_now_data.iloc[0]

            with Session(engine2) as session:
                if limit == 1500:
                    df2_1h = pd.DataFrame(session.execute(stsql3))
                    df3_1h = pd.DataFrame(session.execute(stsql4))
                else:
                    df2_1h = pd.DataFrame(session.execute(stsql3)).iloc[-limit:]
                    df3_1h = pd.DataFrame(session.execute(stsql4)).iloc[-limit:]

        sub_merge_df_1h = pd.merge(df_1h, df2_1h, on='datetime', how='left')
        merge_df_1h = pd.merge(sub_merge_df_1h, df3_1h, on='datetime', how='left')

        signal_state = ''

        if angle == 0:
            for i in merge_df_1h.index:
                basesignal = merge_df_1h.loc[i, 'basesignal'].split(',')
                if basesignal[1] != '':
                    if (('L' in basesignal[1] and merge_df_1h.loc[i, 'test_line'] > merge_df_1h.loc[i, 'new_smart']) or 
                        ('S' in basesignal[1] and merge_df_1h.loc[i, 'test_line'] < merge_df_1h.loc[i, 'new_smart'])):
                        if signal_state in ['L', ''] and 'S' in basesignal[1]:
                            res['filter'].append(
                                {   
                                    'time' : mktime((datetime.fromtimestamp(datetime.strptime(merge_df_1h.loc[i, 'datetime'], 
                                                                                            '%Y%m%d%H'
                                                    ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                                    'signal' : basesignal[1]
                                }
                            )
                            signal_state = 'S'
                        elif signal_state in ['S', ''] and 'L' in basesignal[1]:
                            res['filter'].append(
                                {   
                                    'time' : mktime((datetime.fromtimestamp(datetime.strptime(merge_df_1h.loc[i, 'datetime'], 
                                                                                            '%Y%m%d%H'
                                                    ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                                    'signal' : basesignal[1]
                                }
                            )
                            signal_state = 'L'
                    elif symbol in ['ETH', 'ETHUSDT'] and merge_df_1h.loc[i, 'datetime'] in ['2025112310', '2025120223']:
                        res['filter'].append(
                                {   
                                    'time' : mktime((datetime.fromtimestamp(datetime.strptime(merge_df_1h.loc[i, 'datetime'], 
                                                                                            '%Y%m%d%H'
                                                    ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                                    'signal' : basesignal[1]
                                }
                            )
                        signal_state = 'L'

                    if merge_df_1h.loc[i, 'test_line'] > 35:
                        res['filter2'].append(
                            {   
                                'time' : mktime((datetime.fromtimestamp(datetime.strptime(merge_df_1h.loc[i, 'datetime'], 
                                                                                        '%Y%m%d%H'
                                                ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                                'signal' : basesignal[1]
                            }
                        )
                    
                    res['none'].append(
                        {
                            'time' : mktime((datetime.fromtimestamp(datetime.strptime(merge_df_1h.loc[i, 'datetime'], 
                                                                                    '%Y%m%d%H'
                                            ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                            'signal' : basesignal[1]
                        }
                    )
                # else:
                #     if (merge_df_1h.loc[i, 'arrangement_1h'] == merge_df_1h.loc[i, 'arrangement_1h'] 
                #         == merge_df_1h.loc[i, 'arrangement_1h'] == 1):
                #         pass
                #     elif (merge_df_1h.loc[i, 'arrangement_1h'] == merge_df_1h.loc[i, 'arrangement_1h'] 
                #           == merge_df_1h.loc[i, 'arrangement_1h'] == 1):
                #         pass

        else:
            stsql4 = select(b_ticker_price_table.c.pink, 
                            b_ticker_price_table.c.datetime).where(
                            b_ticker_price_table.c.symbol == symbol,
                            b_ticker_price_table.c.datetime >= start_now
            ).order_by(asc(b_ticker_price_table.c.datetime))
            with Session(engine) as session:
                df3_1h = pd.DataFrame(session.execute(stsql4))
            
            sub_merge_df_1h = copy(merge_df_1h)
            merge_df_1h = pd.merge(sub_merge_df_1h, df3_1h, on='datetime', how='left')

            for i in merge_df_1h.index:
                if i < 5:
                    continue
                basesignal = merge_df_1h.loc[i, 'basesignal'].split(',')
                if basesignal[1] != '':
                    y_raw = np.log([j for j in merge_df_1h['pink'].iloc[i-4:i+1]])
                    x = np.arange(5).reshape(-1, 1)

                    # 선형 회귀로 slope 계산
                    model = LinearRegression().fit(x, y_raw)
                    slope = model.coef_[0]

                    # slope → 각도 변환
                    theta_rad = np.arctan(slope*100)
                    theta_deg = np.degrees(theta_rad)
                    
                    if (('L' in basesignal[1] and theta_deg > angle) or
                        ('S' in basesignal[1] and theta_deg < -angle)):
                        res['none'].append(
                            {
                                'time' : mktime((datetime.fromtimestamp(datetime.strptime(merge_df_1h.loc[i, 'datetime'], 
                                                                                        '%Y%m%d%H'
                                                ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                                'signal' : basesignal[1]
                            }
                        )
    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res

def signal_func19(symbol: str, limit: int):
    res = {'none': [], 'filter': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            angle_signal_table.c.symbol, 
            angle_signal_table.c.base_signal,
            angle_signal_table.c.datetime
        ).where(
            angle_signal_table.c.symbol == symbol,
            angle_signal_table.c.datetime >= start_now
        ).order_by(asc(angle_signal_table.c.datetime))

        stsql2 = select(
            test_line_table.c.symbol, 
            test_line_table.c.new_smart,
            test_line_table.c.test_line,
            test_line_table.c.test_line2,
            test_line_table.c.test_line3,
            test_line_table.c.datetime
        ).where(
            test_line_table.c.symbol == symbol,
            test_line_table.c.datetime >= start_now
        ).order_by(asc(test_line_table.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            df2_1h = pd.DataFrame(session.execute(stsql2))

        # 📘 각 row 처리
        for i in df_1h.index:
            basesignal = df_1h.loc[i, 'base_signal']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            # if len(basesignal) > 1 and basesignal[1] != '' and in ('S1', 'S2', 'S3'):
            if basesignal:
                check_df = df2_1h[df2_1h['datetime'] == df_1h.loc[i, 'datetime']]
                if ((check_df.iloc[0]['new_smart'] < check_df.iloc[0]['test_line3'] and
                     basesignal == 'L') or
                    (check_df.iloc[0]['new_smart'] > check_df.iloc[0]['test_line2'] and
                     basesignal == 'S')):
                    res['filter'].append({'time': timestamp, 'signal': basesignal+basesignal})    
                res['none'].append({'time': timestamp, 'signal': basesignal+basesignal})
    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res

def signal_func20(symbol: str, adx1: int, adx2: int, limit: int):
    res = {'none': [], 'filter': [], 'filter2': []}
    
    try:
        start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=5, hours=60)).strftime("%Y%m%d%H")
        start_now2 = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # 📘 쿼리 정의
        stsql = select(
            angle_signal_table.c.symbol, 
            angle_signal_table.c.test_signal,
            angle_signal_table.c.datetime
        ).where(
            angle_signal_table.c.symbol == symbol,
            angle_signal_table.c.datetime >= start_now
        ).order_by(asc(angle_signal_table.c.datetime))

        stsql2 = select(
            test_line_table.c.symbol, 
            test_line_table.c.new_smart,
            test_line_table.c.test_line,
            test_line_table.c.test_line2,
            test_line_table.c.test_line3,
            test_line_table.c.test_line4,
            test_line_table.c.datetime
        ).where(
            test_line_table.c.symbol == symbol,
            test_line_table.c.datetime >= start_now
        ).order_by(asc(test_line_table.c.datetime))

        # 📘 DB 접속 및 데이터 로드
        with Session(engine2) as session:
            df_1h = pd.DataFrame(session.execute(stsql))
            df2_1h = pd.DataFrame(session.execute(stsql2))
            df2_1h['adx'] = ta.adx(df2_1h["test_line2"], 
                                   df2_1h["test_line3"], 
                                   df2_1h["test_line"], 
                                   length=adx1)[f'ADX_{adx1}']

        # 📘 각 row 처리
        for i in df_1h.index:
            if df_1h.loc[i, 'datetime'] < start_now2:
                continue

            basesignal = df_1h.loc[i, 'test_signal']
            dt = parse_datetime_string(df_1h.loc[i, 'datetime'])
            dt_kst = dt - timedelta(hours=9)  # UTC → KST 보정
            timestamp = time.mktime(dt_kst.timetuple())

            # basesignal[1]
            # if len(basesignal) > 1 and basesignal[1] != '' and in ('S1', 'S2', 'S3'):
            if basesignal:
                check_df = df2_1h[df2_1h['datetime'] == df_1h.loc[i, 'datetime']]
                if ((check_df.iloc[0]['new_smart'] < check_df.iloc[0]['test_line'] and
                     basesignal == 'L') or
                    (check_df.iloc[0]['new_smart'] > check_df.iloc[0]['test_line'] and
                     basesignal == 'S')):
                    res['filter'].append({'time': timestamp, 'signal': basesignal+basesignal})

                if check_df.iloc[0]['adx'] > adx2:
                    res['filter2'].append({'time': timestamp, 'signal': basesignal+basesignal})
                res['none'].append({'time': timestamp, 'signal': basesignal+basesignal})
    except Exception as e:
        print(f"Signal Error: {e}")
        return {'msg': "Signal Error"}

    return res

