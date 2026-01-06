import time
# import pandas_ta as ta
from datetime import datetime, timedelta
from pytz import timezone
from sqlalchemy.orm import Session
from sqlalchemy import select, asc

# 한시간 기본 캔들
import pandas as pd
from config import (b_ticker_price_table1, now_b_ticker_price_table1,engine2,b_ticker_price_table2, now_b_ticker_price_table2,b_ticker_price_table3, now_b_ticker_price_table3,
                    b_ticker_price_table4, now_b_ticker_price_table4,b_ticker_price_table5, now_b_ticker_price_table5,b_ticker_price_table6, now_b_ticker_price_table6, now_b_ticker_price_1h_test, b_ticker_price_1h_test)


# 기본캔들
def candle_candle_func( symbol: str, limit: int):
    try:
        seoul_tz = timezone('Asia/Seoul')
        start_now = datetime.now(seoul_tz) - timedelta(weeks=4) - timedelta(hours=60)
        now = datetime.now(seoul_tz)

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]
        
        # 시간 문자열 형식 변환
        str_start_now = start_now.strftime("%Y%m%d%H")
        str_now = now.strftime("%Y%m%d%H")

        with Session(engine2) as session:
            # 과거 데이터 조회
            past_query = select(b_ticker_price_table1.c.pink,b_ticker_price_table1.c.datetime).where(
                b_ticker_price_table1.c.symbol == symbol,
                b_ticker_price_table1.c.datetime >= str_start_now,
                b_ticker_price_table1.c.datetime < str_now
            )
            past_data = pd.read_sql(past_query, session.bind)

            # 현재 및 미래 데이터 조회
            current_query = select(now_b_ticker_price_table1.c.pink,now_b_ticker_price_table1.c.datetime).where(
                now_b_ticker_price_table1.c.symbol == symbol,
                now_b_ticker_price_table1.c.datetime == str_now
            )
            current_data = pd.read_sql(current_query, session.bind)
        
        # 데이터 병합 및 정렬
        combined_data = pd.concat([past_data, current_data], ignore_index=True).sort_values(by='datetime', ascending=True)
        
        if limit > 0:
            combined_data = combined_data.tail(limit)
        
        # 결과 매핑
        result = combined_data.apply(lambda row: {
            'time': time.mktime((datetime.strptime(row['datetime'], '%Y%m%d%H') - timedelta(hours=9)).timetuple()),                                 
            'pink': row.get('pink', None)  # 'pink' 필드가 없는 경우를 대비한 기본값 처리
        }, axis=1).tolist()

        return result

    except Exception as e:
        print(e)
        return {'msg': "Can't find ticker or an error occurred."}
    
    
    

# 기본캔들
def candle_candle_func1( symbol: str, limit: int):
    try:
        seoul_tz = timezone('Asia/Seoul')
        start_now = datetime.now(seoul_tz) - timedelta(weeks=4) - timedelta(hours=60)
        now = datetime.now(seoul_tz)

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]
        
        # 시간 문자열 형식 변환
        str_start_now = start_now.strftime("%Y%m%d%H")
        str_now = now.strftime("%Y%m%d%H")

        with Session(engine2) as session:
            # 과거 데이터 조회
            past_query = select(b_ticker_price_table2.c.pink,b_ticker_price_table2.c.datetime).where(
                b_ticker_price_table2.c.symbol == symbol,
                b_ticker_price_table2.c.datetime >= str_start_now,
                b_ticker_price_table2.c.datetime < str_now
            )
            past_data = pd.read_sql(past_query, session.bind)

            # 현재 및 미래 데이터 조회
            current_query = select(now_b_ticker_price_table2.c.pink,now_b_ticker_price_table2.c.datetime).where(
                now_b_ticker_price_table2.c.symbol == symbol,
                now_b_ticker_price_table2.c.datetime == str_now
            )
            current_data = pd.read_sql(current_query, session.bind)
        
        # 데이터 병합 및 정렬
        combined_data = pd.concat([past_data, current_data], ignore_index=True).sort_values(by='datetime', ascending=True)
        
        if limit > 0:
            combined_data = combined_data.tail(limit)
        
        # 결과 매핑
        result = combined_data.apply(lambda row: {
            'time': time.mktime((datetime.strptime(row['datetime'], '%Y%m%d%H') - timedelta(hours=9)).timetuple()),                                 
            'pink': row.get('pink', None)  # 'pink' 필드가 없는 경우를 대비한 기본값 처리
        }, axis=1).tolist()

        return result

    except Exception as e:
        print(e)
        return {'msg': "Can't find ticker or an error occurred."}
    

# 기본캔들
def candle_candle_func2( symbol: str, limit: int):
    try:
        seoul_tz = timezone('Asia/Seoul')
        start_now = datetime.now(seoul_tz) - timedelta(weeks=4) - timedelta(hours=60)
        now = datetime.now(seoul_tz)

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]
        
        # 시간 문자열 형식 변환
        str_start_now = start_now.strftime("%Y%m%d%H")
        str_now = now.strftime("%Y%m%d%H")

        with Session(engine2) as session:
            # 과거 데이터 조회
            past_query = select(b_ticker_price_table3.c.pink,b_ticker_price_table3.c.datetime).where(
                b_ticker_price_table3.c.symbol == symbol,
                b_ticker_price_table3.c.datetime >= str_start_now,
                b_ticker_price_table3.c.datetime < str_now
            )
            past_data = pd.read_sql(past_query, session.bind)

            # 현재 및 미래 데이터 조회
            current_query = select(now_b_ticker_price_table3.c.pink,now_b_ticker_price_table3.c.datetime).where(
                now_b_ticker_price_table3.c.symbol == symbol,
                now_b_ticker_price_table3.c.datetime == str_now
            )
            current_data = pd.read_sql(current_query, session.bind)
        
        # 데이터 병합 및 정렬
        combined_data = pd.concat([past_data, current_data], ignore_index=True).sort_values(by='datetime', ascending=True)
        
        if limit > 0:
            combined_data = combined_data.tail(limit)
        
        # 결과 매핑
        result = combined_data.apply(lambda row: {
            'time': time.mktime((datetime.strptime(row['datetime'], '%Y%m%d%H') - timedelta(hours=9)).timetuple()),                                 
            'pink': row.get('pink', None)  # 'pink' 필드가 없는 경우를 대비한 기본값 처리
        }, axis=1).tolist()

        return result

    except Exception as e:
        print(e)
        return {'msg': "Can't find ticker or an error occurred."}
    
    
    
    
    # tma 캔들
def candle_candle_func3( symbol: str, limit: int):
    try:
        seoul_tz = timezone('Asia/Seoul')
        start_now = datetime.now(seoul_tz) - timedelta(weeks=4) - timedelta(hours=60)
        now = datetime.now(seoul_tz)

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]
        
        # 시간 문자열 형식 변환
        str_start_now = start_now.strftime("%Y%m%d%H")
        str_now = now.strftime("%Y%m%d%H")

        with Session(engine2) as session:
            # 과거 데이터 조회
            past_query = select(b_ticker_price_table4.c.pink,b_ticker_price_table4.c.datetime).where(
                b_ticker_price_table4.c.symbol == symbol,
                b_ticker_price_table4.c.datetime >= str_start_now,
                b_ticker_price_table4.c.datetime < str_now
            )
            past_data = pd.read_sql(past_query, session.bind)

            # 현재 및 미래 데이터 조회
            current_query = select(now_b_ticker_price_table4.c.pink,now_b_ticker_price_table4.c.datetime).where(
                now_b_ticker_price_table4.c.symbol == symbol,
                now_b_ticker_price_table4.c.datetime == str_now
            )
            current_data = pd.read_sql(current_query, session.bind)
        
        # 데이터 병합 및 정렬
        combined_data = pd.concat([past_data, current_data], ignore_index=True).sort_values(by='datetime', ascending=True)
        
        if limit > 0:
            combined_data = combined_data.tail(limit)
        
        # 결과 매핑
        result = combined_data.apply(lambda row: {
            'time': time.mktime((datetime.strptime(row['datetime'], '%Y%m%d%H') - timedelta(hours=9)).timetuple()),                                 
            'pink': row.get('pink', None)  # 'pink' 필드가 없는 경우를 대비한 기본값 처리
        }, axis=1).tolist()

        return result

    except Exception as e:
        print(e)
        return {'msg': "Can't find ticker or an error occurred."}
    
    
    # tema 캔들
def candle_candle_func4( symbol: str, limit: int):
    try:
        seoul_tz = timezone('Asia/Seoul')
        start_now = datetime.now(seoul_tz) - timedelta(weeks=4) - timedelta(hours=60)
        now = datetime.now(seoul_tz)

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]
        
        # 시간 문자열 형식 변환
        str_start_now = start_now.strftime("%Y%m%d%H")
        str_now = now.strftime("%Y%m%d%H")

        with Session(engine2) as session:
            # 과거 데이터 조회
            past_query = select(b_ticker_price_table5.c.pink,b_ticker_price_table5.c.datetime).where(
                b_ticker_price_table5.c.symbol == symbol,
                b_ticker_price_table5.c.datetime >= str_start_now,
                b_ticker_price_table5.c.datetime < str_now
            )
            past_data = pd.read_sql(past_query, session.bind)

            # 현재 및 미래 데이터 조회
            current_query = select(now_b_ticker_price_table5.c.pink,now_b_ticker_price_table5.c.datetime).where(
                now_b_ticker_price_table5.c.symbol == symbol,
                now_b_ticker_price_table5.c.datetime == str_now
            )
            current_data = pd.read_sql(current_query, session.bind)
        
        # 데이터 병합 및 정렬
        combined_data = pd.concat([past_data, current_data], ignore_index=True).sort_values(by='datetime', ascending=True)
        
        if limit > 0:
            combined_data = combined_data.tail(limit)
        
        # 결과 매핑
        result = combined_data.apply(lambda row: {
            'time': time.mktime((datetime.strptime(row['datetime'], '%Y%m%d%H') - timedelta(hours=9)).timetuple()),                                 
            'pink': row.get('pink', None)  # 'pink' 필드가 없는 경우를 대비한 기본값 처리
        }, axis=1).tolist()

        return result

    except Exception as e:
        print(e)
        return {'msg': "Can't find ticker or an error occurred."}
    
    
        # dema 캔들
def candle_candle_func5( symbol: str, limit: int):
    try:
        seoul_tz = timezone('Asia/Seoul')
        start_now = datetime.now(seoul_tz) - timedelta(weeks=4) - timedelta(hours=60)
        now = datetime.now(seoul_tz)

        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]
        
        # 시간 문자열 형식 변환
        str_start_now = start_now.strftime("%Y%m%d%H")
        str_now = now.strftime("%Y%m%d%H")

        with Session(engine2) as session:
            # 과거 데이터 조회
            past_query = select(b_ticker_price_table6.c.pink,b_ticker_price_table6.c.datetime).where(
                b_ticker_price_table6.c.symbol == symbol,
                b_ticker_price_table6.c.datetime >= str_start_now,
                b_ticker_price_table6.c.datetime < str_now
            )
            past_data = pd.read_sql(past_query, session.bind)

            # 현재 및 미래 데이터 조회
            current_query = select(now_b_ticker_price_table6.c.pink,now_b_ticker_price_table6.c.datetime).where(
                now_b_ticker_price_table6.c.symbol == symbol,
                now_b_ticker_price_table6.c.datetime == str_now
            )
            current_data = pd.read_sql(current_query, session.bind)
        
        # 데이터 병합 및 정렬
        combined_data = pd.concat([past_data, current_data], ignore_index=True).sort_values(by='datetime', ascending=True)
        
        if limit > 0:
            combined_data = combined_data.tail(limit)
        
        # 결과 매핑
        result = combined_data.apply(lambda row: {
            'time': time.mktime((datetime.strptime(row['datetime'], '%Y%m%d%H') - timedelta(hours=9)).timetuple()),                                 
            'pink': row.get('pink', None)  # 'pink' 필드가 없는 경우를 대비한 기본값 처리
        }, axis=1).tolist()

        return result

    except Exception as e:
        print(e)
        return {'msg': "Can't find ticker or an error occurred."}
    
    

def candle_candle_func_year( symbol: str, limit: int) -> None:
    try:
        # 한국 기준 시간 수집
        seoul_tz = timezone('Asia/Seoul')
        now = datetime.now(seoul_tz)
        start_now = now - timedelta(weeks=52) - timedelta(hours=60)
        
        # 시간 문자열 형식 변환
        str_start_now = start_now.strftime("%Y%m%d%H")
        str_now = now.strftime("%Y%m%d%H")
        print(str_start_now)
        # USDT 제거
        if symbol.endswith('USDT'):
            symbol = symbol[:-4]

        # DB Session
        with Session(engine2) as session:
            # 과거 데이터 조회
            past_query = select(b_ticker_price_1h_test.c.open,
                                b_ticker_price_1h_test.c.high,
                                b_ticker_price_1h_test.c.low,
                                b_ticker_price_1h_test.c.close,
                                b_ticker_price_1h_test.c.pink,
                                b_ticker_price_1h_test.c.datetime).where(
                b_ticker_price_1h_test.c.symbol == symbol,
                b_ticker_price_1h_test.c.datetime >= str_start_now,
                b_ticker_price_1h_test.c.datetime < str_now
            )
            past_data = pd.read_sql(past_query, session.bind)

            # 현재 및 미래 데이터 조회
            current_query = select(now_b_ticker_price_1h_test.c.open,
                                    now_b_ticker_price_1h_test.c.high,
                                    now_b_ticker_price_1h_test.c.low,
                                    now_b_ticker_price_1h_test.c.close,
                                    now_b_ticker_price_1h_test.c.pink,
                                    now_b_ticker_price_1h_test.c.datetime).where(
                now_b_ticker_price_1h_test.c.symbol == symbol
            )
            current_data = pd.read_sql(current_query, session.bind)
        
        # 데이터 병합 및 정렬
        combined_data = pd.concat([past_data, current_data], 
                                ignore_index=True).sort_values(by='datetime', ascending=True)
        
        # Limit 요청 시 반환
        if limit == 1500:
            pass
        elif limit > 0:
            combined_data = combined_data.tail(limit)
        
        # 결과 매핑
        result = combined_data.apply(lambda row: {
            'time': time.mktime((datetime.strptime(row['datetime'], '%Y%m%d%H') - timedelta(hours=9)).timetuple()),                                 
            'open': row['open'],
            'high': row['high'],
            'low': row['low'],
            'close': row['close'],
            'pink': row.get('pink', None)  # 'pink' 필드가 없는 경우를 대비한 기본값 처리
        }, axis=1).tolist()
        
        
        return result

    except Exception as e:
        # self.return_dict_data = {'msg': "Can't find ticker or an error occurred."}
        # self.status_code = 500
        print(e)

   
