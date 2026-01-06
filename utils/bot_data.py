from pandas import DataFrame, concat, read_sql
from sqlalchemy.orm import Session
from sqlalchemy import select, asc, desc
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
from pytz import timezone
from time import mktime
from decimal import Decimal
from dateutil.relativedelta import relativedelta
from zoneinfo import ZoneInfo
from datetime import datetime
from utils.binance_client import BinanceClient
from config import (test_signal_table, engine,
                    gpt_signal_data, all_signal_data, all_12h_signal,
                    all_1d_signal, all_6h_signal, cross_line, engine2
)

import warnings
warnings.filterwarnings("ignore")


class BotFunc:
    def __init__(self) -> None:
        self.return_dict_data = dict(result=[], reCode=0, message='OK')
        self.status_code = 200

        # Bot List
        self.bot_list = dict(user1=['ZEC BOT', '2025-12-24', '10000',
                                    '5DR2UbaWiUCYQbCUY5NeXqweqS3ljleM19GabeAqHh6KFCUkXYJ14Mq9qZSg1IW0', 
                                    'q7rN8fWhXEwuDGfuMfhhLrtQmjzMzmauAJ8F1dEtvOioyQviC5vhHMynhPACMZH9'],
                             user12=['Cross Bot Top10', '2025-07-05', '50000',
                                     'v0S59X6cNAQeWSgJUBcCIaw2twM14DVlzEwVqyA4UFPlbB9VeYZM1ZjZ1DOnDvEZ',
                                     'oqNdzZzUZ1zLrRnMnOSPxmQDftFWgSFde7FzyGKnoYFU4UU3EUPdKhzptTolHi5e'],
                             user13=['Cross Bot Top10 + Other10', '2025-07-05', '50000',
                                     'RYlbpNJiD6Xi79HNEurbfO1KVMhddgBwienZXpSEuodR1h9HLBOnfbw8JXj0KU3K', 
                                     'N7EixRiEe5nlAGrfuGNnfKX5drApqDfkyxyMkrtJ2jqfq43v7wuP1tHRI1vOJw71'],
                             
                             user14=['ETH 1D Bot', '2025-07-16', '10000',
                                     'kPIZW8LCwgfBFpdnN2WsUZ82Jni2oMnMtptGIPMgh2aOVVssBVRIIRHJwmwBXSte', 
                                     '2f55WYLu6BbxLjb9hMll0kphW1UDTmpabl3ha5efjo4UxAg2oUlSmx19kf2pxWsb'],
                             user5=['AI Bot', '2025-07-09', '10000',
                                    'KlAFW2bC8GhDGD13UzhPtDyZtNgIRmbAfobc5T0xqBCBoRkxjCPvRdMpgJrG6HrM', 
                                    'n2bKAakNhUjEDUtu37t1GS44xo4eG16Ui019h9U3xE3f8ITcjVxTqZt6a181NsKO'],
                             user010=['현물 적금봇', '2025-06-19', '5000',
                                      'L2X3ASP65s8PBvY5aq9BJDJniA1eCtgEjybtanbOXyDCrPxviH9RP4Ul5DLer49s',
                                      'kG7q8D8YBfhVnpm6P5GdkCt4A4dblBgRnzkrxjZk7XPllfbp2PtEruqVyAyLYqrO'])

    # Bot List
    def bot_list_func(self) -> None:
        try:
            for key, value in self.bot_list.items():
                binance_client = BinanceClient(value[3], value[4])
                now_balance = binance_client.get_balance()
                if key in ['user010']:
                    spot_balance = binance_client.get_spot_balance()
                    self.return_dict_data['result'].append(dict(user=key,
                                                                bot_name=value[0],
                                                                start_date=value[1],
                                                                start_balance=value[2],
                                                                now_balance=f"{Decimal(now_balance['balance']) + \
                                                                                spot_balance}",
                                                                crossUnPnl=now_balance['crossUnPnl']
                    ))
                else:
                    self.return_dict_data['result'].append(dict(user=key,
                                                                bot_name=value[0],
                                                                start_date=value[1],
                                                                start_balance=value[2],
                                                                now_balance=now_balance['balance'],
                                                                crossUnPnl=now_balance['crossUnPnl']
                    ))

        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)

    # Bot List
    def bot_position_func(self, user: str) -> None:
        try:
            binance_client = BinanceClient(self.bot_list[user][3], self.bot_list[user][4])
            position_list = binance_client.get_open_position_list()

            for pos in position_list:
                self.return_dict_data['result'].append(dict(symbol=pos['symbol'],
                                                            side='LONG' if float(pos['positionAmt']) > 0 else 'SHORT',
                                                            leverage=pos['leverage'],
                                                            positionAmt=pos['positionAmt'],
                                                            entryPrice=pos['entryPrice'],
                                                            unRealizedProfit=pos['unRealizedProfit']))
        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)

    # Bot List
    def bot_history_func(self, user: str, date: str) -> None:
        try:
            binance_client = BinanceClient(self.bot_list[user][3], self.bot_list[user][4])

            # Start Date
            start_date = datetime.strptime(date, '%Y-%m-%d').replace(tzinfo=ZoneInfo('Asia/Seoul'))
           
            end_date = start_date+timedelta(days=1)
            if user == 'user14':
                symbol_list = ['BTC', 'ETH', 'BNB', 'XRP', 'SOL', 'TRX', 'DOGE', 'ADA', 'LINK', 'XLM', 'BCH', 
                               'SUI', 'AVAX', 'HBAR', 'LTC', 'TON', 'DOT', 'TAO', 'ZEC', 'UNI', 'AAVE', 'ENA', 
                               'WLFI', 'NEAR', 'ETC', 'ONDO', 'APT', 'ASTER', 'POL', 'WLD']
            else:
                symbol_list = ['BTC', 'ETH', 'XRP', 'BNB', 'SOL', 'DOGE', 'ADA', 'TRX', 'LINK', 'AVAX',
                               'MAGIC', 'ENA', 'BIGTIME', 'KAITO', 'TRUMP', 'PNUT', 'PENGU', 'BIO', 'NEIRO', 'CYBER']

            for symbol in symbol_list:
                position_history = binance_client.get_order_history(f'{symbol}USDT', 
                                                                    int(start_date.timestamp())*1000, 
                                                                    int(end_date.timestamp())*1000)
                
                pnl_sum1 = list()

                for history in position_history:
                    if history['orderId'] not in pnl_sum1:
                        pnl_sum1.append(history['orderId'])
                        self.return_dict_data['result'].append(dict(user=user,
                                                                    bot_name=self.bot_list[user][0],
                                                                    symbol=history['symbol'],
                                                                    side='LONG' if history['side'] == 'BUY' else 'SHORT',
                                                                    positionSide=history['positionSide'],
                                                                    realizedPnl=float(history['realizedPnl']),
                                                                    date=(datetime.fromtimestamp(
                                                                            int(history['time'])/1000
                                                                    )+ timedelta(hours=9)).strftime('%Y. %m. %d %H:%M:%S')
                        ))
                    else:
                        self.return_dict_data['result'][-1]['realizedPnl'] += float(history['realizedPnl'])

                for num, res in enumerate(self.return_dict_data['result']):
                    if res['realizedPnl'] == 0:
                        self.return_dict_data['result'][num]['positionSide'] = '진입'
                    else:
                        t = self.return_dict_data['result'][num]['side']
                        self.return_dict_data['result'][num]['side'] = 'SHORT' if t == 'LONG' else 'LONG'
                        self.return_dict_data['result'][num]['positionSide'] = '정리'

        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)
            
            
    # Bot List

    def main_dash(self, user) -> None:
        try:
            print('ere')
            
        except Exception as e:
            print(e)

        

    