import hashlib
import hmac
import time
from decimal import Decimal
from requests import get, post, delete


class BinanceClient:
    def __init__(self, access_key: str, secret_key: str) -> None:
        self.FUTURES_BASE_ENDPOINT = 'https://fapi.binance.com'
        self.SPOT_BASE_ENDPOINT = 'https://api.binance.com'

        self.access_key = access_key
        self.secret_key = secret_key
        self.headers = {'X-MBX-APIKEY': self.access_key}
        
        # Message
        self.send_error = ''
        self.symbol_list = ['USDT', 'BTC', 'ETH', 'XRP', 'BNB', 'SOL',
                            'DOGE', 'ADA', 'TRX', 'LINK', 'AVAX',
                            'MAGIC', 'ENA', 'BIGTIME', 'KAITO', 'TRUMP', 
                            'PNUT', 'PENGU', 'BIO', 'NEIRO', 'CYBER']

    # Endpoint Join
    def get_joined_futures_endpoint_(self, endpoint: str) -> str:
        t = (self.FUTURES_BASE_ENDPOINT, endpoint)
        return ''.join(t)
    
    # Endpoint Join
    def get_joined_spot_endpoint_(self, endpoint: str) -> str:
        t = (self.SPOT_BASE_ENDPOINT, endpoint)
        return ''.join(t)
    
    # GET Time /fapi/v1/time 
    def get_binance_server_time(self) -> str:
        server_time = 0
        try:
            url = self.get_joined_futures_endpoint_('/fapi/v1/time')
            resp_json = get(url).json()

            # Too Many requests : Sleep
            if 'code' in resp_json:
                if resp_json['code'] == -1003:
                    self.send_error += f'Binance Too many requests'
                    time.sleep(60)
                elif resp_json['code'] == -1008:
                    self.send_error += f'Binance requests overloaded'
                    time.sleep(10)
            else:
                server_time = resp_json['serverTime']

        except Exception as e:
            if 'resp_json' in locals():
                self.send_error += f'Binance serverTime Error : {e}\n{resp_json}\n'
            else:
                self.send_error += f'Binance serverTime Error : {e}\n'

        return server_time
    
    # GET Signature
    def make_signed_params(self, params: dict = {}) -> dict:
        params['timestamp'] = self.get_binance_server_time()
        query_string = '&'.join([f'{k}={v}' for k, v in params.items()])

        signature = hmac.new(self.secret_key.encode('utf-8'),
                             query_string.encode('utf-8'),
                             hashlib.sha256).hexdigest()
        params['signature'] = signature

        return params
    
    # GET Balance /fapi/v2/balance = Weight: 5
    def get_balance(self, asset: str = 'USDT') -> dict:
        try:
            url = self.get_joined_futures_endpoint_('/fapi/v2/balance')
            params = {'recvWindow': 5000}

            res = get(url, params=self.make_signed_params(params), headers=self.headers)
            balance = res.json()

            for asset_balance in balance:
                if asset_balance['asset'] == asset:
                    return asset_balance
        except Exception as e:
            if 'balance' in locals():
                self.send_error += f'Binance Balance Error : {e}\n{balance}\n'
            else:
                self.send_error += f'Binance Balance Error : {e}\n'

        return dict()
    
    # GET Position List /fapi/v2/positionRisk = Weight: 5
    def get_open_position_list(self, symbol: str = None) -> list:
        open_position_list = list()
        try:
            url = self.get_joined_futures_endpoint_('/fapi/v2/positionRisk')
            params = dict(symbol=symbol) if symbol else dict()
                
            resp_json = get(url, params=self.make_signed_params(params), headers=self.headers).json()

            open_position_list = [position for position in resp_json if float(position['positionAmt']) != 0]
            
        except Exception as e:
            if 'resp_json' in locals():
                self.send_error += f'Binance get_open_position_list Error : {e}\n{resp_json}\n'
            else:
                self.send_error += f'Binance get_open_position_list Error : {e}\n'

        return open_position_list

    # GET Order History /fapi/v1/userTrades = Weight: 5
    def get_order_history(self, symbol: str, strat_time: int, end_time: int) -> list:
        order_history = list()
        try:
            url = self.get_joined_futures_endpoint_('/fapi/v1/userTrades') 
            params = dict(symbol=symbol, startTime=strat_time, endTime=end_time) if symbol else dict()
                
            resp_json = get(url, params=self.make_signed_params(params), headers=self.headers).json()            
            order_history = resp_json

            # Log Check
            if resp_json:
                if 'realizedPnl' not in resp_json[0]:
                    self.send_error += f'Binance order_history Error : {resp_json}\n'
            
        except Exception as e:
            print(e)
            if 'resp_json' in locals():
                self.send_error += f'Binance order_history Error : {e}\n{resp_json}\n'
            else:
                self.send_error += f'Binance order_history Error : {e}\n'

        return order_history

    # GET SPOT Balance
    def get_spot_balance(self) -> Decimal:
        try:
            spot_balance = Decimal('0')

            url = self.get_joined_spot_endpoint_('/api/v3/account')
            params = {'recvWindow' : 5000}

            res = get(url, params=self.make_signed_params(params), headers=self.headers)
            balance = res.json()
            
            if 'balances' in balance:
                for asset_balance in balance['balances']:
                    if asset_balance['asset'] == 'USDT':
                        spot_balance += Decimal(asset_balance['free'])
                    elif asset_balance['asset'] in self.symbol_list:
                        spot_balance += Decimal(asset_balance['free']) * \
                            self._get_current_price(f'{asset_balance['asset']}USDT')
                        

        except Exception as e:
            if 'balance' in locals():
                self.send_error += f'Binance Balance Error : {e}\n{balance}\n'
            else:
                self.send_error += f'Binance Balance Error : {e}\n'

        return spot_balance

    # GET Current Price /api/v3/ticker/price = Weight: 0
    def _get_current_price(self, symbol: str) -> Decimal:
        try:
            return_data = Decimal('0')

            url = self.get_joined_spot_endpoint_(f'/api/v3/ticker/price?symbol={symbol}')
            resp_json = get(url, headers=self.headers).json()
            return_data = Decimal(resp_json['price']) if 'price' in resp_json else Decimal('0')
        except Exception as e:
            if 'return_data' in locals():
                self.send_error += f'Binance get_current_price Error : {e}\n{return_data}\n'
            else:
                self.send_error += f'Binance get_current_price Error : {e}\n'
        
        return return_data
    
    
    
    # GET Position List /fapi/v2/positionRisk = Weight: 5
    def get_trade_list(self, symbol: str, strat_time: int) -> list:
        open_position_list = list()
        try:
            url = self.get_joined_futures_endpoint_('/fapi/v1/userTrades')
            # params = dict(symbol=symbol, startTime=strat_time, endTime=end_time) if symbol else dict()
            params = dict(symbol=symbol, startTime=strat_time) if symbol else dict()
            
            resp_json = get(url, params=self.make_signed_params(params), headers=self.headers).json()
           
           
            
        except Exception as e:
            if 'resp_json' in locals():
                self.send_error += f'Binance get_open_position_list Error : {e}\n{resp_json}\n'
            else:
                self.send_error += f'Binance get_open_position_list Error : {e}\n'

        return resp_json
    

