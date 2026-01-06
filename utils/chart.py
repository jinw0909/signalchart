import os
import sys
import pymysql.cursors
import json
from pymysql.connections import Connection
from starlette.config import Config
from datetime import datetime,timedelta
from pytz import timezone
import pytz
# from boto3 import client
from base64 import b64decode
from utils.make_error import MakeErrorType
import pandas as pd
sys.path.append(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))
# from utils.make_error import MakeErrorType
from base64 import b64decode
# from models import *
from decimal import Decimal
import math
import numpy as np
import warnings
import pandas as pd
import numpy as np
import time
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
            connection = Connection(host=config.get('sig_host'),
                                    user=config.get('sig_user'),
                                    password=config.get('sig_password'),
                                    database=config.get('sig_dbname'),
                                    cursorclass=pymysql.cursors.DictCursor)
            connection.ping(False)
            
        except Exception as e:
            print(e)
        else:
            return connection
    
    def get_signal(self,limit):
        # self.return_dict_data=dict(page=0,size=0,totalPages=0,totalCount=0,results=[], reCode=1, message='Server Error')
        conn = self._get_connection()
        check = MakeErrorType()
        new_list=[]
       
        try:
            if conn:
                seoul_tz = timezone('Asia/Seoul')
                now = datetime.now(seoul_tz)
                start_now = now - timedelta(weeks=4) - timedelta(hours=60)
                str_start_now = start_now.strftime("%Y-%m-%d %H")

                with conn.cursor() as cursor:
                    
                    sql = f"SELECT * FROM new_signal WHERE datetime >= '{str_start_now}' ORDER BY `datetime` DESC LIMIT {limit};"
                
                    cursor.execute(sql)
                    result=cursor.fetchall()
                    result=pd.DataFrame(result)
                    
                    if len(result)>0:
                        new_result = result[(result['signal'] == 'S') | (result['signal'] == 'L')]
                        
                        if len(new_result)>0:
                            print(new_result)
                            for i in new_result.iterrows():
                                new_dict={}
                                data=i[1]
                                # print(data)
                                new_dict['symbol']=data['symbol']
                                new_dict['signal']=data['signal']
                                new_dict['datetime']=time.mktime((datetime.strptime((data['datetime']),"%Y%m%d%H")-timedelta(hours=9)).timetuple())
                                
                                new_list.append(new_dict)
             
            self.return_dict_data=dict(results=new_list)
            self.return_dict_data['reCode']=0
            self.return_dict_data['message'] = check.error(self.return_dict_data['reCode'])
            self.status_code=200   
              
        except Exception as e:
            print(e)
            pass 
        
     
        return True
    
    
    def get_new_signal(self,limit):
        # self.return_dict_data=dict(page=0,size=0,totalPages=0,totalCount=0,results=[], reCode=1, message='Server Error')
        conn = self._get_connection()
        check = MakeErrorType()
        new_list=[]
       
        try:
            if conn:
                seoul_tz = timezone('Asia/Seoul')
                now = datetime.now(seoul_tz)
                start_now = now - timedelta(weeks=4) - timedelta(hours=60)
                str_start_now = start_now.strftime("%Y-%m-%d %H")

                with conn.cursor() as cursor:
                    
                    sql = f"SELECT * FROM new_signal_1 WHERE datetime >= '{str_start_now}' ORDER BY `datetime` DESC LIMIT {limit};"
                
                    cursor.execute(sql)
                    result=cursor.fetchall()
                    result=pd.DataFrame(result)
                    
                    if len(result)>0:
                        new_result = result[(result['signal'] == 'S') | (result['signal'] == 'L')]
                        
                        if len(new_result)>0:
                            print(new_result)
                            for i in new_result.iterrows():
                                new_dict={}
                                data=i[1]
                                # print(data)
                                new_dict['symbol']=data['symbol']
                                new_dict['signal']=data['signal']
                                new_dict['datetime']=time.mktime((datetime.strptime((data['datetime']),"%Y%m%d%H")-timedelta(hours=9)).timetuple())
                                
                                new_list.append(new_dict)
             
            self.return_dict_data=dict(results=new_list)
            self.return_dict_data['reCode']=0
            self.return_dict_data['message'] = check.error(self.return_dict_data['reCode'])
            self.status_code=200   
              
        except Exception as e:
            print(e)
            pass 
        
     
        return True

    def get_signal1(self, limit):
        conn = self._get_connection()

        try:
            if conn:
                seoul_tz = timezone('Asia/Seoul')
                now = datetime.now(seoul_tz)
                start_now = now - timedelta(weeks=4) - timedelta(hours=60)
                str_start_now = start_now.strftime("%Y-%m-%d %H")

                with conn.cursor() as cursor:
                    sql = (
                        "SELECT * FROM test_signal "
                        "WHERE (`signal_data` = 'S' OR `signal_data` = 'L') "
                        f"AND datetime >= '{str_start_now}' "
                        f"ORDER BY `datetime` DESC {'LIMIT ' + str(limit) if limit != 0 else ''};"
                    )

                    cursor.execute(sql)
                    result = cursor.fetchall()
                    df = pd.DataFrame(result)

                    # datetime 컬럼을 '년-월-일 시' 기준 timestamp로 변환 (KST 기준)
                    if 'datetime' in df.columns:
                        df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
                        kst = pytz.timezone('Asia/Seoul')
                        df['datetime'] = df['datetime'].apply(
                            lambda x: int(kst.localize(x.replace(minute=0, second=0, microsecond=0)).timestamp())
                            if pd.notnull(x) else None
                        )

                    self.return_dict_data = {
                        "results": df.to_dict(orient="records"),
                        "reCode": 0,
                        "message": "Success"
                    }
                    self.status_code = 200
            else:
                self.return_dict_data = {
                    "results": [],
                    "reCode": 1,
                    "message": "Connection Failed"
                }
                self.status_code = 500

        except Exception as e:
            print(e)
            self.return_dict_data = {
                "results": [],
                "reCode": 1,
                "message": "Server Error"
            }
            self.status_code = 500

    def get_signal2(self, symbol: str, limit: int):
        conn = self._get_connection()
        try:
            if conn:
                seoul_tz = timezone('Asia/Seoul')
                now = datetime.now(seoul_tz)
                start_now = now - timedelta(weeks=4) - timedelta(hours=60)
                str_start_now = start_now.strftime("%Y%m%d%H")

                with conn.cursor() as cursor:
                    sql = (f"SELECT * FROM sibaginu WHERE datetime >= '{str_start_now}'"
                           f"ORDER BY `datetime` DESC {'LIMIT ' + str(limit) if limit != 0 else ''};"
                    )

                    cursor.execute(sql)
                    result = cursor.fetchall()
                    df = pd.DataFrame(result)

                    # datetime 컬럼을 '년-월-일 시' 기준 timestamp로 변환 (KST 기준)
                    if 'datetime' in df.columns:
                        df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
                        kst = pytz.timezone('Asia/Seoul')
                        df['datetime'] = df['datetime'].apply(
                            lambda x: int(kst.localize(x.replace(minute=0, second=0, microsecond=0)).timestamp())
                            if pd.notnull(x) else None
                        )

                    self.return_dict_data = {
                        "results": df.to_dict(orient="records"),
                        "reCode": 0,
                        "message": "Success"
                    }
                    self.status_code = 200
            else:
                self.return_dict_data = {
                    "results": [],
                    "reCode": 1,
                    "message": "Connection Failed"
                }
                self.status_code = 500

        except Exception as e:
            print(e)
            self.return_dict_data = {
                "results": [],
                "reCode": 1,
                "message": "Server Error"
            }
            self.status_code = 500

    def get_signal3(self, limit):
        conn = self._get_connection()

        try:
            if conn:                
                seoul_tz = timezone('Asia/Seoul')
                now = datetime.now(seoul_tz)
                start_now = now - timedelta(weeks=4) - timedelta(hours=60)
                str_start_now = start_now.strftime("%Y-%m-%d %H")

                with conn.cursor() as cursor:
                    sql = (
                        "SELECT * FROM gpt_signal "
                        "WHERE (`signal_data` = 'S' OR `signal_data` = 'L') "
                        f"AND datetime >= '{str_start_now}' "
                        f"ORDER BY `datetime` DESC {'LIMIT ' + str(limit) if limit != 0 else ''};"
                    )

                    cursor.execute(sql)
                    result = cursor.fetchall()
                    df = pd.DataFrame(result)

                    # datetime 컬럼을 '년-월-일 시' 기준 timestamp로 변환 (KST 기준)
                    if 'datetime' in df.columns:
                        df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
                        kst = pytz.timezone('Asia/Seoul')
                        df['datetime'] = df['datetime'].apply(
                            lambda x: int(kst.localize(x.replace(minute=0, second=0, microsecond=0)).timestamp())
                            if pd.notnull(x) else None
                        )

                    self.return_dict_data = {
                        "results": df.to_dict(orient="records"),
                        "reCode": 0,
                        "message": "Success"
                    }
                    self.status_code = 200
            else:
                self.return_dict_data = {
                    "results": [],
                    "reCode": 1,
                    "message": "Connection Failed"
                }
                self.status_code = 500

        except Exception as e:
            print(e)
            self.return_dict_data = {
                "results": [],
                "reCode": 1,
                "message": "Server Error"
            }
            self.status_code = 500
# a=MySQLAdapter()
# a.get_signal()
    



    


