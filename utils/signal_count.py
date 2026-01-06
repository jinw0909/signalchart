import os
import sys
import pymysql.cursors
import json
from pymysql.connections import Connection
from starlette.config import Config
from datetime import datetime,timedelta
from pytz import timezone
sys.path.append(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))
# from utils.make_error import MakeErrorType
from decimal import Decimal
import math
import numpy as np
import warnings
import pandas as pd
import numpy as np
warnings.filterwarnings('ignore')


config = Config(".env")

# AWS_KMS_KEY_ID = config.get('AWS_KMS_KEY_ID')
# AWS_KMS_KEY_ID = config.get('AWS_KMS_KEY_ID')
# print(config.get('USER_NAME'))
# print(config.get('HOST'))
# print(config.get('PASSWORD'))
# print(config.get('DBNAME'))

class MySQLAdapter:
    def __init__(self) -> None:

        # self.KMS_CLIENT= client("kms", region_name='ap-northeast-2')
        self.exchange_id = 1
        self.now = datetime.now(timezone('Asia/Seoul'))
        self.return_dict_data=dict(results=[], reCode=1, message='Server Error')
        self.status_code=200
        self.status=0
        
    # DB Connection 확인
    def _get_connection(self):
        try:
            # print(config.get('USER1'))
            # print(config.get('HOST1'))
            # print(config.get('PASSWORD1'))
            # print(config.get('DBNAME1'))
            connection = Connection(host=config.get('HOST2'),
                                    user=config.get('USER_NAME2'),
                                    password=config.get('PASSWORD2'),
                                    database=config.get('DBNAME2'),
                                    cursorclass=pymysql.cursors.DictCursor)
            connection.ping(False)
            
        except Exception as e:
            print(e)
        else:
            return connection
        
    
    def _get_connection2(self):
        try:
            # print(config.get('USER1'))
            # print(config.get('HOST1'))
            # print(config.get('PASSWORD1'))
            # print(config.get('DBNAME1'))
            connection = Connection(host=config.get('HOST'),
                                    user=config.get('USER_NAME'),
                                    password=config.get('PASSWORD'),
                                    database=config.get('DBNAME'),
                                    cursorclass=pymysql.cursors.DictCursor)
            connection.ping(False)
            
        except Exception as e:
            print(e)
        else:
            return connection    
        
        
    def find_user(self,symbol) -> int:
        # return_num = 0
        conn = self._get_connection()
        new_strat=((datetime.now(timezone('Asia/Seoul')) - timedelta(weeks=4 , hours=60))).strftime("%Y%m%d%H")
      
        new_dict={'vwma':{},'rma':{},"hma":{},'tma':{},'dema':{},'tema':{}}
        try:
            if conn:
                with conn.cursor() as cursor:

                    sql = f"""SELECT 
                                CASE 
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('L1', 'L2', 'L3') THEN 'L'
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('S1', 'S2', 'S3') THEN 'S'
                                    ELSE 'Other'
                                END AS basesignal_group,
                                COUNT(*) AS cnt
                                FROM (
                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    `datetime`
                                FROM signal_data
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'

                                UNION ALL

                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    LEFT(`datetime`, 10) AS `datetime`
                                FROM now_signal_data
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'
                                ) AS combined
                                GROUP BY basesignal_group;"""
                    cursor.execute(sql)

                    vwma=cursor.fetchall()
                    vwma=pd.DataFrame(vwma)
                    
                   
   
                    
                    
                    sql1 = f"""SELECT 
                                CASE 
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('L1', 'L2', 'L3') THEN 'L'
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('S1', 'S2', 'S3') THEN 'S'
                                    ELSE 'Other'
                                END AS basesignal_group,
                                COUNT(*) AS cnt
                                FROM (
                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    `datetime`
                                FROM signal_data1
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'

                                UNION ALL

                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    LEFT(`datetime`, 10) AS `datetime`
                                FROM now_signal_data1
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'
                                ) AS combined
                                GROUP BY basesignal_group;"""
                    cursor.execute(sql1)

                    rma=cursor.fetchall()
                    rma=pd.DataFrame(rma)
                    
 
                    
                    
                    
                    sql2 = f"""SELECT 
                                CASE 
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('L1', 'L2', 'L3') THEN 'L'
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('S1', 'S2', 'S3') THEN 'S'
                                    ELSE 'Other'
                                END AS basesignal_group,
                                COUNT(*) AS cnt
                                FROM (
                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    `datetime`
                                FROM signal_data2
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'

                                UNION ALL

                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    LEFT(`datetime`, 10) AS `datetime`
                                FROM now_signal_data2
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'
                                ) AS combined
                                GROUP BY basesignal_group;"""
                    cursor.execute(sql2)

                    hma=cursor.fetchall()
                    hma=pd.DataFrame(hma)
                    

                    
                    
                    sql3 = f"""SELECT 
                                CASE 
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('L1', 'L2', 'L3') THEN 'L'
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('S1', 'S2', 'S3') THEN 'S'
                                    ELSE 'Other'
                                END AS basesignal_group,
                                COUNT(*) AS cnt
                                FROM (
                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    `datetime`
                                FROM signal_data_tma
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'

                                UNION ALL

                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    LEFT(`datetime`, 10) AS `datetime`
                                FROM now_signal_data_tma
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'
                                ) AS combined
                                GROUP BY basesignal_group;"""
                    cursor.execute(sql3)

                    tma=cursor.fetchall()
                    tma=pd.DataFrame(tma)
                    
  
                    
                    
                    
                    
                    sql4 = f"""SELECT 
                                CASE 
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('L1', 'L2', 'L3') THEN 'L'
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('S1', 'S2', 'S3') THEN 'S'
                                    ELSE 'Other'
                                END AS basesignal_group,
                                COUNT(*) AS cnt
                                FROM (
                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    `datetime`
                                FROM signal_data_dema
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'

                                UNION ALL

                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    LEFT(`datetime`, 10) AS `datetime`
                                FROM now_signal_data_dema
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'
                                ) AS combined
                                GROUP BY basesignal_group;"""
                    cursor.execute(sql4)

                    dema=cursor.fetchall()
                    dema=pd.DataFrame(dema)
                    
   
                    
                    
                    
                    
                    sql5 = f"""SELECT 
                                CASE 
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('L1', 'L2', 'L3') THEN 'L'
                                    WHEN SUBSTRING_INDEX(basesignal, ',', -1) IN ('S1', 'S2', 'S3') THEN 'S'
                                    ELSE 'Other'
                                END AS basesignal_group,
                                COUNT(*) AS cnt
                                FROM (
                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    `datetime`
                                FROM signal_data_tema
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'

                                UNION ALL

                                SELECT 
                                    SUBSTRING_INDEX(basesignal, ',', -1) AS basesignal,
                                    LEFT(`datetime`, 10) AS `datetime`
                                FROM now_signal_data_tema
                                WHERE symbol = '{symbol}'
                                    AND `datetime` >= '{new_strat}'
                                ) AS combined
                                GROUP BY basesignal_group;"""
                    cursor.execute(sql5)

                    tema=cursor.fetchall()
                    tema=pd.DataFrame(tema)
                    
                   
                    conn.close()

            # new_dict={'vwma':{},'rma':{},"hma":{},'tma':{},'dema':{},'tema':{}}        
            new_dict['vwma']['l']=int(vwma['cnt'].iloc[2])
            new_dict['vwma']['s']=int(vwma['cnt'].iloc[1])
            new_dict['vwma']['total']=int(vwma['cnt'].iloc[1])+int(vwma['cnt'].iloc[2])
            new_dict['rma']['l']=int(rma['cnt'].iloc[2])
            new_dict['rma']['s']=int(rma['cnt'].iloc[1])
            new_dict['rma']['total']=int(rma['cnt'].iloc[1])+int(rma['cnt'].iloc[2])
            new_dict['hma']['l']=int(hma['cnt'].iloc[2])
            new_dict['hma']['s']=int(hma['cnt'].iloc[1])
            new_dict['hma']['total']=int(hma['cnt'].iloc[1])+int(hma['cnt'].iloc[2])
            new_dict['tma']['l']=int(tma['cnt'].iloc[2])
            new_dict['tma']['s']=int(tma['cnt'].iloc[1])
            new_dict['tma']['total']=int(tma['cnt'].iloc[1])+int(tma['cnt'].iloc[2])
            new_dict['dema']['l']=int(dema['cnt'].iloc[2])
            new_dict['dema']['s']=int(dema['cnt'].iloc[1])
            new_dict['dema']['total']=int(dema['cnt'].iloc[1])+int(dema['cnt'].iloc[2])
            new_dict['tema']['l']=int(tema['cnt'].iloc[2])
            new_dict['tema']['s']=int(tema['cnt'].iloc[1])
            new_dict['tema']['total']=int(tema['cnt'].iloc[1])+int(tema['cnt'].iloc[2])
            
        except Exception as e:
            pass

        
        
        return new_dict