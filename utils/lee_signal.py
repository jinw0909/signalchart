from pandas import DataFrame, concat, read_sql
from sqlalchemy.orm import Session
from sqlalchemy import select, asc, desc
from datetime import datetime, timedelta
from pytz import timezone
from time import mktime
from config import (test_signal_table, engine,
                    gpt_signal_data, all_signal_data, all_12h_signal,
                    all_1d_signal, all_6h_signal, cross_line, cross_signal_table,deep_signal1_data,
                    engine2
)

import warnings
warnings.filterwarnings("ignore")


class SignalFunc:
    def __init__(self) -> None:
        self.return_dict_data = dict(result=[], reCode=0, message='OK')
        self.status_code = 200
        self.send_text = ''

    # Ichimoku
    def ichimoku_func(self, symbol: str, limit: int) -> None:
        try:
            # 기본값
            self.return_dict_data['result'] = {'none': []}

            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            # Select SQL
            stsql = select(test_signal_table.c.score,
                           test_signal_table.c.profit,
                           test_signal_table.c.cutline,
                           test_signal_table.c.datetime).where(
                           test_signal_table.c.symbol == symbol,
                           test_signal_table.c.datetime >= start_now
            ).order_by(asc(test_signal_table.c.datetime))
            
            # Limit 지정
            with Session(engine) as session:
                df_1h = DataFrame(session.execute(stsql))
                
            for i in df_1h.index:
                signal = 'L' if df_1h.loc[i, 'score'] >= 0.7 else (
                         'S' if df_1h.loc[i, 'score'] <= -0.7 else ''
                )
                if signal:
                    self.return_dict_data['result']['none'].append(
                        {
                            'datetime' : mktime((datetime.fromtimestamp(datetime.strptime(df_1h.loc[i, 'datetime'],
                                                                                          '%Y%m%d%H'
                            ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                            'signal' : signal,
                            'profit' : df_1h.loc[i, 'profit'],
                            'loss' : df_1h.loc[i, 'cutline']
                        }
                    )

        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)

    # GPT
    def gpt_func(self, symbol: str, limit: int) -> None:
        try:
            # 기본값
            self.return_dict_data['result'] = {'none': []}

            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y-%m-%d %H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            # Select SQL
            if symbol == 'BTC':
                stsql = select(gpt_signal_data.c.signal_data,
                               gpt_signal_data.c.content,                           
                               gpt_signal_data.c.datetime).where(
                               gpt_signal_data.c.symbol == f'{symbol}USDT',
                               gpt_signal_data.c.datetime >= start_now
                ).order_by(asc(gpt_signal_data.c.datetime))
            else:
                stsql = select(all_signal_data.c.signal_data,
                               all_signal_data.c.content,                           
                               all_signal_data.c.datetime).where(
                               all_signal_data.c.symbol == f'{symbol}USDT',
                               all_signal_data.c.datetime >= start_now
                ).order_by(asc(all_signal_data.c.datetime))
            
            # Limit 지정
            with Session(engine2) as session:
                df_1h = DataFrame(session.execute(stsql))

            now_signal_state = ''
                
            for i in df_1h.index:
                rep_content = df_1h.loc[i, 'content'].replace('\n', '<br/>')
                if df_1h.loc[i, 'signal_data']:
                    now_signal_state = df_1h.loc[i, 'signal_data']
                    self.return_dict_data['result']['none'].append(
                        {
                            'datetime' : mktime((datetime.fromtimestamp(
                                                 df_1h.loc[i, 'datetime'].timestamp(), 
                                                 timezone('UTC')) - timedelta(hours=9)).timetuple()
                            ),
                            'signal' : df_1h.loc[i, 'signal_data'],
                            'content' : rep_content
                        }
                    )
                elif 'long_prob' in df_1h.loc[i, 'content']:
                    long_per = float(df_1h.loc[i, 'content'].split('long_prob: ')[1][:2].replace('%', ''))
                    short_per = float(df_1h.loc[i, 'content'].split('short_prob: ')[1][:2].replace('%', ''))

                    if long_per >= 70.0 and now_signal_state in ['', 'S']:
                        now_signal_state = 'L'
                        self.return_dict_data['result']['none'].append(
                            {
                                'datetime' : mktime((datetime.fromtimestamp(
                                                    df_1h.loc[i, 'datetime'].timestamp(), 
                                                    timezone('UTC')) - timedelta(hours=9)).timetuple()
                                ),
                                'signal' : 'LL',
                                'content' : rep_content
                            }
                        )
                    elif short_per >= 70.0 and now_signal_state in ['', 'L']:
                        now_signal_state = 'S'
                        self.return_dict_data['result']['none'].append(
                            {
                                'datetime' : mktime((datetime.fromtimestamp(
                                                    df_1h.loc[i, 'datetime'].timestamp(), 
                                                    timezone('UTC')) - timedelta(hours=9)).timetuple()
                                ),
                                'signal' : 'SS',
                                'content' : rep_content
                            }
                        )


        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)

    # AI
    def ai_func(self, symbol: str, limit: int, interval: str) -> None:
        try:
            # 기본값
            self.return_dict_data['result'] = {'none': []}

            interval_list = ['6h', '12h', '1d']
            if interval not in interval_list:
                self.return_dict_data['result'] = {'error': 'Interval Error'}

                return None
            else:
                stq_data = all_6h_signal if interval == '6h' else (
                           all_12h_signal if interval == '12h' else all_1d_signal
                )

            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y-%m-%d %H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            # Select SQL            
            stsql = select(stq_data.c.signal_data,
                           stq_data.c.content,                           
                           stq_data.c.datetime).where(
                           stq_data.c.symbol == f'{symbol}USDT',
                           stq_data.c.datetime >= start_now
            ).order_by(asc(stq_data.c.datetime))
            
            # Limit 지정
            with Session(engine2) as session:
                df_1h = DataFrame(session.execute(stsql))

            now_signal_state = ''
                
            for i in df_1h.index:
                rep_content = df_1h.loc[i, 'content'].replace('\n', '<br/>')
                if df_1h.loc[i, 'signal_data']:
                    now_signal_state = df_1h.loc[i, 'signal_data']
                    self.return_dict_data['result']['none'].append(
                        {
                            'datetime' : mktime((datetime.fromtimestamp(
                                                 df_1h.loc[i, 'datetime'].timestamp(), 
                                                 timezone('UTC')) - timedelta(hours=9)).timetuple()
                            ),
                            'signal' : df_1h.loc[i, 'signal_data'],
                            'content' : rep_content
                        }
                    )
                elif 'long_prob' in df_1h.loc[i, 'content']:
                    long_per = float(df_1h.loc[i, 'content'].split('long_prob: ')[1][:2].replace('%', ''))
                    short_per = float(df_1h.loc[i, 'content'].split('short_prob: ')[1][:2].replace('%', ''))

                    if long_per >= 70.0 and now_signal_state in ['', 'S']:
                        now_signal_state = 'L'
                        self.return_dict_data['result']['none'].append(
                            {
                                'datetime' : mktime((datetime.fromtimestamp(
                                                    df_1h.loc[i, 'datetime'].timestamp(), 
                                                    timezone('UTC')) - timedelta(hours=9)).timetuple()
                                ),
                                'signal' : 'LL',
                                'content' : rep_content
                            }
                        )
                    elif short_per >= 70.0 and now_signal_state in ['', 'L']:
                        now_signal_state = 'S'
                        self.return_dict_data['result']['none'].append(
                            {
                                'datetime' : mktime((datetime.fromtimestamp(
                                                    df_1h.loc[i, 'datetime'].timestamp(), 
                                                    timezone('UTC')) - timedelta(hours=9)).timetuple()
                                ),
                                'signal' : 'SS',
                                'content' : rep_content
                            }
                        )

        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)

    # Cross Line
    def cross_func(self, symbol: str, limit: int, interval: str) -> None:
        try:
            # 기본값
            self.return_dict_data['result'] = {'goya' : [], 'smart' : []}

            interval_list = ['6h', '12h', '1d']
            if interval not in interval_list:
                self.return_dict_data['result'] = {'error': 'Interval Error'}

                return None
            else:
                stq_data = all_6h_signal if interval == '6h' else (
                           all_12h_signal if interval == '12h' else all_1d_signal
                )

            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y-%m-%d %H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            # Select SQL            
            stsql = select(cross_line.c.goya_6h,
                           cross_line.c.smart_6h,
                           cross_line.c.goya_12h,
                           cross_line.c.smart_12h,
                           cross_line.c.goya_1d,
                           cross_line.c.smart_1d,                          
                           cross_line.c.datetime).where(
                           cross_line.c.symbol == symbol,
                           cross_line.c.datetime >= start_now
            ).order_by(asc(cross_line.c.datetime))
            
            # Limit 지정
            with Session(engine2) as session:
                df_1h = DataFrame(session.execute(stsql))
                
            for i in df_1h.index:
                goya_data = 'goya_6h' if interval == '6h' else (
                            'goya_12h' if interval == '12h' else 'goya_1d')
                smart_data = 'smart_6h' if interval == '6h' else (
                             'smart_12h' if interval == '12h' else 'smart_1d')
                if interval == '6h':
                    if df_1h.loc[i, 'datetime'][-2:] in ['03', '09', '15', '21']:
                        time_data = mktime((datetime.strptime(df_1h.loc[i, 'datetime'], 
                                                            '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                        self.return_dict_data['result']['goya'].append({'datetime':time_data, 'value':df_1h.loc[i, goya_data]})
                        self.return_dict_data['result']['smart'].append({'datetime':time_data, 'value':df_1h.loc[i, smart_data]})
                elif interval == '12h':
                    if df_1h.loc[i, 'datetime'][-2:] in ['09', '21']:
                        time_data = mktime((datetime.strptime(df_1h.loc[i, 'datetime'], 
                                                            '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                        self.return_dict_data['result']['goya'].append({'datetime':time_data, 'value':df_1h.loc[i, goya_data]})
                        self.return_dict_data['result']['smart'].append({'datetime':time_data, 'value':df_1h.loc[i, smart_data]})
                else:
                    if df_1h.loc[i, 'datetime'][-2:] in ['09']:
                        time_data = mktime((datetime.strptime(df_1h.loc[i, 'datetime'], 
                                                            '%Y%m%d%H')-timedelta(hours=9)).timetuple())
                        self.return_dict_data['result']['goya'].append({'datetime':time_data, 'value':df_1h.loc[i, goya_data]})
                        self.return_dict_data['result']['smart'].append({'datetime':time_data, 'value':df_1h.loc[i, smart_data]})
                
        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)

    # Cross Signal
    def cross_signal_func(self, symbol: str, limit: int, interval: str) -> None:
        try:
            # 기본값
            self.return_dict_data['result'] = {'none': []}
            start_now = (datetime.now(timezone('Asia/Seoul'))-timedelta(weeks=4, hours=60)).strftime("%Y%m%d%H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            # Select SQL
            stsql = select(cross_signal_table.c.open_signal,
                           cross_signal_table.c.close_signal,
                           cross_signal_table.c.datetime).where(
                           cross_signal_table.c.symbol == symbol,
                           cross_signal_table.c.datetime >= start_now
            ).order_by(asc(cross_signal_table.c.datetime))
            
            # Limit 지정
            with Session(engine2) as session:
                df_1h = DataFrame(session.execute(stsql))

            print('?')
                
            for i in df_1h.index:
                open_signal = ''
                close_signal = ''
                open_data = df_1h.loc[i, 'open_signal'].split(',')
                close_data = df_1h.loc[i, 'close_signal'].split(',')

                if interval == '1h':    
                    open_signal = open_data[0] if open_data[0] else ''
                    close_signal = close_data[0] if close_data[0] else ''
                elif interval == '4h':
                    open_signal = open_data[1] if open_data[1] else ''
                    close_signal = close_data[1] if close_data[1] else ''

                if open_signal:
                    self.return_dict_data['result']['none'].append(
                        {
                            'datetime' : mktime((datetime.fromtimestamp(datetime.strptime(df_1h.loc[i, 'datetime'],
                                                                                          '%Y%m%d%H'
                            ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                            'signal' : open_signal
                        }
                    )

                if close_signal:
                    self.return_dict_data['result']['none'].append(
                        {
                            'datetime' : mktime((datetime.fromtimestamp(datetime.strptime(df_1h.loc[i, 'datetime'],
                                                                                          '%Y%m%d%H'
                            ).timestamp(), timezone('UTC')) - timedelta(hours=9)).timetuple()),
                            'signal' : close_signal
                        }
                    )

        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)


    def deep_func(self, symbol: str, limit: int) -> None:
        try:
            # 기본값
            self.return_dict_data['result'] = {'none': []}

            start_now = (datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4, hours=60)).strftime("%Y-%m-%d %H")

            # USDT 제거
            if symbol.endswith('USDT'):
                symbol = symbol[:-4]

            # Select SQL (all_signal 제거, 항상 deep_signal1_data 사용)
            stsql = select(
                deep_signal1_data.c.signal_data,
                deep_signal1_data.c.content,                           
                deep_signal1_data.c.datetime,
                deep_signal1_data.c.symbol == f'{symbol}USDT',
                deep_signal1_data.c.datetime >= start_now
             ).order_by(asc(deep_signal1_data.c.datetime))
       

            # Limit 지정
            with Session(engine2) as session:
                df_1h = DataFrame(session.execute(stsql))

            now_signal_state = ''
                
            for i in df_1h.index:
                rep_content = df_1h.loc[i, 'content'].replace('\n', '<br/>')
                if df_1h.loc[i, 'signal_data']:
                    now_signal_state = df_1h.loc[i, 'signal_data']
                    self.return_dict_data['result']['none'].append(
                        {
                            'datetime': mktime((datetime.fromtimestamp(
                                                df_1h.loc[i, 'datetime'].timestamp(), 
                                                timezone('UTC')) - timedelta(hours=9)).timetuple()
                            ),
                            'signal': df_1h.loc[i, 'signal_data'],
                            'content': rep_content
                        }
                    )
                elif 'long_prob' in df_1h.loc[i, 'content']:
                    long_per = float(df_1h.loc[i, 'content'].split('long_prob: ')[1][:2].replace('%', ''))
                    short_per = float(df_1h.loc[i, 'content'].split('short_prob: ')[1][:2].replace('%', ''))

                    if long_per >= 70.0 and now_signal_state in ['', 'S']:
                        now_signal_state = 'L'
                        self.return_dict_data['result']['none'].append(
                            {
                                'datetime': mktime((datetime.fromtimestamp(
                                                    df_1h.loc[i, 'datetime'].timestamp(), 
                                                    timezone('UTC')) - timedelta(hours=9)).timetuple()
                                ),
                                'signal': 'LL',
                                'content': rep_content
                            }
                        )
                    elif short_per >= 70.0 and now_signal_state in ['', 'L']:
                        now_signal_state = 'S'
                        self.return_dict_data['result']['none'].append(
                            {
                                'datetime': mktime((datetime.fromtimestamp(
                                                    df_1h.loc[i, 'datetime'].timestamp(), 
                                                    timezone('UTC')) - timedelta(hours=9)).timetuple()
                                ),
                                'signal': 'SS',
                                'content': rep_content
                            }
                        )

        except Exception as e:
            self.return_dict_data = dict(result=[], reCode=1, message='Server Error')
            self.status_code = 500
            print(e)