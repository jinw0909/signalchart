import httpx
import pandas_ta as ta
import time
import numpy as np
from copy import deepcopy
from sklearn.linear_model import LinearRegression
from pandas import DataFrame, to_datetime, concat, read_sql, isna, merge
from sqlalchemy.orm import Session
from sqlalchemy import select, asc, desc
from datetime import datetime, timedelta
from pytz import timezone
from time import mktime
from requests import get
from config import (b_ticker_price_table, now_b_ticker_price_table, 
                    custom_heikin_table, now_custom_heikin_table, 
                    ex_signal_data_table, trend_line_table, 
                    final_signal_data_count_table, smart_chart_table, 
                    now_smart_chart_table, engine,
                    b_ticker_price_4h_table, b_ticker_price_6h_table,
                    b_ticker_price_12h_table, b_ticker_price_1d_table,
                    sibaginu_table, angle_signal_table, test_line_table, 
                    angle_signal_table, symbol_sideways_table, long_short_rate_table,
                    arrangement_table, long_short_rate_table, engine2
)

import warnings
warnings.filterwarnings("ignore")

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


class CandleFunc:
    def __init__(self) -> None:
        self.return_dict_data = dict(result=[], profit=0, 
                                     profit1=[], profit2=[], loss1=[], loss2=[],
                                     win_count=0, loss_count=0,
                                     reCode=0, message='OK')
        self.upline = 1.001
        self.downline = 0.999
        self.status_code = 200
        self.send_text = ''
        
    # Ichimoku
    def candle_func(self, symbol: str, limit: int, interval: str) -> None:
        try:
            stq_limit = limit if limit else 634
            stq_table = b_ticker_price_4h_table if interval == '4h' else (
                        b_ticker_price_6h_table if interval == '6h' else (
                        b_ticker_price_12h_table if interval == '12h' else b_ticker_price_1d_table
            ))

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            # Select SQL
            stsql = select(stq_table.c.open,
                           stq_table.c.high,
                           stq_table.c.low,
                           stq_table.c.close,
                           stq_table.c.datetime).where(
                           stq_table.c.symbol == symbol
            ).order_by(desc(stq_table.c.datetime)).limit(stq_limit)
            
            # Limit 지정
            with Session(engine2) as session:
                df = DataFrame(session.execute(stsql))
                
            for i in reversed(df.index):
                
                self.return_dict_data['result'].append(
                    {
                        'datetime' : mktime((datetime.fromtimestamp(datetime.strptime(df.loc[i, 'datetime'],
                                                                                      '%Y%m%d%H'
                        ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                        'open' : df.loc[i, 'open'],
                        'high' : df.loc[i, 'high'],
                        'low' : df.loc[i, 'low'],
                        'close' : df.loc[i, 'close']
                    }
                )

        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)

    # 기본캔들
    def candle_candle_func(self, symbol: str, limit: int) -> None:
        try:
            # 한국 기준 시간 수집
            seoul_tz = timezone('Asia/Seoul')
            now = datetime.now(seoul_tz)
            start_now = now - timedelta(weeks=4) - timedelta(hours=60)
                
            # 시간 문자열 형식 변환
            str_start_now = start_now.strftime("%Y%m%d%H")
            str_now = now.strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            # DB Session
            with Session(engine) as session:
                # 과거 데이터 조회
                past_query = select(b_ticker_price_table.c.open,
                                    b_ticker_price_table.c.high,
                                    b_ticker_price_table.c.low,
                                    b_ticker_price_table.c.close,
                                    b_ticker_price_table.c.pink,
                                    b_ticker_price_table.c.datetime).where(
                    b_ticker_price_table.c.symbol == symbol,
                    b_ticker_price_table.c.datetime >= str_start_now,
                    b_ticker_price_table.c.datetime < str_now
                )
                past_data = read_sql(past_query, session.bind)

                # 현재 및 미래 데이터 조회
                current_query = select(now_b_ticker_price_table.c.open,
                                       now_b_ticker_price_table.c.high,
                                       now_b_ticker_price_table.c.low,
                                       now_b_ticker_price_table.c.close,
                                       now_b_ticker_price_table.c.pink,
                                       now_b_ticker_price_table.c.datetime).where(
                    now_b_ticker_price_table.c.symbol == symbol
                )
                current_data = read_sql(current_query, session.bind)
            
            # 데이터 병합 및 정렬
            combined_data = concat([past_data, current_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            # Limit 요청 시 반환
            if limit == 1500:
                pass
            elif limit > 0:
                combined_data = combined_data.tail(limit)
            
            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple()),
                'open': row.get('open', None),
                'high': row.get('high', None),
                'low': row.get('low', None),
                'close': row.get('close', None),
                'pink': row.get('pink', None)
            }, axis=1).tolist()

        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Senkoua Line 
    def senkoua_line_func(self, symbol: str, limit: int) -> None:
        try:
            # 한국 기준 시간 수집
            seoul_tz = timezone('Asia/Seoul')
            now = datetime.now(seoul_tz)
            start_now = now - timedelta(weeks=4) - timedelta(hours=60)

            # 시간 문자열 형식 변환
            str_start_now = start_now.strftime('%Y%m%d%H')

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 과거 데이터 조회
                past_query = select(custom_heikin_table.c.senkoua,
                                    custom_heikin_table.c.datetime).where(
                    custom_heikin_table.c.symbol == symbol,
                    custom_heikin_table.c.datetime >= str_start_now
                )
                past_data = read_sql(past_query, session.bind)

                # 현재 및 미래 데이터 조회
                current_query = select(now_custom_heikin_table.c.senkoua,
                                       now_custom_heikin_table.c.datetime).where(
                                       now_custom_heikin_table.c.symbol == symbol
                )
                current_data = read_sql(current_query, session.bind)

            # 데이터 병합 및 정렬
            combined_data = concat([past_data, current_data], 
                                   ignore_index=True).sort_values(by='datetime', ascending=True)

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9-26)).timetuple()),
                'senkoua': row['senkoua']
            }, axis=1).tolist()

            del self.return_dict_data['result'][-26:]

        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # UT Line 
    def ut_line_func(self, symbol: str, limit: int) -> None:
        try:
            # 한국 기준 시간 수집
            seoul_tz = timezone('Asia/Seoul')
            now = datetime.now(seoul_tz)
            start_now = now - timedelta(weeks=4) - timedelta(hours=60)

            # 시간 문자열 형식 변환
            str_start_now = start_now.strftime('%Y%m%d%H')

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 과거 데이터 조회
                past_query = select(smart_chart_table.c.x_atrt,
                                    smart_chart_table.c.datetime).where(
                    smart_chart_table.c.symbol == symbol,
                    smart_chart_table.c.datetime >= str_start_now
                )
                past_data = read_sql(past_query, session.bind)

            # 데이터 병합 및 정렬
            combined_data = concat([past_data], 
                                   ignore_index=True).sort_values(by='datetime', ascending=True)

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple()),
                'value': row['x_atrt']
            }, axis=1).tolist()
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Custom Candle
    async def custom_candle_func(self, symbol: str, interval: str, limit: int) -> None:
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
            df = DataFrame(data=binance_list, columns=columns)

            # Base Candle
            df_candle = df.astype({'open' : float, 'high' : float, 'low' : float, 'close' : float, 'volume' : float})
            df_candle.drop(['Close time', 'Quote asset volume', 'Number of trades', 
                            'Taker buy base asset volume', 'Taker buy quote asset volume', 'Ignore'], 
                           axis=1, inplace=True)
            
            df_candle['datetime'] = (to_datetime(df_candle['datetime'], unit='ms', utc=True))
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
            df_candle['datetime'] = (to_datetime(df_candle['datetime'], unit='ms') + timedelta(hours=9))

            for i in df_candle.index:
                if not isna(df_candle['ema'].iloc[i]) and not isna(df_candle['hma'].iloc[i]) and not isna(df_candle['vwma'].iloc[i]):
                    self.return_dict_data['result'].append(dict(time=df_candle['datetime'].iloc[i].timestamp(),
                                                                open=df_candle['open'].iloc[i],
                                                                high=df_candle['high'].iloc[i],
                                                                low=df_candle['low'].iloc[i],
                                                                close=df_candle['close'].iloc[i],
                                                                ema=df_candle['ema'].iloc[i],
                                                                vwma=df_candle['vwma'].iloc[i],
                                                                hma=df_candle['hma'].iloc[i],
                                                                rma=df_candle['rma'].iloc[i]))
                else:
                    self.return_dict_data['result'].append(dict(time=df_candle['datetime'].iloc[i].timestamp(),
                                                                open=df_candle['open'].iloc[i],
                                                                high=df_candle['high'].iloc[i],
                                                                low=df_candle['low'].iloc[i],
                                                                close=df_candle['close'].iloc[i]))            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Candle Angle
    async def candle_angle_func(self, symbol: str, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

            if start_now < '2025110900':
                start_now = '2025110900'

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine2) as session:
                # 과거 데이터 조회
                query = select(sibaginu_table.c.status_signal,
                               sibaginu_table.c.datetime).where(
                               sibaginu_table.c.symbol == symbol,
                               sibaginu_table.c.datetime >= start_now
                )
                query_data = read_sql(query, session.bind)

            # 데이터 병합 및 정렬
            combined_data = concat([query_data], 
                                   ignore_index=True).sort_values(by='datetime', ascending=True)

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple()),
                'angle': round(float(row['status_signal']), 4)
            }, axis=1).tolist()
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Candle Angle
    async def candle_oi_func(self, symbol: str, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine2) as session:
                # 과거 데이터 조회
                query = select(long_short_rate_table.c.open_interest,
                               long_short_rate_table.c.long_account,
                               long_short_rate_table.c.short_account,
                               long_short_rate_table.c.datetime).where(
                               long_short_rate_table.c.symbol == symbol,
                               long_short_rate_table.c.datetime >= start_now
                )
                query_data = read_sql(query, session.bind)

            # 데이터 병합 및 정렬
            combined_data = concat([query_data], 
                                   ignore_index=True).sort_values(by='datetime', ascending=True)

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple()),
                'oi': round(float(row['open_interest']), 4),
                'long': round(float(row['long_account']), 4),
                'short': round(float(row['short_account']), 4)
            }, axis=1).tolist()
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Candle Angle
    async def candle_angle_func2(self, symbol: str, limit: int) -> None:
        try:
            start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            # 📘 쿼리 정의
            stsql = select(
                angle_signal_table.c.symbol, 
                angle_signal_table.c.test_signal,
                angle_signal_table.c.profit_line,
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
                df_1h = DataFrame(session.execute(stsql))
                df2_1h = DataFrame(session.execute(stsql2))

            # 📘 각 row 처리
            for i in df_1h.index:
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
                        self.return_dict_data['result'] = {'time': timestamp, 
                                                           'price1': float(df_1h.loc[i, 'profit_line']),
                                                           'price2': float(df_1h.loc[i, 'profit_line'])/1.01*1.02}
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def angle_line_func(self, symbol: str, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine2) as session:
                # 과거 데이터 조회
                query = select(test_line_table.c.new_smart,
                               test_line_table.c.datetime).where(
                               test_line_table.c.symbol == symbol,
                               test_line_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

            # 데이터 병합 및 정렬
            combined_data = concat([query_data], 
                                   ignore_index=True).sort_values(by='datetime', ascending=True)

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple()),
                'line': round(float(row['new_smart']), 4)
            }, axis=1).tolist()
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)
            
    # Angle Line
    async def transparent_func(self, symbol: str, filter: int, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(arrangement_table.c.arrangement_1h, 
                                arrangement_table.c.arrangement_2h, 
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now
                ).order_by(asc(arrangement_table.c.datetime))
                query_data4 = read_sql(query4, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data = merge(combined_data_sub2, combined_data4, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            signal_state = ''
            max_deg = 0 if symbol in ['BTC', 'BTCUSDT'] else 0
            combined_data['adx'] = ta.adx(combined_data["high"], 
                                          combined_data["low"], 
                                          combined_data["close"], 
                                          length=11)[f'ADX_11']

            for i, row in combined_data.iterrows():
                if i >= len(combined_data)-1 or i < 170:
                    continue
                
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                if signal:
                    # if (('L' in signal and row['new_smart'] < row['close']) or
                    #     ('S' in signal and row['new_smart'] > row['close'])):
                    signal_state = signal
                    continue
                #         self.return_dict_data['result'] = list()

                if len(self.return_dict_data['result']) == 0:
                    if ( (row['close'] > row['open'] > row['pink'] and row['pink'] > row['low'] and 'L' in signal_state and row['open'] < row['close']) or 
                         (row['close'] < row['open'] < row['pink'] and row['pink'] < row['high'] and 'S' in signal_state and row['open'] > row['close']) ):
                        y_raw = np.log([i for i in combined_data['pink'].iloc[i-4:i+1]])
                        x = np.arange(5).reshape(-1, 1)

                        # 선형 회귀로 slope 계산
                        model = LinearRegression().fit(x, y_raw)
                        slope = model.coef_[0]

                        # slope → 각도 변환
                        theta_rad = np.arctan(slope*100)
                        theta_deg = np.degrees(theta_rad)
                        if abs(theta_deg) > max_deg and (
                                (row['open'] < row['close'] and 'L' in signal_state ) or 
                                (row['open'] > row['close'] and 'S' in signal_state)):
                                # (row['arrangement_2h'] == row['arrangement_4h'] == 1 and 'L' in signal_state ) or 
                                # (row['arrangement_2h'] == row['arrangement_4h'] == -1 and 'S' in signal_state)):
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : ''})
                else:
                    if not ((row['close'] > row['open'] > row['pink'] and row['pink'] > row['low'] and 'L' in signal_state and row['open'] < row['close']) or 
                            (row['close'] < row['open'] < row['pink'] and row['pink'] < row['high'] and 'S' in signal_state and row['open'] > row['close']) ):
                        if self.return_dict_data['result'][-1]['to'] == '':
                            time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            if self.return_dict_data['result'][-1]['from'] > time3:
                                self.return_dict_data['result'][-1]['to'] = time2
                            else:
                                self.return_dict_data['result'][-1]['to'] = time3
                    else:
                        if self.return_dict_data['result'][-1]['to'] != '':
                            y_raw = np.log([i for i in combined_data['pink'].iloc[i-4:i+1]])
                            x = np.arange(5).reshape(-1, 1)

                            # 선형 회귀로 slope 계산
                            model = LinearRegression().fit(x, y_raw)
                            slope = model.coef_[0]

                            # slope → 각도 변환
                            theta_rad = np.arctan(slope*100)
                            theta_deg = np.degrees(theta_rad)
                            if abs(theta_deg) > max_deg and (
                                (row['open'] < row['close'] and 'L' in signal_state) or 
                                (row['open'] > row['close'] and 'S' in signal_state)):
                                # (row['arrangement_2h'] == row['arrangement_4h'] == 1 and 'L' in signal_state ) or 
                                # (row['arrangement_2h'] == row['arrangement_4h'] == -1 and 'S' in signal_state)):
                                self.return_dict_data['result'].append({'from' : time,
                                                                        'to' : ''})

            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)
    
    # Angle Line
    async def transparent_func2(self, symbol: str, check: str, filter: int, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # high
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

            max_deg = 5 if symbol in ['BTC', 'BTCUSDT'] else 10

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data = merge(combined_data_sub, combined_data3, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            combined_data['adx'] = ta.adx(combined_data["high"], 
                                          combined_data["low"], 
                                          combined_data["close"], 
                                          length=11)[f'ADX_11']

            # 결과 매핑
            signal_state = ''

            for i, row in combined_data.iterrows():
                if i >= len(combined_data)-1:
                    continue

                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                if signal:
                    signal_state = signal
                
                high_line = 'close' if check == 'close' else 'high'
                low_line = 'close' if check == 'close' else 'low'

                if filter == 0:
                    if len(self.return_dict_data['result']) == 0:
                        if row['pink']*self.upline < row[low_line] and 'L' in signal_state:
                            # y_raw = np.log([i for i in combined_data['pink'].iloc[i-4:i+1]])
                            # x = np.arange(5).reshape(-1, 1)

                            # # 선형 회귀로 slope 계산
                            # model = LinearRegression().fit(x, y_raw)
                            # slope = model.coef_[0]

                            # # slope → 각도 변환
                            # theta_rad = np.arctan(slope*100)
                            # theta_deg = np.degrees(theta_rad)
                            # if abs(theta_deg) > max_deg:
                            if row['adx'] > 20:
                                self.return_dict_data['result'].append({'from' : time,
                                                                        'to' : ''})
                    else:
                        if not (row['pink']*self.upline < row[low_line] and 'L' in signal_state):
                            if self.return_dict_data['result'][-1]['to'] == '':
                                time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                                self.return_dict_data['result'][-1]['to'] = time2
                        else:
                            if self.return_dict_data['result'][-1]['to'] != '' and theta_deg > max_deg:
                                self.return_dict_data['result'].append({'from' : time,
                                                                        'to' : ''})
                else:
                    if len(self.return_dict_data['result']) == 0:
                        if row['pink']*self.downline > row[high_line] and 'S' in signal_state:
                            # y_raw = np.log([i for i in combined_data['pink'].iloc[i-4:i+1]])
                            # x = np.arange(5).reshape(-1, 1)

                            # # 선형 회귀로 slope 계산
                            # model = LinearRegression().fit(x, y_raw)
                            # slope = model.coef_[0]

                            # # slope → 각도 변환
                            # theta_rad = np.arctan(slope*100)
                            # theta_deg = np.degrees(theta_rad)
                            # if abs(theta_deg) > max_deg:
                            if row['adx'] > 20:
                                self.return_dict_data['result'].append({'from' : time,
                                                                        'to' : ''})
                    else:
                        if not (row['pink']*self.downline > row[high_line] and 'S' in signal_state):
                            if self.return_dict_data['result'][-1]['to'] == '':
                                time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                                self.return_dict_data['result'][-1]['to'] = time2
                        else:
                            if self.return_dict_data['result'][-1]['to'] != '':
                                # y_raw = np.log([i for i in combined_data['pink'].iloc[i-4:i+1]])
                                # x = np.arange(5).reshape(-1, 1)

                                # # 선형 회귀로 slope 계산
                                # model = LinearRegression().fit(x, y_raw)
                                # slope = model.coef_[0]

                                # # slope → 각도 변환
                                # theta_rad = np.arctan(slope*100)
                                # theta_deg = np.degrees(theta_rad)
                                # if abs(theta_deg) > max_deg:
                                if row['adx'] > 20:
                                    self.return_dict_data['result'].append({'from' : time,
                                                                            'to' : ''})

            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_func3(self, symbol: str, filter: int, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(trend_line_table.c.middleend,
                                trend_line_table.c.datetime2.label("datetime")).where(
                                trend_line_table.c.symbol == symbol,
                                trend_line_table.c.candle_limit == 52,
                                trend_line_table.c.datetime2 >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # if interval == 0:
            combined_data['ema'] = combined_data['pink']
            # else:
            #     combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            rsi_state = ''
            sub_rsi_state = ''
            combined_data['rsi'] = ta.rsi(combined_data['close'], 14)
            
            for i, row in combined_data.iterrows():
                if i == 0:
                    max_deg = 5 if row['pink'] > 1000 else (
                              8 if row['pink'] > 100 else 10)

                if i >= len(combined_data)-1 or i < 170:
                    continue
                
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())

                if signal:
                    if filter == 0:
                        signal_state = signal
                    elif filter == 1:
                        if (('L' in signal and row['new_smart'] < row['close']) or
                            ('S' in signal and row['new_smart'] > row['close'])):
                            signal_state = signal

                if len(self.return_dict_data['result']) == 0:
                    if ( (row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state) or 
                         (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state) ):
                        y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                        x = np.arange(5).reshape(-1, 1)

                        # 선형 회귀로 slope 계산
                        model = LinearRegression().fit(x, y_raw)
                        slope = model.coef_[0]

                        # slope → 각도 변환
                        theta_rad = np.arctan(slope*100)
                        theta_deg = np.degrees(theta_rad)
                        # print(row['middleend'], row['datetime'])
                        if (('L' in signal_state and theta_deg > max_deg) or
                            ('S' in signal_state and theta_deg < -max_deg)):
                        # if (('L' in signal_state and (row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1)) or
                        #     ('S' in signal_state and (row['arrangement_4h'] == -1 and row['arrangement_4h'] == -1))):
                            if not row['sideways']:
                                self.return_dict_data['result'].append({'from' : time,
                                                                        'to' : '',
                                                                        'signal' : signal_state})
                else:
                    if not ((row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state) or 
                            (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state) ):
                        if self.return_dict_data['result'][-1]['to'] == '':
                            time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            if self.return_dict_data['result'][-1]['from'] > time3:
                                self.return_dict_data['result'][-1]['to'] = time2
                            else:
                                self.return_dict_data['result'][-1]['to'] = time3
                    else:
                        if self.return_dict_data['result'][-1]['to'] != '' and not row['sideways']:
                            y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                            x = np.arange(5).reshape(-1, 1)

                            # 선형 회귀로 slope 계산
                            model = LinearRegression().fit(x, y_raw)
                            slope = model.coef_[0]

                            # slope → 각도 변환
                            theta_rad = np.arctan(slope*100)
                            theta_deg = np.degrees(theta_rad)
                            # print(theta_deg, row['datetime'])
                            if (('L' in signal_state and theta_deg > max_deg) or
                                ('S' in signal_state and theta_deg < -max_deg)):
                            # if (('L' in signal_state and (row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1)) or
                            #     ('S' in signal_state and (row['arrangement_4h'] == -1 and row['arrangement_4h'] == -1))):
                                # if not rsi_state:
                                self.return_dict_data['result'].append({'from' : time,
                                                                        'to' : '',
                                                                        'signal' : signal_state})

            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_func5(self, symbol: str, filter: int, rsi: int, preimum: int,
                                smart: int, angle: float, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(final_signal_data_count_table.c.rsi_l,
                                final_signal_data_count_table.c.rsi_s,
                                final_signal_data_count_table.c.bsignal_l,
                                final_signal_data_count_table.c.bsignal_s,
                                final_signal_data_count_table.c.smart_l,
                                final_signal_data_count_table.c.smart_s,
                                final_signal_data_count_table.c.datetime).where(
                                final_signal_data_count_table.c.datetime >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # if interval == 0:
            combined_data['ema'] = combined_data['pink']
            # else:
            #     combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            rsi_state = ''
            sub_rsi_state = ''
            combined_data['rsi'] = ta.rsi(combined_data['close'], 14)
            
            for i, row in combined_data.iterrows():
                if i == 0:
                    if angle != 0:
                        max_deg = angle
                    else:
                        max_deg = 5 if row['pink'] > 1000 else (
                                  8 if row['pink'] > 100 else 10)
                
                if i >= len(combined_data)-1 or i < 170:
                    continue
                
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                if row['rsi'] < 30:
                    rsi_state = 'S'
                elif row['rsi'] > 70:
                    rsi_state = 'L'

                if signal:
                    # if filter == 0:
                    #     signal_state = signal
                    #     rsi_state = ''
                    # elif filter == 1:
                    #     if (('L' in signal and row['new_smart'] < row['close']) or
                    #         ('S' in signal and row['new_smart'] > row['close'])):
                    signal_state = signal
                            # rsi_state = ''

                if len(self.return_dict_data['result']) == 0:
                    if ( (row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state) or 
                         (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state) ):
                        y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                        x = np.arange(5).reshape(-1, 1)

                        # 선형 회귀로 slope 계산
                        model = LinearRegression().fit(x, y_raw)
                        slope = model.coef_[0]

                        # slope → 각도 변환
                        theta_rad = np.arctan(slope*100)
                        theta_deg = np.degrees(theta_rad)
                        # print(row['middleend'], row['datetime'])
                        if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                            ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            # if not row['sideways']:
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : '',
                                                                    'signal' : signal_state})
                else:
                    if not ((row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state) or 
                            (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state) ):
                        if self.return_dict_data['result'][-1]['to'] == '':
                            time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            if self.return_dict_data['result'][-1]['from'] > time3:
                                self.return_dict_data['result'][-1]['to'] = time2
                            else:
                                self.return_dict_data['result'][-1]['to'] = time3
                    else:
                        if self.return_dict_data['result'][-1]['to'] != '':
                            y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                            x = np.arange(5).reshape(-1, 1)

                            # 선형 회귀로 slope 계산
                            model = LinearRegression().fit(x, y_raw)
                            slope = model.coef_[0]

                            # slope → 각도 변환
                            theta_rad = np.arctan(slope*100)
                            theta_deg = np.degrees(theta_rad)
                            if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                                ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            # if (('L' in signal_state and (row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1)) or
                            #     ('S' in signal_state and (row['arrangement_4h'] == -1 and row['arrangement_4h'] == -1))):
                                # if not rsi_state:
                                self.return_dict_data['result'].append({'from' : time,
                                                                        'to' : '',
                                                                        'signal' : signal_state})

            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_func6(self, symbol: str, filter: int, rsi: int, preimum: int,
                                smart: int, angle: float, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(final_signal_data_count_table.c.rsi_l,
                                final_signal_data_count_table.c.rsi_s,
                                final_signal_data_count_table.c.bsignal_l,
                                final_signal_data_count_table.c.bsignal_s,
                                final_signal_data_count_table.c.smart_l,
                                final_signal_data_count_table.c.smart_s,
                                final_signal_data_count_table.c.datetime).where(
                                final_signal_data_count_table.c.datetime >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # if interval == 0:
            combined_data['ema'] = combined_data['pink']
            # else:
            #     combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            rsi_state = ''
            sub_rsi_state = ''
            combined_data['rsi'] = ta.rsi(combined_data['close'], 14)
            
            for i, row in combined_data.iterrows():
                if i == 0:
                    if angle != 0:
                        max_deg = angle
                    else:
                        max_deg = 5 if row['pink'] > 1000 else (
                                  8 if row['pink'] > 100 else 10)
                
                if i >= len(combined_data)-1 or i < 170:
                    continue
                
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                if row['rsi'] < 30:
                    rsi_state = 'S'
                elif row['rsi'] > 70:
                    rsi_state = 'L'

                if signal:
                    # if filter == 0:
                    #     signal_state = signal
                    #     rsi_state = ''
                    # elif filter == 1:
                    #     if (('L' in signal and row['new_smart'] < row['close']) or
                    #         ('S' in signal and row['new_smart'] > row['close'])):
                    signal_state = signal
                            # rsi_state = ''

                if len(self.return_dict_data['result']) == 0:
                    if ( (row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state and row['close'] < row['open']) or 
                         (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state and row['close'] > row['open']) ):
                        y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                        x = np.arange(5).reshape(-1, 1)

                        # 선형 회귀로 slope 계산
                        model = LinearRegression().fit(x, y_raw)
                        slope = model.coef_[0]

                        # slope → 각도 변환
                        theta_rad = np.arctan(slope*100)
                        theta_deg = np.degrees(theta_rad)
                        # print(row['middleend'], row['datetime'])
                        if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                            ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            # if not row['sideways']:
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : '',
                                                                    'signal' : signal_state})
                else:
                    if not ((row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state and row['close'] < row['open']) or 
                            (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state and row['close'] > row['open']) ):
                        if self.return_dict_data['result'][-1]['to'] == '':
                            time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            if self.return_dict_data['result'][-1]['from'] > time3:
                                self.return_dict_data['result'][-1]['to'] = time2
                            else:
                                self.return_dict_data['result'][-1]['to'] = time3
                    else:
                        if self.return_dict_data['result'][-1]['to'] != '':
                            y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                            x = np.arange(5).reshape(-1, 1)

                            # 선형 회귀로 slope 계산
                            model = LinearRegression().fit(x, y_raw)
                            slope = model.coef_[0]

                            # slope → 각도 변환
                            theta_rad = np.arctan(slope*100)
                            theta_deg = np.degrees(theta_rad)
                            if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                                ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            # if (('L' in signal_state and (row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1)) or
                            #     ('S' in signal_state and (row['arrangement_4h'] == -1 and row['arrangement_4h'] == -1))):
                                # if not rsi_state:
                                self.return_dict_data['result'].append({'from' : time,
                                                                        'to' : '',
                                                                        'signal' : signal_state})

            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_func4(self, symbol: str, filter: int, interval: int, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=65)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(trend_line_table.c.middleend,
                                trend_line_table.c.datetime2.label("datetime")).where(
                                trend_line_table.c.symbol == symbol,
                                trend_line_table.c.candle_limit == 52,
                                trend_line_table.c.datetime2 >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            if interval == 0:
                combined_data['ema'] = combined_data['pink']
            else:
                combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            
            for i, row in combined_data.iterrows():
                if i == 0:
                    max_deg = 3 if row['pink'] > 1000 else (
                              5 if row['pink'] > 100 else 8)

                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                
                if signal:
                    if filter in [0]:
                        signal_state = signal
                    elif filter in [1, 2]:
                        if (('L' in signal and row['new_smart'] < row['close']) or
                            ('S' in signal and row['new_smart'] > row['close'])):
                            signal_state = signal

                if i >= len(combined_data) or i < 170:
                    continue

                if len(self.return_dict_data['result']) == 0:
                    y_raw = np.log([i for i in combined_data['ema'].iloc[i-2:i+1]])
                    x = np.arange(3).reshape(-1, 1)

                    # 선형 회귀로 slope 계산
                    model = LinearRegression().fit(x, y_raw)
                    slope = model.coef_[0]

                    # slope → 각도 변환
                    theta_rad = np.arctan(slope*100)
                    theta_deg = np.degrees(theta_rad)
                        
                    if (('L' in signal_state and (row['arrangement_2h'] == 1 or row['arrangement_4h'] == 1) and theta_deg > max_deg) or
                        ('S' in signal_state and (row['arrangement_2h'] == -1 or row['arrangement_4h'] == -1) and theta_deg < -max_deg)):
                        if (filter == 2 and 
                            ((row['close'] > row['ema'] * 1.01 and 'L' in signal_state) or
                             (row['close'] < row['ema'] * 0.99 and 'S' in signal_state))):
                            continue
                        if row['sideways'] and filter in [2]:
                            continue
                        self.return_dict_data['result'].append({'from' : time,
                                                                'to' : ''})
                else:
                    y_raw = np.log([i for i in combined_data['ema'].iloc[i-2:i+1]])
                    x = np.arange(3).reshape(-1, 1)

                    # 선형 회귀로 slope 계산
                    model = LinearRegression().fit(x, y_raw)
                    slope = model.coef_[0]

                    # slope → 각도 변환
                    theta_rad = np.arctan(slope*100)
                    theta_deg = np.degrees(theta_rad)

                    if (('L' in signal_state and (row['arrangement_2h'] != 1 or row['arrangement_4h'] != 1)) or
                        ('S' in signal_state and (row['arrangement_2h'] != -1 or row['arrangement_4h'] != -1)) or
                        ('L' in signal_state and theta_deg < max_deg) or ('S' in signal_state and theta_deg > -max_deg)):
                        if self.return_dict_data['result'][-1]['to'] == '':
                            time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            if self.return_dict_data['result'][-1]['from'] > time3:
                                self.return_dict_data['result'][-1]['to'] = time2
                            else:
                                self.return_dict_data['result'][-1]['to'] = time3
                    else:
                        if self.return_dict_data['result'][-1]['to'] != '':
                            if (('L' in signal_state and ((row['arrangement_2h'] == 1 or row['arrangement_4h'] == 1) and theta_deg > max_deg)) or
                                ('S' in signal_state and ((row['arrangement_2h'] == -1 or row['arrangement_4h'] == -1) and theta_deg < -max_deg))):
                                if (filter == 2 and 
                                    ((row['close'] > row['ema'] * 1.01 and 'L' in signal_state) or
                                     (row['close'] < row['ema'] * 0.99 and 'S' in signal_state))):
                                    continue
                                if row['sideways'] and filter in [2]:
                                    continue
                                self.return_dict_data['result'].append({'from' : time,
                                                                        'to' : ''})
                        else:
                            if (filter == 2 and 
                                ((row['close'] > row['ema'] * 1.01 and 'L' in signal_state) or
                                 (row['close'] < row['ema'] * 0.99 and 'S' in signal_state))):
                                if self.return_dict_data['result'][-1]['to'] == '':
                                    time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                                    time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                                    if self.return_dict_data['result'][-1]['from'] > time3:
                                        self.return_dict_data['result'][-1]['to'] = time2
                                    else:
                                        self.return_dict_data['result'][-1]['to'] = time3
                            elif ('L' in signal_state and theta_deg < max_deg) or ('S' in signal_state and theta_deg > -max_deg):
                                if self.return_dict_data['result'][-1]['to'] == '':
                                    time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                                    time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                                    if self.return_dict_data['result'][-1]['from'] > time3:
                                        self.return_dict_data['result'][-1]['to'] = time2
                                    else:
                                        self.return_dict_data['result'][-1]['to'] = time3

            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_renewal(self, symbol: str, filter: int, interval: int, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=65)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(trend_line_table.c.middleend,
                                trend_line_table.c.datetime2.label("datetime")).where(
                                trend_line_table.c.symbol == symbol,
                                trend_line_table.c.candle_limit == 52,
                                trend_line_table.c.datetime2 >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            if interval == 0:
                combined_data['ema'] = combined_data['pink']
            else:
                combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            filter_2 = 0
            max_deg = 2
            
            for i, row in combined_data.iterrows():
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                
                if signal:
                    if filter in [0]:
                        signal_state = signal
                    elif filter in [1, 2]:
                        if (('L' in signal and row['new_smart'] < row['close']) or
                            ('S' in signal and row['new_smart'] > row['close'])):
                            signal_state = signal

                if i >= len(combined_data) or i < 170:
                    continue

                if len(self.return_dict_data['result']) == 0:
                    y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                    x = np.arange(5).reshape(-1, 1)

                    # 선형 회귀로 slope 계산
                    model = LinearRegression().fit(x, y_raw)
                    slope = model.coef_[0]

                    # slope → 각도 변환
                    theta_rad = np.arctan(slope*100)
                    theta_deg = np.degrees(theta_rad)
                        
                    if (('L' in signal_state and (row['arrangement_1h'] == 1 and row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1) and theta_deg > max_deg) or
                        ('S' in signal_state and (row['arrangement_1h'] == -1 and row['arrangement_2h'] == -1 and row['arrangement_4h'] == -1) and theta_deg < -max_deg)):
                        if (filter == 2 and 
                            ((row['close'] > row['ema'] and row['low'] < row['ema'] and 'L' in signal_state) or
                             (row['close'] < row['ema'] and row['high'] > row['ema'] and 'S' in signal_state))):
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : ''})
                            filter_2 += 1
                        elif filter != 2:
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : ''})
                else:
                    y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                    x = np.arange(5).reshape(-1, 1)

                    # 선형 회귀로 slope 계산
                    model = LinearRegression().fit(x, y_raw)
                    slope = model.coef_[0]

                    # slope → 각도 변환
                    theta_rad = np.arctan(slope*100)
                    theta_deg = np.degrees(theta_rad)

                    if (('L' in signal_state and (row['arrangement_1h'] != 1)) or ('S' in signal_state and (row['arrangement_1h'] != -1))):
                        if self.return_dict_data['result'][-1]['to'] == '':
                            time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            if self.return_dict_data['result'][-1]['from'] > time3:
                                self.return_dict_data['result'][-1]['to'] = time2
                            else:
                                self.return_dict_data['result'][-1]['to'] = time3
                    else:
                        if self.return_dict_data['result'][-1]['to'] != '':
                            # Remove Data
                            if (('L' in signal_state and (row['arrangement_1h'] == 1 and row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1) and theta_deg > max_deg) or
                                ('S' in signal_state and (row['arrangement_1h'] == -1 and row['arrangement_2h'] == -1 and row['arrangement_4h'] == -1) and theta_deg < -max_deg)):
                                if (filter == 2 and 
                                    ((row['close'] > row['ema'] and row['low'] < row['ema'] and 'L' in signal_state) or
                                     (row['close'] < row['ema'] and row['high'] > row['ema'] and 'S' in signal_state))):
                                    self.return_dict_data['result'].append({'from' : time,
                                                                            'to' : ''})
                                    filter_2 += 1
                                elif filter != 2:
                                    self.return_dict_data['result'].append({'from' : time,
                                                                            'to' : ''})
                        else:
                            if filter == 2 and filter_2 >= 2:
                                self.return_dict_data['result'][-1]['to'] = time
                                filter_2 = 0
                        # else:
                            # if (filter == 2 and 
                            #     ((row['close'] > row['ema'] * 1.01 and 'L' in signal_state) or
                            #      (row['close'] < row['ema'] * 0.99 and 'S' in signal_state))):
                            #     if self.return_dict_data['result'][-1]['to'] == '':
                            #         time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            #         time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            #         if self.return_dict_data['result'][-1]['from'] > time3:
                            #             self.return_dict_data['result'][-1]['to'] = time2
                            #         else:
                            #             self.return_dict_data['result'][-1]['to'] = time3
                            # elif ('L' in signal_state and theta_deg < max_deg) or ('S' in signal_state and theta_deg > -max_deg):
                            #     if self.return_dict_data['result'][-1]['to'] == '':
                            #         time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            #         time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            #         if self.return_dict_data['result'][-1]['from'] > time3:
                            #             self.return_dict_data['result'][-1]['to'] = time2
                            #         else:
                            #             self.return_dict_data['result'][-1]['to'] = time3
                            # # else:
                            # if self.return_dict_data['result'][-1]['to'] == '':
                            #     time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            #     time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            #     if self.return_dict_data['result'][-1]['from'] > time3:
                            #         self.return_dict_data['result'][-1]['to'] = time2
                            #     else:
                            #         self.return_dict_data['result'][-1]['to'] = time3
                if filter_2 > 0:
                    filter_2 += 1
            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_renewal2(self, symbol: str, filter: int, interval: int, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=65)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(trend_line_table.c.middleend,
                                trend_line_table.c.datetime2.label("datetime")).where(
                                trend_line_table.c.symbol == symbol,
                                trend_line_table.c.candle_limit == 52,
                                trend_line_table.c.datetime2 >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            if interval == 0:
                combined_data['ema'] = combined_data['pink']
            else:
                combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            filter_2 = 0

            signal1_state, signal2_state, signal4_state = 0, 0, 0
            
            for i, row in combined_data.iterrows():
                if i == 0:
                    max_deg = 3 if row['pink'] > 1000 else (
                              5 if row['pink'] > 100 else 8)

                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=8)).timetuple())
                
                
                if signal:
                    if filter in [0]:
                        signal_state = signal
                    elif filter in [1, 2]:
                        if (('L' in signal and row['new_smart'] < row['close']) or
                            ('S' in signal and row['new_smart'] > row['close'])):
                            signal_state = signal

                if i >= len(combined_data) or i < 170:
                    continue

                if (('L' in signal_state and # signal1_state == 1 and (signal2_state == -1 or signal4_state != 1) and 
                        (row['arrangement_1h'] == 1 and (row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1))) or
                    ('S' in signal_state and # signal1_state == -1 and (signal2_state == 1 or signal4_state != -1) and  
                        (row['arrangement_1h'] == -1 and (row['arrangement_2h'] == -1 and row['arrangement_4h'] == -1)))):
                    if not self.return_dict_data['result'] or self.return_dict_data['result'][-1]['to'] != '':
                        self.return_dict_data['result'].append({'from' : time,
                                                                'to' : ''})
                else:
                    # time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                    # time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                    # if self.return_dict_data['result'][-1]['from'] > time3:
                    #     self.return_dict_data['result'][-1]['to'] = time2
                    # else:
                    if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                        self.return_dict_data['result'][-1]['to'] = time

                if row['arrangement_1h']:
                    signal1_state= row['arrangement_1h']

                if row['arrangement_2h']:
                    signal2_state = row['arrangement_2h']

                signal4_state = row['arrangement_4h']

        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_renewal3(self, symbol: str, filter: int, interval: int, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=65)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(trend_line_table.c.middleend,
                                trend_line_table.c.datetime2.label("datetime")).where(
                                trend_line_table.c.symbol == symbol,
                                trend_line_table.c.candle_limit == 52,
                                trend_line_table.c.datetime2 >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            if interval == 0:
                combined_data['ema'] = combined_data['pink']
            else:
                combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            filter_2 = 0
            max_deg = 0
            
            for i, row in combined_data.iterrows():
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                
                if signal:
                    if filter in [0]:
                        signal_state = signal
                    elif filter in [1, 2]:
                        if (('L' in signal and row['new_smart'] < row['close']) or
                            ('S' in signal and row['new_smart'] > row['close'])):
                            signal_state = signal
                            continue

                if i >= len(combined_data) or i < 170:
                    continue

                if len(self.return_dict_data['result']) == 0:
                    y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                    x = np.arange(5).reshape(-1, 1)

                    # 선형 회귀로 slope 계산
                    model = LinearRegression().fit(x, y_raw)
                    slope = model.coef_[0]

                    # slope → 각도 변환
                    theta_rad = np.arctan(slope*100)
                    theta_deg = np.degrees(theta_rad)
                        
                    if (('L' in signal_state and (row['arrangement_2h'] == 1 or row['arrangement_4h'] == 1) and theta_deg > max_deg) or
                        ('S' in signal_state and (row['arrangement_2h'] == -1 or row['arrangement_4h'] == -1) and theta_deg < -max_deg)):
                        if (filter == 2 and 
                            ((row['close'] > row['ema'] and row['low'] < row['ema'] and 'L' in signal_state) or
                             (row['close'] < row['ema'] and row['high'] > row['ema'] and 'S' in signal_state))):
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : ''})
                            filter_2 += 1
                        elif filter != 2:
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : ''})
                else:
                    y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                    x = np.arange(5).reshape(-1, 1)

                    # 선형 회귀로 slope 계산
                    model = LinearRegression().fit(x, y_raw)
                    slope = model.coef_[0]

                    # slope → 각도 변환
                    theta_rad = np.arctan(slope*100)
                    theta_deg = np.degrees(theta_rad)

                    if (('L' in signal_state and (row['arrangement_1h'] != 1)) or ('S' in signal_state and (row['arrangement_1h'] != -1))):
                        if self.return_dict_data['result'][-1]['to'] == '':
                            time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            if self.return_dict_data['result'][-1]['from'] > time3:
                                self.return_dict_data['result'][-1]['to'] = time2
                            else:
                                self.return_dict_data['result'][-1]['to'] = time3
                    else:
                        if self.return_dict_data['result'][-1]['to'] != '':
                            # Remove Data
                            if (('L' in signal_state and (row['arrangement_2h'] == 1 or row['arrangement_4h'] == 1) and theta_deg > max_deg) or
                                ('S' in signal_state and (row['arrangement_2h'] == -1 or row['arrangement_4h'] == -1) and theta_deg < -max_deg)):
                                if (filter == 2 and 
                                    ((row['close'] > row['ema'] and row['low'] < row['ema'] and 'L' in signal_state) or
                                     (row['close'] < row['ema'] and row['high'] > row['ema'] and 'S' in signal_state))):
                                    self.return_dict_data['result'].append({'from' : time,
                                                                            'to' : ''})
                                    filter_2 += 1
                                elif filter != 2:
                                    self.return_dict_data['result'].append({'from' : time,
                                                                            'to' : ''})
                        else:
                            if filter == 2 and filter_2 >= 2:
                                self.return_dict_data['result'][-1]['to'] = time
                                filter_2 = 0
                        # else:
                            # if (filter == 2 and 
                            #     ((row['close'] > row['ema'] * 1.01 and 'L' in signal_state) or
                            #      (row['close'] < row['ema'] * 0.99 and 'S' in signal_state))):
                            #     if self.return_dict_data['result'][-1]['to'] == '':
                            #         time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            #         time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            #         if self.return_dict_data['result'][-1]['from'] > time3:
                            #             self.return_dict_data['result'][-1]['to'] = time2
                            #         else:
                            #             self.return_dict_data['result'][-1]['to'] = time3
                            # elif ('L' in signal_state and theta_deg < max_deg) or ('S' in signal_state and theta_deg > -max_deg):
                            #     if self.return_dict_data['result'][-1]['to'] == '':
                            #         time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            #         time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            #         if self.return_dict_data['result'][-1]['from'] > time3:
                            #             self.return_dict_data['result'][-1]['to'] = time2
                            #         else:
                            #             self.return_dict_data['result'][-1]['to'] = time3
                            # # else:
                            # if self.return_dict_data['result'][-1]['to'] == '':
                            #     time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            #     time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            #     if self.return_dict_data['result'][-1]['from'] > time3:
                            #         self.return_dict_data['result'][-1]['to'] = time2
                            #     else:
                            #         self.return_dict_data['result'][-1]['to'] = time3
                if filter_2 > 0:
                    filter_2 += 1
            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_renewal4(self, symbol: str, filter: int, interval: int, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=65)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(trend_line_table.c.middleend,
                                trend_line_table.c.datetime2.label("datetime")).where(
                                trend_line_table.c.symbol == symbol,
                                trend_line_table.c.candle_limit == 52,
                                trend_line_table.c.datetime2 >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            if interval == 0:
                combined_data['ema'] = combined_data['pink']
            else:
                combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            filter_2 = 0
            max_deg = 0
            
            for i, row in combined_data.iterrows():
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                
                if signal:
                    if filter in [0]:
                        signal_state = signal
                    elif filter in [1, 2]:
                        if (('L' in signal and row['new_smart'] < row['close']) or
                            ('S' in signal and row['new_smart'] > row['close'])):
                            signal_state = signal
                            continue

                if i >= len(combined_data) or i < 170:
                    continue

                if len(self.return_dict_data['result']) == 0:
                    y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                    x = np.arange(5).reshape(-1, 1)

                    # 선형 회귀로 slope 계산
                    model = LinearRegression().fit(x, y_raw)
                    slope = model.coef_[0]

                    # slope → 각도 변환
                    theta_rad = np.arctan(slope*100)
                    theta_deg = np.degrees(theta_rad)
                        
                    if (('L' in signal_state and (row['arrangement_2h'] == 1 or row['arrangement_4h'] == 1) and theta_deg > max_deg) or
                        ('S' in signal_state and (row['arrangement_2h'] == -1 or row['arrangement_4h'] == -1) and theta_deg < -max_deg)):
                        if (filter == 2 and 
                            ((row['close'] > row['ema'] and row['low'] < row['ema'] and 'L' in signal_state) or
                             (row['close'] < row['ema'] and row['high'] > row['ema'] and 'S' in signal_state))):
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : ''})
                            filter_2 += 1
                        elif filter != 2:
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : ''})
                else:
                    y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                    x = np.arange(5).reshape(-1, 1)

                    # 선형 회귀로 slope 계산
                    model = LinearRegression().fit(x, y_raw)
                    slope = model.coef_[0]

                    # slope → 각도 변환
                    theta_rad = np.arctan(slope*100)
                    theta_deg = np.degrees(theta_rad)

                    if (('L' in signal_state and (row['arrangement_4h'] != 1)) or ('S' in signal_state and (row['arrangement_4h'] != -1))):
                        if self.return_dict_data['result'][-1]['to'] == '':
                            time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            if self.return_dict_data['result'][-1]['from'] > time3:
                                self.return_dict_data['result'][-1]['to'] = time2
                            else:
                                self.return_dict_data['result'][-1]['to'] = time3
                    else:
                        if self.return_dict_data['result'][-1]['to'] != '':
                            # Remove Data
                            if (('L' in signal_state and (row['arrangement_2h'] == 1 or row['arrangement_4h'] == 1) and theta_deg > max_deg) or
                                ('S' in signal_state and (row['arrangement_2h'] == -1 or row['arrangement_4h'] == -1) and theta_deg < -max_deg)):
                                if (filter == 2 and 
                                    ((row['close'] > row['ema'] and row['low'] < row['ema'] and 'L' in signal_state) or
                                     (row['close'] < row['ema'] and row['high'] > row['ema'] and 'S' in signal_state))):
                                    self.return_dict_data['result'].append({'from' : time,
                                                                            'to' : ''})
                                    filter_2 += 1
                                elif filter != 2:
                                    self.return_dict_data['result'].append({'from' : time,
                                                                            'to' : ''})
                        else:
                            if filter == 2 and filter_2 >= 2:
                                self.return_dict_data['result'][-1]['to'] = time
                                filter_2 = 0
                        # else:
                            # if (filter == 2 and 
                            #     ((row['close'] > row['ema'] * 1.01 and 'L' in signal_state) or
                            #      (row['close'] < row['ema'] * 0.99 and 'S' in signal_state))):
                            #     if self.return_dict_data['result'][-1]['to'] == '':
                            #         time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            #         time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            #         if self.return_dict_data['result'][-1]['from'] > time3:
                            #             self.return_dict_data['result'][-1]['to'] = time2
                            #         else:
                            #             self.return_dict_data['result'][-1]['to'] = time3
                            # elif ('L' in signal_state and theta_deg < max_deg) or ('S' in signal_state and theta_deg > -max_deg):
                            #     if self.return_dict_data['result'][-1]['to'] == '':
                            #         time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            #         time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            #         if self.return_dict_data['result'][-1]['from'] > time3:
                            #             self.return_dict_data['result'][-1]['to'] = time2
                            #         else:
                            #             self.return_dict_data['result'][-1]['to'] = time3
                            # # else:
                            # if self.return_dict_data['result'][-1]['to'] == '':
                            #     time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            #     time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            #     if self.return_dict_data['result'][-1]['from'] > time3:
                            #         self.return_dict_data['result'][-1]['to'] = time2
                            #     else:
                            #         self.return_dict_data['result'][-1]['to'] = time3
                if filter_2 > 0:
                    filter_2 += 1
            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent7_func(self, symbol: str, filter: int, sfilter: int, nfilter: int, up_percent: float, 
                                down_percent: float, utfilter: int, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=65)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.upper, # close
                               b_ticker_price_table.c.lower, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query6 = select(smart_chart_table.c.x_atrt,
                                smart_chart_table.c.datetime).where(
                                smart_chart_table.c.symbol == symbol,
                                smart_chart_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query5 = select(long_short_rate_table.c.open_interest,
                                long_short_rate_table.c.long_account,
                                long_short_rate_table.c.short_account,
                                long_short_rate_table.c.datetime).where(
                                long_short_rate_table.c.symbol == symbol,
                                long_short_rate_table.c.datetime >= start_now)
                query_data5 = read_sql(query5, session.bind)

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            signal_state = ''
            filter_2 = 0
            max_deg = 0
            ROC_LEN = 7
            THR_PCT = 0.03

            combined_data["roc"] = (
                (combined_data["close"] - combined_data["close"].shift(ROC_LEN))
                / combined_data["close"].shift(ROC_LEN)
            ) * 100.0

            # =========================
            # Zone 판정
            #  1  = BUY (초록)
            # -1  = SELL (빨강)
            #  0  = NEUTRAL (회색)
            # =========================
            combined_data["zone"] = np.where(
                combined_data["roc"] > THR_PCT, 1,
                np.where(combined_data["roc"] < -THR_PCT, -1, 0)
            )

            combined_data["zone"] = np.where(
                combined_data["roc"] > THR_PCT, 1,
                np.where(combined_data["roc"] < -THR_PCT, -1, 0)
            )

            oi_state = ['', '', '']
            order_list = list()
            if not nfilter:
                upline = 1
                downline = 1
            else:
                upline = 1 + (up_percent/100)
                downline = 1 - (down_percent/100)
            
            append_check = 0
            
            for i, row in combined_data.iterrows():
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())

                if utfilter:
                    ut_check = True if row['x_atrt'] < row['close'] and 'L' in signal_state else (
                               True if row['x_atrt'] > row['close'] and 'S' in signal_state else False)
                else:
                    ut_check = True

                if filter == 1:
                    check_true = True if ((row['high'] >= row['pink'] >= row['low'] or 
                                           row['high'] <= row['pink'] <= row['low']) and ut_check) else False
                elif filter == 2:
                    check_true = True if ((row['close'] > row['pink']*upline and 
                                           row['open'] > row['pink']*upline and 
                                           row['pink']*upline > row['low'] and
                                           ut_check and 'L' in signal_state) or
                                          (row['close'] < row['pink']*downline and 
                                           row['open'] < row['pink']*downline and 
                                           row['pink']*downline < row['high'] and 
                                           ut_check and 'S' in signal_state)) else False
                elif filter == 3:
                    check_true = True if ((row['close'] > row['open'] > row['pink']*upline > row['low'] and 
                                           ut_check and 'L' in signal_state) or
                                          (row['close'] < row['open'] < row['pink']*downline < row['high'] and 
                                           ut_check and 'S' in signal_state)) else False
                elif filter == 4:
                    check_true = True if ((row['close'] > row['pink']*upline and 
                                           row['open'] > row['pink']*upline and 
                                           row['pink']*upline > row['low'] and
                                           row['arrangement_2h'] == row['arrangement_4h'] == 1 and
                                           ut_check and 'L' in signal_state) or
                                          (row['close'] < row['pink']*downline and 
                                           row['open'] < row['pink']*downline and 
                                           row['pink']*downline < row['high'] and 
                                           row['arrangement_2h'] == row['arrangement_4h'] == -1 and 
                                           ut_check and 'S' in signal_state)) else False
                elif filter == 5:
                    check_true = True if ((row['close'] > row['open'] > row['pink']*upline > row['low'] and 
                                           row['arrangement_4h'] == 1 and
                                           ut_check and 'L' in signal_state) or
                                          (row['close'] < row['open'] < row['pink']*downline < row['high'] and
                                          row['arrangement_4h'] == -1 and 
                                           ut_check and 'S' in signal_state)) else False
                elif filter == 6:
                    check_true = True if ((row['open'] <= row['pink']*upline <= row['close'] or 
                                           row['close'] <= row['pink']*upline <= row['open']) and
                                           ((row['zone'] == 1 and ut_check and 'L' in signal_state) or 
                                            (row['zone'] == -1 and ut_check and 'S' in signal_state))) else False
                elif filter == 7:
                    check_true = True if ((row['close'] > row['pink']*upline and 
                                           row['open'] <= row['pink']*upline and 
                                           row['pink']*upline <= row['close'] and 
                                           ut_check and row['zone'] == 1 and 'L' in signal_state) or
                                          (row['close'] < row['pink']*downline and 
                                           row['close'] <= row['pink']*downline and 
                                           row['pink']*downline <= row['open'] and 
                                           ut_check and row['zone'] == -1 and 'S' in signal_state)) else False
                elif filter == 8:
                    if oi_state[0]:
                        check_true = True if ((oi_state[0] < row['open_interest'] and 
                                               oi_state[1] < row['long_account'] and
                                               row['arrangement_1h'] == row['arrangement_2h'] == row['arrangement_4h'] == 1 and
                                               ut_check and oi_state[3] and 'L' in signal_state) or
                                              (oi_state[0] < row['open_interest'] and 
                                               oi_state[2] < row['short_account'] and
                                               row['arrangement_1h'] == row['arrangement_2h'] == row['arrangement_4h'] == -1 and
                                               ut_check and not oi_state[3] and 'S' in signal_state)) else False
                    else:
                        check_true = False    
                elif filter == 9:
                    if nfilter:
                        check_true = True if ((row['pink']*upline > row['close'] > row['pink'] and 
                                               ut_check and 'L' in signal_state) or
                                              (row['pink']*downline < row['close'] < row['pink'] and 
                                               ut_check and 'S' in signal_state)) else False
                    else:
                        check_true = False
                elif filter == 10:
                    if nfilter:
                        check_true = True if ((row['pink']*upline > row['close'] > row['pink'] > row['low'] and 
                                               ut_check and 'L' in signal_state) or
                                              (row['pink']*downline < row['close'] < row['pink'] < row['high'] and 
                                               ut_check and 'S' in signal_state)) else False
                    else:
                        check_true = False    
                elif filter == 11:
                    if nfilter:
                        check_true = True if ((row['pink']*upline > row['close'] >= row['low'] > row['pink'] and 
                                               ut_check and 'L' in signal_state) or
                                              (row['pink']*downline < row['close'] <= row['high'] < row['pink'] and 
                                               ut_check and 'S' in signal_state)) else False
                    else:
                        check_true = False    
                else:
                    check_true = False

                minus_count = 0

                for num, order in enumerate(deepcopy(order_list)):
                    if 'L' in order[0] and row['high'] >= order[1]:
                        order_list.pop(num-minus_count)
                        minus_count += 1
                        self.return_dict_data['win_count'] += 1
                    elif 'S' in order[0] and row['low'] <= order[1]:
                        order_list.pop(num-minus_count)
                        minus_count += 1
                        self.return_dict_data['win_count'] += 1
                    elif signal:
                        order_list.pop(num-minus_count)
                        minus_count += 1
                        self.return_dict_data['loss_count'] += 1

                if signal:
                    if sfilter in [0]:
                        signal_state = signal
                        continue
                    else:
                        if (('L' in signal and row['new_smart'] < row['close']) or
                            ('S' in signal and row['new_smart'] > row['close'])):
                            signal_state = signal
                            continue
                
                if i >= len(combined_data) or i < 170:
                    continue

                if len(self.return_dict_data['result']) == 0:
                    if check_true:
                        self.return_dict_data['result'].append({'from' : time,
                                                                'to' : ''})
                        self.return_dict_data['profit'] = row['close'] * 1.01 if 'L' in signal_state else row['close'] * 0.99
                        if 'L' in signal_state:
                            list_1 = [row['close'] * 1.01, row['close'] *0.99]
                            list_2 = [row['close'] * 1.02, row['close'] *0.98]
                        else:
                            list_1 = [row['close'] * 0.99, row['close'] *1.01]
                            list_2 = [row['close'] * 0.98, row['close'] *1.02]
                        append_check = 1
                        order_list.append((signal_state, list_1[0]))
                else:
                    if not check_true:
                        if self.return_dict_data['result'][-1]['to'] == '':
                            time2 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=10)).timetuple())
                            time3 = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=11)).timetuple())
                            if self.return_dict_data['result'][-1]['from'] > time3:
                                self.return_dict_data['result'][-1]['to'] = time2
                            else:
                                self.return_dict_data['result'][-1]['to'] = time3
                    else:
                        if self.return_dict_data['result'][-1]['to'] != '':
                            self.return_dict_data['result'].append({'from' : time,
                                                                    'to' : ''})
                            self.return_dict_data['profit'] = row['close'] * 1.01 if 'L' in signal_state else row['close'] * 0.99
                            if 'L' in signal_state:
                                list_1 = [row['close'] * 1.01, row['close'] *0.99]
                                list_2 = [row['close'] * 1.02, row['close'] *0.98]
                            else:
                                list_1 = [row['close'] * 0.99, row['close'] *1.01]
                                list_2 = [row['close'] * 0.98, row['close'] *1.02]
                            append_check = 1
                            order_list.append((signal_state, list_1[0]))

                oi_state = [row['open_interest'], row['long_account'], row['short_account'], row['close'] > row['open']]

                if append_check:
                    self.return_dict_data['profit1'].append(dict(value=list_1[0], time=time))
                    self.return_dict_data['profit2'].append(dict(value=list_2[0], time=time))
                    self.return_dict_data['loss1'].append(dict(value=list_1[1], time=time))
                    self.return_dict_data['loss2'].append(dict(value=list_2[1], time=time))

            if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['to'] == '':
                self.return_dict_data['result'][-1]['to'] = time
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_test(self, symbol: str, filter: int, interval: int, limit: int) -> None:
        try:
            if symbol in ['BTC', 'BTCUSDT']:
                if filter == 1:
                    self.return_dict_data['result'] = [{'from':'2025111300','to':'2025111311'},
                                                       {'from':'2025111400','to':'2025111508'},
                                                       {'from':'2025111400','to':'2025111508'},
                                                       {'from':'2025111621','to':'2025111706'},
                                                       {'from':'2025111723','to':'2025111815'},
                                                        {'from':'2025111916','to':'2025112004'},
                                                        {'from':'2025112100','to':'2025112120'},
                                                        {'from':'2025112502','to':'2025112507'},
                                                        {'from':'2025112702','to':'2025112803'},
                                                        {'from':'2025120109','to':'2025120201'},
                                                        {'from':'2025120301','to':'2025120321'},
                                                        {'from':'2025120521','to':'2025120607'},
                                                        {'from':'2025120808','to':'2025120819'},
                                                        {'from':'2025121000','to':'2025121003'},
                                                        {'from':'2025121110','to':'2025121201'}

                ]
                else:
                    self.return_dict_data['result'] = [{'from':'2025111408','to':'2025111409'},
                                                        {'from':'2025111501','to':'2025111502'},
                                                        {'from':'2025111512','to':'2025111513'},
                                                        {'from':'2025111704','to':'2025111705'},
                                                        {'from':'2025111801','to':'2025111802'},
                                                        {'from':'2025111923','to':'2025112000'},
                                                        {'from':'2025112107','to':'2025112108'},
                                                        {'from':'2025112316','to':'2025112317'},
                                                        {'from':'2025112722','to':'2025112723'},
                                                        {'from':'2025120123','to':'2025120200'},
                                                        {'from':'2025120323','to':'2025120400'},
                                                        {'from':'2025120600','to':'2025120601'},
                                                        {'from':'2025120808','to':'2025120809'}
                                                            
                ]
            elif symbol in ['ETH', 'ETHUSDT']:
                if filter == 1:
                    self.return_dict_data['result'] = [{'from':'2025111323','to':'2025111508'},
                                                        {'from':'2025111621','to':'2025111706'},
                                                        {'from':'2025111801','to':'2025111815'},
                                                        {'from':'2025111923','to':'2025112004'},
                                                        {'from':'2025112100','to':'2025112122'},
                                                        {'from':'2025112409','to':'2025112506'},
                                                        {'from':'2025112623','to':'2025112720'},
                                                        {'from':'2025120109','to':'2025120204'},
                                                        {'from':'2025120301','to':'2025120415'},
                                                        {'from':'2025120600','to':'2025120617'},
                                                        {'from':'2025121000','to':'2025121105'}

                ]
                else:
                    self.return_dict_data['result'] = [{'from':'2025111408','to':'2025111409'},
                                                        {'from':'2025112023','to':'2025112100'},
                                                        {'from':'2025112107','to':'2025112108'},
                                                        {'from':'2025112419','to':'2025112420'},
                                                        {'from':'2025112700','to':'2025112701'},
                                                        {'from':'2025120118','to':'2025120119'},
                                                        {'from':'2025120323','to':'2025120400'},
                                                        {'from':'2025121020','to':'2025121021'}

                ]

            elif symbol in ['XRP', 'XRPUSDT']:
                if filter == 1:
                    self.return_dict_data['result'] = [{'from':'2025111402','to':'2025111421'},
                                                            {'from':'2025111722','to':'2025111812'},
                                                            {'from':'2025112014','to':'2025112121'},
                                                            {'from':'2025112701','to':'2025112711'},
                                                            {'from':'2025120109','to':'2025120201'},
                                                            {'from':'2025120301','to':'2025120411'},
                                                            {'from':'2025121110','to':'2025121123'}
                ]
                else:
                    self.return_dict_data['result'] = [{'from':'2025111501','to':'2025111502'},
                                                            {'from':'2025111512','to':'2025111513'},
                                                            {'from':'2025111602','to':'2025111603'},
                                                            {'from':'2025111621','to':'2025111622'},
                                                            {'from':'2025111802','to':'2025111803'},
                                                            {'from':'2025111916','to':'2025111917'},
                                                            {'from':'2025112023','to':'2025112100'},
                                                            {'from':'2025112202','to':'2025112203'},
                                                            {'from':'2025112409','to':'2025112410'},
                                                            {'from':'2025112423','to':'2025112500'},
                                                            {'from':'2025120108','to':'2025120109'},
                                                            {'from':'2025120309','to':'2025120310'},
                                                            {'from':'2025120323','to':'2025120400'},
                                                            {'from':'2025120500','to':'2025120501'},
                                                            {'from':'2025120600','to':'2025120601'},
                                                            {'from':'2025120810','to':'2025120811'},
                                                            {'from':'2025121105','to':'2025121106'}
                ]
            elif symbol in ['SOL', 'SOLUSDT']:
                if filter == 1:
                    self.return_dict_data['result'] = [{'from':'2025111401','to':'2025111422'},
                                                        {'from':'2025111623','to':'2025111708'},
                                                        {'from':'2025111918','to':'2025112004'},
                                                        {'from':'2025112108','to':'2025112121'},
                                                        {'from':'2025112600','to':'2025112616'},
                                                        {'from':'2025120107','to':'2025120204'},
                                                        {'from':'2025120301','to':'2025120320'},
                                                        {'from':'2025120515','to':'2025120618'},
                                                        {'from':'2025121109','to':'2025121123'},
                                                        {'from':'2025121210','to':'2025121221'}

                ]
                else:
                    self.return_dict_data['result'] = [{'from':'2025111411','to':'2025111412'},
                                                        {'from':'2025111501','to':'2025111502'},
                                                        {'from':'2025111602','to':'2025111603'},
                                                        {'from':'2025111623','to':'2025111700'},
                                                        {'from':'2025112107','to':'2025112108'},
                                                        {'from':'2025112203','to':'2025112204'},
                                                        {'from':'2025112316','to':'2025112317'},
                                                        {'from':'2025112602','to':'2025112603'},
                                                        {'from':'2025120309','to':'2025120310'},
                                                        {'from':'2025120323','to':'2025120400'},
                                                        {'from':'2025120516','to':'2025120517'},
                                                        {'from':'2025120600','to':'2025120601'},
                                                        {'from':'2025120712','to':'2025120713'}
                                                            
                ]
            for num, row in enumerate(self.return_dict_data['result']):
                check = 0
                for k, v in row.items():
                    if check == 0:
                        from_time = mktime((datetime.strptime(row['from'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                        self.return_dict_data['result'][num]['from'] = from_time
                        check += 1
                    else:
                        to_time = mktime((datetime.strptime(row['to'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                        self.return_dict_data['result'][num]['to'] = to_time
                    
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_profit(self, symbol: str, profit: float, loss: float, filter: int, rsi: int, preimum: int,
                                 smart: int, angle: float, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(final_signal_data_count_table.c.rsi_l,
                                final_signal_data_count_table.c.rsi_s,
                                final_signal_data_count_table.c.bsignal_l,
                                final_signal_data_count_table.c.bsignal_s,
                                final_signal_data_count_table.c.smart_l,
                                final_signal_data_count_table.c.smart_s,
                                final_signal_data_count_table.c.datetime).where(
                                final_signal_data_count_table.c.datetime >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # if interval == 0:
            combined_data['ema'] = combined_data['pink']
            # else:
            #     combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            sig_state = ''
            
            for i, row in combined_data.iterrows():
                if i == 0:
                    if angle != 0:
                        max_deg = angle
                    else:
                        max_deg = 5 if row['pink'] > 1000 else (
                                  8 if row['pink'] > 100 else 10)

                if i >= len(combined_data)-1 or i < 170:
                    continue
                
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                
                if signal:
                    signal_state = signal

                if len(self.return_dict_data['result']) == 0:
                    if ( (row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state) or 
                         (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state) ):
                        y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                        x = np.arange(5).reshape(-1, 1)

                        # 선형 회귀로 slope 계산
                        model = LinearRegression().fit(x, y_raw)
                        slope = model.coef_[0]

                        # slope → 각도 변환
                        theta_rad = np.arctan(slope*100)
                        theta_deg = np.degrees(theta_rad)
                        # print(row['middleend'], row['datetime'])
                        if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                            ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            profit_rate = 1+(profit/100) if 'L' in signal_state else 1-(profit/100)
                            loss_rate = 1-(loss/100) if 'L' in signal_state else 1+(loss/100)
                            self.return_dict_data['result'].append({'profit_price' : row['close'] * profit_rate,
                                                                    'loss_price' : row['close'] * loss_rate,
                                                                    'time' : time})
                            sig_state = 'T'
                else:
                    if not ((row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state) or 
                            (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state) ):
                        if sig_state == 'T':
                            sig_state = 'F'
                    else:
                        if sig_state == 'F':
                            y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                            x = np.arange(5).reshape(-1, 1)

                            # 선형 회귀로 slope 계산
                            model = LinearRegression().fit(x, y_raw)
                            slope = model.coef_[0]

                            # slope → 각도 변환
                            theta_rad = np.arctan(slope*100)
                            theta_deg = np.degrees(theta_rad)
                            if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                                ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            # if (('L' in signal_state and (row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1)) or
                            #     ('S' in signal_state and (row['arrangement_4h'] == -1 and row['arrangement_4h'] == -1))):
                                # if not rsi_state:
                                profit_rate = 1+(profit/100) if 'L' in signal_state else 1-(profit/100)
                                loss_rate = 1-(loss/100) if 'L' in signal_state else 1+(loss/100)
                                self.return_dict_data['result'].append({'profit_price' : row['close'] * profit_rate,
                                                                        'loss_price' : row['close'] * loss_rate,
                                                                        'time' : time})
                                sig_state = 'T'

                if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['time'] != time:
                    profit_price = self.return_dict_data['result'][-1]['profit_price']
                    loss_price = self.return_dict_data['result'][-1]['loss_price']
                    self.return_dict_data['result'].append({'profit_price' : profit_price, 
                                                            'loss_price' : loss_price,
                                                            'time' : time})
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_profit2(self, symbol: str, profit: float, loss: float, filter: int, rsi: int, preimum: int,
                                  smart: int, angle: float, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(final_signal_data_count_table.c.rsi_l,
                                final_signal_data_count_table.c.rsi_s,
                                final_signal_data_count_table.c.bsignal_l,
                                final_signal_data_count_table.c.bsignal_s,
                                final_signal_data_count_table.c.smart_l,
                                final_signal_data_count_table.c.smart_s,
                                final_signal_data_count_table.c.datetime).where(
                                final_signal_data_count_table.c.datetime >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # if interval == 0:
            combined_data['ema'] = combined_data['pink']
            # else:
            #     combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            sig_state = ''
            
            for i, row in combined_data.iterrows():
                if i == 0:
                    if angle != 0:
                        max_deg = angle
                    else:
                        max_deg = 5 if row['pink'] > 1000 else (
                                  8 if row['pink'] > 100 else 10)

                if i >= len(combined_data)-1 or i < 170:
                    continue
                
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                
                if signal:
                    signal_state = signal

                if len(self.return_dict_data['result']) == 0:
                    if ( (row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state and row['close'] < row['open']) or 
                         (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state and row['close'] > row['open']) ):
                        y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                        x = np.arange(5).reshape(-1, 1)

                        # 선형 회귀로 slope 계산
                        model = LinearRegression().fit(x, y_raw)
                        slope = model.coef_[0]

                        # slope → 각도 변환
                        theta_rad = np.arctan(slope*100)
                        theta_deg = np.degrees(theta_rad)
                        # print(row['middleend'], row['datetime'])
                        if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                            ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            profit_rate = 1+(profit/100) if 'L' in signal_state else 1-(profit/100)
                            loss_rate = 1-(loss/100) if 'L' in signal_state else 1+(loss/100)
                            self.return_dict_data['result'].append({'profit_price' : row['close'] * profit_rate,
                                                                    'loss_price' : row['close'] * loss_rate,
                                                                    'time' : time})
                            sig_state = 'T'
                else:
                    if not ((row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state and row['close'] < row['open']) or 
                            (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state and row['close'] > row['open']) ):
                        if sig_state == 'T':
                            sig_state = 'F'
                    else:
                        if sig_state == 'F':
                            y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                            x = np.arange(5).reshape(-1, 1)

                            # 선형 회귀로 slope 계산
                            model = LinearRegression().fit(x, y_raw)
                            slope = model.coef_[0]

                            # slope → 각도 변환
                            theta_rad = np.arctan(slope*100)
                            theta_deg = np.degrees(theta_rad)
                            if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                                ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            # if (('L' in signal_state and (row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1)) or
                            #     ('S' in signal_state and (row['arrangement_4h'] == -1 and row['arrangement_4h'] == -1))):
                                # if not rsi_state:
                                profit_rate = 1+(profit/100) if 'L' in signal_state else 1-(profit/100)
                                loss_rate = 1-(loss/100) if 'L' in signal_state else 1+(loss/100)
                                self.return_dict_data['result'].append({'profit_price' : row['close'] * profit_rate,
                                                                        'loss_price' : row['close'] * loss_rate,
                                                                        'time' : time})
                                sig_state = 'T'

                if self.return_dict_data['result'] and self.return_dict_data['result'][-1]['time'] != time:
                    profit_price = self.return_dict_data['result'][-1]['profit_price']
                    loss_price = self.return_dict_data['result'][-1]['loss_price']
                    self.return_dict_data['result'].append({'profit_price' : profit_price, 
                                                            'loss_price' : loss_price,
                                                            'time' : time})
            
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Angle Line
    async def transparent_statistics(self, symbol: str, profit: float, loss: float, filter: int, rsi: int, preimum: int,
                                     smart: int, angle: float, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(final_signal_data_count_table.c.rsi_l,
                                final_signal_data_count_table.c.rsi_s,
                                final_signal_data_count_table.c.bsignal_l,
                                final_signal_data_count_table.c.bsignal_s,
                                final_signal_data_count_table.c.smart_l,
                                final_signal_data_count_table.c.smart_s,
                                final_signal_data_count_table.c.datetime).where(
                                final_signal_data_count_table.c.datetime >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # if interval == 0:
            combined_data['ema'] = combined_data['pink']
            # else:
            #     combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            sig_state = ''
            
            entry_state = ''
            entry_price = ''
            self.return_dict_data['result'] = dict(trade_log=list(), profit_count=0, loss_count=0,
                                                   win_rate=0, roi=0)
            
            for i, row in combined_data.iterrows():
                if i == 0:
                    if angle != 0:
                        max_deg = angle
                    else:
                        max_deg = 5 if row['pink'] > 1000 else (
                                  8 if row['pink'] > 100 else 10)

                if i >= len(combined_data)-1 or i < 170:
                    continue
                
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                
                if entry_price:
                    if entry_state == 'L':
                        if row['high'] > profit_price:
                            self.return_dict_data['result']['profit_count'] += 1
                            entry_price = ''
                            self.return_dict_data['result']['trade_log'].append(dict(time=time, result='profit'))
                            self.return_dict_data['result']['roi'] += 1
                        elif loss and row['low'] < loss_price:
                            self.return_dict_data['result']['loss_count'] += 1
                            entry_price = ''
                            self.return_dict_data['result']['trade_log'].append(dict(time=time, result='loss'))
                            self.return_dict_data['result']['roi'] -= (row['open']-entry_price)/entry_price*100
                    elif entry_state == 'S':
                        if row['low'] < profit_price:
                            self.return_dict_data['result']['profit_count'] += 1
                            entry_price = ''
                            self.return_dict_data['result']['trade_log'].append(dict(time=time, result='profit'))
                            self.return_dict_data['result']['roi'] += 1
                        elif loss and row['high'] > loss_price:
                            self.return_dict_data['result']['loss_count'] += 1
                            entry_price = ''
                            self.return_dict_data['result']['trade_log'].append(dict(time=time, result='loss'))
                            self.return_dict_data['result']['roi'] -= (row['open']-entry_price)/entry_price*100
                if signal:
                    if entry_price:
                        self.return_dict_data['result']['loss_count'] += 1
                        self.return_dict_data['result']['trade_log'].append(dict(time=time, result='loss'))
                        self.return_dict_data['result']['roi'] -= (row['open']-entry_price)/entry_price*100

                        entry_price = ''
                        
                    signal_state = signal
                    entry_state = signal[0]

                if not sig_state:
                    if ( (row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state) or 
                         (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state) ):
                        y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                        x = np.arange(5).reshape(-1, 1)

                        # 선형 회귀로 slope 계산
                        model = LinearRegression().fit(x, y_raw)
                        slope = model.coef_[0]

                        # slope → 각도 변환
                        theta_rad = np.arctan(slope*100)
                        theta_deg = np.degrees(theta_rad)
                        # print(row['middleend'], row['datetime'])
                        if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                            ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            profit_rate = 1+(profit/100) if 'L' in signal_state else 1-(profit/100)
                            loss_rate = 1-(loss/100) if 'L' in signal_state else 1+(loss/100)
                            
                            sig_state = 'T'
                            entry_price = row['close']
                            profit_price = row['close'] * profit_rate
                            loss_price = row['close'] * loss_rate
                else:
                    if not ((row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state) or 
                            (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state) ):
                        if sig_state == 'T':
                            sig_state = 'F'
                    else:
                        if sig_state == 'F':
                            y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                            x = np.arange(5).reshape(-1, 1)

                            # 선형 회귀로 slope 계산
                            model = LinearRegression().fit(x, y_raw)
                            slope = model.coef_[0]

                            # slope → 각도 변환
                            theta_rad = np.arctan(slope*100)
                            theta_deg = np.degrees(theta_rad)
                            if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                                ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            # if (('L' in signal_state and (row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1)) or
                            #     ('S' in signal_state and (row['arrangement_4h'] == -1 and row['arrangement_4h'] == -1))):
                                # if not rsi_state:
                                profit_rate = 1+(profit/100) if 'L' in signal_state else 1-(profit/100)
                                loss_rate = 1-(loss/100) if 'L' in signal_state else 1+(loss/100)

                                sig_state = 'T'
                                
                                if not entry_price:
                                    entry_price = row['close']
                                    profit_price = row['close'] * profit_rate
                                    loss_price = row['close'] * loss_rate            
            try:
                self.return_dict_data['result']['win_rate'] = self.return_dict_data['result']['profit_count']/(
                                self.return_dict_data['result']['profit_count'] + self.return_dict_data['result']['loss_count'])*100
            except Exception as e:
                pass
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)
    
    # Angle Line
    async def transparent_statistics2(self, symbol: str, profit: float, loss: float, filter: int, rsi: int, preimum: int,
                                      smart: int, angle: float, limit: int) -> None:
        try:
            # 시작일 지정
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=5, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 시세 데이터 조회
                query = select(b_ticker_price_table.c.pink,
                               b_ticker_price_table.c.open, # open
                               b_ticker_price_table.c.high, # high
                               b_ticker_price_table.c.low, # low
                               b_ticker_price_table.c.close, # close
                               b_ticker_price_table.c.datetime).where(
                               b_ticker_price_table.c.symbol == symbol,
                               b_ticker_price_table.c.datetime >= start_now)
                query_data = read_sql(query, session.bind)

                query2 = select(ex_signal_data_table.c.basesignal,
                                ex_signal_data_table.c.datetime).where(
                                ex_signal_data_table.c.symbol == symbol,
                                ex_signal_data_table.c.datetime >= start_now)
                query_data2 = read_sql(query2, session.bind)

                query5 = select(final_signal_data_count_table.c.rsi_l,
                                final_signal_data_count_table.c.rsi_s,
                                final_signal_data_count_table.c.bsignal_l,
                                final_signal_data_count_table.c.bsignal_s,
                                final_signal_data_count_table.c.smart_l,
                                final_signal_data_count_table.c.smart_s,
                                final_signal_data_count_table.c.datetime).where(
                                final_signal_data_count_table.c.datetime >= start_now)
                query_data5 = read_sql(query5, session.bind)
                
            with Session(engine2) as session:
                query3 = select(test_line_table.c.new_smart,
                                test_line_table.c.datetime).where(
                                test_line_table.c.symbol == symbol,
                                test_line_table.c.datetime >= start_now)
                query_data3 = read_sql(query3, session.bind)

                query4 = select(symbol_sideways_table.c.sideways,
                                symbol_sideways_table.c.datetime).where(
                                symbol_sideways_table.c.symbol == symbol,
                                symbol_sideways_table.c.datetime >= start_now)
                query_data4 = read_sql(query4, session.bind)

                query6 = select(arrangement_table.c.arrangement_1h,
                                arrangement_table.c.arrangement_2h,
                                arrangement_table.c.arrangement_4h,
                                arrangement_table.c.datetime).where(
                                arrangement_table.c.symbol == symbol,
                                arrangement_table.c.datetime >= start_now)
                query_data6 = read_sql(query6, session.bind)

                

            # 데이터 병합 및 정렬
            combined_data1 = concat([query_data], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data2 = concat([query_data2], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data3 = concat([query_data3], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data4 = concat([query_data4], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data5 = concat([query_data5], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            combined_data6 = concat([query_data6], 
                                    ignore_index=True).sort_values(by='datetime', ascending=True)
            
            combined_data_sub = merge(combined_data1, combined_data2, on='datetime', how='left')
            combined_data_sub2 = merge(combined_data_sub, combined_data3, on='datetime', how='left')
            combined_data_sub3 = merge(combined_data_sub2, combined_data4, on='datetime', how='left')
            combined_data_sub4 = merge(combined_data_sub3, combined_data5, on='datetime', how='left')
            combined_data = merge(combined_data_sub4, combined_data6, on='datetime', how='left')

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # if interval == 0:
            combined_data['ema'] = combined_data['pink']
            # else:
            #     combined_data['ema'] = ta.ema(combined_data['close'], interval)

            # 결과 매핑
            signal_state = ''
            sig_state = ''
            
            entry_state = ''
            entry_price = ''
            self.return_dict_data['result'] = dict(trade_log=list(), profit_count=0, loss_count=0,
                                                   win_rate=0, roi=0)
            
            for i, row in combined_data.iterrows():
                if i == 0:
                    if angle != 0:
                        max_deg = angle
                    else:
                        max_deg = 5 if row['pink'] > 1000 else (
                                  8 if row['pink'] > 100 else 10)

                if i >= len(combined_data)-1 or i < 170:
                    continue
                
                signal = row['basesignal'].split(',')[1]
                time = mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                
                if entry_price:
                    if entry_state == 'L':
                        if row['high'] > profit_price:
                            self.return_dict_data['result']['profit_count'] += 1
                            entry_price = ''
                            self.return_dict_data['result']['trade_log'].append(dict(time=time, result='profit'))
                            self.return_dict_data['result']['roi'] += 1
                        elif loss and row['low'] < loss_price:
                            self.return_dict_data['result']['loss_count'] += 1
                            entry_price = ''
                            self.return_dict_data['result']['trade_log'].append(dict(time=time, result='loss'))
                            self.return_dict_data['result']['roi'] -= (row['open']-entry_price)/entry_price*100
                    elif entry_state == 'S':
                        if row['low'] < profit_price:
                            self.return_dict_data['result']['profit_count'] += 1
                            entry_price = ''
                            self.return_dict_data['result']['trade_log'].append(dict(time=time, result='profit'))
                            self.return_dict_data['result']['roi'] += 1
                        elif loss and row['high'] > loss_price:
                            self.return_dict_data['result']['loss_count'] += 1
                            entry_price = ''
                            self.return_dict_data['result']['trade_log'].append(dict(time=time, result='loss'))
                            self.return_dict_data['result']['roi'] -= (row['open']-entry_price)/entry_price*100
                if signal:
                    if entry_price:
                        self.return_dict_data['result']['loss_count'] += 1
                        self.return_dict_data['result']['trade_log'].append(dict(time=time, result='loss'))
                        self.return_dict_data['result']['roi'] -= (row['open']-entry_price)/entry_price*100

                        entry_price = ''
                        
                    signal_state = signal
                    entry_state = signal[0]

                if not sig_state:
                    if ( (row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state and row['close'] < row['open']) or 
                         (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state and row['close'] > row['open']) ):
                        y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                        x = np.arange(5).reshape(-1, 1)

                        # 선형 회귀로 slope 계산
                        model = LinearRegression().fit(x, y_raw)
                        slope = model.coef_[0]

                        # slope → 각도 변환
                        theta_rad = np.arctan(slope*100)
                        theta_deg = np.degrees(theta_rad)
                        # print(row['middleend'], row['datetime'])
                        if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                            ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            profit_rate = 1+(profit/100) if 'L' in signal_state else 1-(profit/100)
                            loss_rate = 1-(loss/100) if 'L' in signal_state else 1+(loss/100)
                            
                            sig_state = 'T'
                            entry_price = row['close']
                            profit_price = row['close'] * profit_rate
                            loss_price = row['close'] * loss_rate
                else:
                    if not ((row['close'] > float(row['ema']) and float(row['ema']) > row['low'] and 'L' in signal_state and row['close'] < row['open']) or 
                            (row['close'] < float(row['ema']) and float(row['ema']) < row['high'] and 'S' in signal_state and row['close'] > row['open']) ):
                        if sig_state == 'T':
                            sig_state = 'F'
                    else:
                        if sig_state == 'F':
                            y_raw = np.log([i for i in combined_data['ema'].iloc[i-4:i+1]])
                            x = np.arange(5).reshape(-1, 1)

                            # 선형 회귀로 slope 계산
                            model = LinearRegression().fit(x, y_raw)
                            slope = model.coef_[0]

                            # slope → 각도 변환
                            theta_rad = np.arctan(slope*100)
                            theta_deg = np.degrees(theta_rad)
                            if (('L' in signal_state and theta_deg > max_deg and row['rsi_l'] > rsi and row['bsignal_l'] > preimum and row['smart_l'] > smart) or
                                ('S' in signal_state and theta_deg < -max_deg and row['rsi_s'] > rsi and row['bsignal_s'] > preimum and row['smart_s'] > smart)):
                            # if (('L' in signal_state and (row['arrangement_2h'] == 1 and row['arrangement_4h'] == 1)) or
                            #     ('S' in signal_state and (row['arrangement_4h'] == -1 and row['arrangement_4h'] == -1))):
                                # if not rsi_state:
                                profit_rate = 1+(profit/100) if 'L' in signal_state else 1-(profit/100)
                                loss_rate = 1-(loss/100) if 'L' in signal_state else 1+(loss/100)

                                sig_state = 'T'
                                
                                if not entry_price:
                                    entry_price = row['close']
                                    profit_price = row['close'] * profit_rate
                                    loss_price = row['close'] * loss_rate
            try:
                self.return_dict_data['result']['win_rate'] = self.return_dict_data['result']['profit_count']/(
                                self.return_dict_data['result']['profit_count'] + self.return_dict_data['result']['loss_count'])*100
            except Exception as e:
                pass
        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Goya Line 
    def goya_upline_func(self, symbol: str, percent: float, limit: int) -> None:
        try:
            # 한국 기준 시간 수집
            seoul_tz = timezone('Asia/Seoul')
            now = datetime.now(seoul_tz)
            start_now = now - timedelta(weeks=4) - timedelta(hours=60)

            # 시간 문자열 형식 변환
            str_start_now = start_now.strftime('%Y%m%d%H')

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 과거 데이터 조회
                past_query = select(b_ticker_price_table.c.pink,
                                    b_ticker_price_table.c.datetime).where(
                    b_ticker_price_table.c.symbol == symbol,
                    b_ticker_price_table.c.datetime >= str_start_now
                )
                past_data = read_sql(past_query, session.bind)

                # 현재 및 미래 데이터 조회
                current_query = select(now_b_ticker_price_table.c.pink,
                                       now_b_ticker_price_table.c.datetime).where(
                                       now_b_ticker_price_table.c.symbol == symbol
                )
                current_data = read_sql(current_query, session.bind)

            # 데이터 병합 및 정렬
            combined_data = concat([past_data, current_data], 
                                   ignore_index=True).sort_values(by='datetime', ascending=True)

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple()),
                'goya': row['pink'] * (1+(percent/100))
            }, axis=1).tolist()

        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Goya Line 
    def goya_downline_func(self, symbol: str, percent: float, limit: int) -> None:
        try:
            # 한국 기준 시간 수집
            seoul_tz = timezone('Asia/Seoul')
            now = datetime.now(seoul_tz)
            start_now = now - timedelta(weeks=4) - timedelta(hours=60)

            # 시간 문자열 형식 변환
            str_start_now = start_now.strftime('%Y%m%d%H')

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 과거 데이터 조회
                past_query = select(b_ticker_price_table.c.pink,
                                    b_ticker_price_table.c.datetime).where(
                    b_ticker_price_table.c.symbol == symbol,
                    b_ticker_price_table.c.datetime >= str_start_now
                )
                past_data = read_sql(past_query, session.bind)

                # 현재 및 미래 데이터 조회
                current_query = select(now_b_ticker_price_table.c.pink,
                                       now_b_ticker_price_table.c.datetime).where(
                                       now_b_ticker_price_table.c.symbol == symbol
                )
                current_data = read_sql(current_query, session.bind)

            # 데이터 병합 및 정렬
            combined_data = concat([past_data, current_data], 
                                   ignore_index=True).sort_values(by='datetime', ascending=True)

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple()),
                'goya': row['pink'] * (1 - (percent/100))
            }, axis=1).tolist()

        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # EMA Line 
    def ema_line_func(self, symbol: str, interval: int, limit: int) -> None:
        try:
            # 한국 기준 시간 수집
            seoul_tz = timezone('Asia/Seoul')
            now = datetime.now(seoul_tz)
            start_now = now - timedelta(weeks=4) - timedelta(hours=60+interval)

            # 시간 문자열 형식 변환
            str_start_now = start_now.strftime('%Y%m%d%H')

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            with Session(engine) as session:
                # 과거 데이터 조회
                past_query = select(b_ticker_price_table.c.pink,
                                    b_ticker_price_table.c.close,
                                    b_ticker_price_table.c.datetime).where(
                    b_ticker_price_table.c.symbol == symbol,
                    b_ticker_price_table.c.datetime >= str_start_now
                )
                past_data = read_sql(past_query, session.bind)

                # 현재 및 미래 데이터 조회
                current_query = select(now_b_ticker_price_table.c.pink,
                                       now_b_ticker_price_table.c.close,
                                       now_b_ticker_price_table.c.datetime).where(
                                       now_b_ticker_price_table.c.symbol == symbol
                )
                current_data = read_sql(current_query, session.bind)

            # 데이터 병합 및 정렬
            combined_data = concat([past_data, current_data], 
                                   ignore_index=True).sort_values(by='datetime', ascending=True)

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            if interval == 0:
                combined_data['ema'] = combined_data['pink']
            else:
                combined_data['ema'] = ta.ema(combined_data['close'], interval)
                combined_data.dropna(inplace=True)

            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple()),
                'goya': row['ema']
            }, axis=1).tolist()

        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)

    # Signal Count
    async def signal_count_func(self, limit: int) -> None:
        try:
            # 한국 기준 시간 수집
            seoul_tz = timezone('Asia/Seoul')
            now = datetime.now(seoul_tz)
            start_now = now - timedelta(weeks=4) - timedelta(hours=60)

            # 시간 문자열 형식 변환
            str_start_now = start_now.strftime('%Y%m%d%H')

            with Session(engine) as session:
                # 과거 데이터 조회
                past_query = select(final_signal_data_count_table.c.rsi_l,
                                    final_signal_data_count_table.c.rsi_s,
                                    final_signal_data_count_table.c.bsignal_l,
                                    final_signal_data_count_table.c.bsignal_s,
                                    final_signal_data_count_table.c.smart_l,
                                    final_signal_data_count_table.c.smart_s,
                                    final_signal_data_count_table.c.datetime).where(
                                    final_signal_data_count_table.c.datetime >= str_start_now
                )
                past_data = read_sql(past_query, session.bind)

            # 데이터 병합 및 정렬
            combined_data = concat([past_data], 
                                   ignore_index=True).sort_values(by='datetime', ascending=True)

            # limit 적용
            if limit > 0:
                combined_data = combined_data.tail(limit)

            # 결과 매핑
            self.return_dict_data['result'] = combined_data.apply(lambda row: {
                'time': mktime((datetime.strptime(row['datetime'], '%Y%m%d%H')-timedelta(hours=9)).timetuple()),
                'premium_long': row['bsignal_l'],
                'premium_short': row['bsignal_s'],
                'smart_long': row['smart_l'],
                'smart_short': row['smart_s'],
                'rsi_long': row['rsi_l'],
                'rsi_short': row['rsi_s'],
            }, axis=1).tolist()

        except Exception as e:
            self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
            self.status_code = 500
            print(e)