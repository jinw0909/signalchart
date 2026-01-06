from starlette.config import Config
from sqlalchemy import create_engine, Table
from sqlalchemy.orm import declarative_base


# 환경 변수 파일 관리
config = Config(".env")

# Table 모델 선언
metaData = declarative_base().metadata
metaData2 = declarative_base().metadata

# 데이터베이스 접속 엔진 생성
sql_view = f"mysql+mysqldb://{config.get('USER_NAME')}:{config.get('PASSWORD')}@" + \
           f"{config.get('HOST')}:{config.get('port')}/{config.get('DBNAME')}"
engine = create_engine(sql_view, echo=False)

sql_view2 = f"mysql+mysqldb://{config.get('USER_NAME2')}:{config.get('PASSWORD2')}@" + \
            f"{config.get('HOST2')}:{config.get('port')}/{config.get('DBNAME2')}"
engine2 = create_engine(sql_view2, echo=False)

# EX Table 선언
ticker_list_table = Table('symbol_list', metaData, autoload_with=engine)
test_signal_table = Table('test_signal', metaData, autoload_with=engine)
now_custom_heikin_table = Table('now_custom_heikin', metaData, autoload_with=engine)
custom_heikin_table = Table('custom_heikin', metaData, autoload_with=engine)
b_ticker_price_table=Table('b_ticker_price_1h', metaData, autoload_with=engine)
now_b_ticker_price_table=Table('now_b_ticker_price_1h', metaData, autoload_with=engine)
ex_signal_data_table=Table('signal_data', metaData, autoload_with=engine)
now_ex_signal_data_table=Table('now_signal_data', metaData, autoload_with=engine)
trend_line_table=Table('trend_line', metaData, autoload_with=engine)
final_signal_data_count_table=Table('final_signal_data_count', metaData, autoload_with=engine)
smart_chart_table=Table('smart_chart', metaData, autoload_with=engine)
now_smart_chart_table=Table('now_smart_chart', metaData, autoload_with=engine)


# Signal Table 선언
ichimoku_data=Table('sibaginu', metaData, autoload_with=engine2)
gpt_signal_data=Table('gpt_signal', metaData, autoload_with=engine2)
all_signal_data=Table('all_signal', metaData, autoload_with=engine2)
deep_signal1_data =Table('deep_signal1',metaData,autload_with=engine2)
all_12h_signal=Table('all_12h_signal', metaData, autoload_with=engine2)
all_1d_signal=Table('all_1d_signal', metaData, autoload_with=engine2)
all_6h_signal=Table('all_6h_signal', metaData, autoload_with=engine2)
cross_line=Table('cross_line', metaData, autoload_with=engine2)
b_ticker_price_4h_table = Table('b_ticker_price_4h', metaData, autoload_with=engine2)
b_ticker_price_6h_table = Table('b_ticker_price_6h', metaData, autoload_with=engine2)
b_ticker_price_12h_table = Table('b_ticker_price_12h', metaData, autoload_with=engine2)
b_ticker_price_1d_table = Table('b_ticker_price_1d', metaData, autoload_with=engine2)
cross_signal_table = Table('cross_signal', metaData, autoload_with=engine2)

b_ticker_price_table1=Table('b_ticker_price_1h', metaData, autoload_with=engine2)
now_b_ticker_price_table1=Table('now_b_ticker_price_1h', metaData, autoload_with=engine2)

signal_data =  Table('signal_data', metaData, autoload_with=engine2)
now_signal_data =  Table('now_signal_data', metaData, autoload_with=engine2)

signal_data1 =  Table('signal_data1', metaData, autoload_with=engine2)
now_signal_data1 =  Table('now_signal_data1', metaData, autoload_with=engine2)
b_ticker_price_table2=Table('b_ticker_price_1h_1', metaData, autoload_with=engine2)
now_b_ticker_price_table2=Table('now_b_ticker_price_1h_1', metaData, autoload_with=engine2)



signal_data3 =  Table('signal_data2', metaData, autoload_with=engine2)
now_signal_data3 =  Table('now_signal_data2', metaData, autoload_with=engine2)
b_ticker_price_table3=Table('b_ticker_price_1h_2', metaData, autoload_with=engine2)
now_b_ticker_price_table3=Table('now_b_ticker_price_1h_2', metaData, autoload_with=engine2)




signal_data4 =  Table('signal_data_tma', metaData, autoload_with=engine2)
now_signal_data4 =  Table('now_signal_data_tma', metaData, autoload_with=engine2)
b_ticker_price_table4=Table('b_ticker_price_1h_tma', metaData, autoload_with=engine2)
now_b_ticker_price_table4=Table('now_b_ticker_price_1h_tma', metaData, autoload_with=engine2)


signal_data5 =  Table('signal_data_tema', metaData, autoload_with=engine2)
now_signal_data5 =  Table('now_signal_data_tema', metaData, autoload_with=engine2)
b_ticker_price_table5=Table('b_ticker_price_1h_tema', metaData, autoload_with=engine2)
now_b_ticker_price_table5=Table('now_b_ticker_price_1h_tema', metaData, autoload_with=engine2)



signal_data6 =  Table('signal_data_dema', metaData, autoload_with=engine2)
now_signal_data6 =  Table('now_signal_data_dema', metaData, autoload_with=engine2)
b_ticker_price_table6=Table('b_ticker_price_1h_dema', metaData, autoload_with=engine2)
now_b_ticker_price_table6=Table('now_b_ticker_price_1h_dema', metaData, autoload_with=engine2)



signal_data7 =  Table('signal_data_test', metaData, autoload_with=engine2)
now_signal_data7 =  Table('now_signal_data_test', metaData, autoload_with=engine2)

signal_data8 =  Table('signal_data_og', metaData, autoload_with=engine2)
now_signal_data8 =  Table('now_signal_data_og', metaData, autoload_with=engine2)

signal_data9 =  Table('signal_data_test_rm', metaData, autoload_with=engine2)
now_signal_data9 =  Table('now_signal_data_test_rm', metaData, autoload_with=engine2)
signal_data10 =  Table('signal_data_og_rm', metaData, autoload_with=engine2)
now_signal_data10 =  Table('now_signal_data_og_rm', metaData, autoload_with=engine2)



signal_data11 =  Table('signal_data_8h_rm', metaData, autoload_with=engine2)
now_signal_data11 =  Table('now_signal_data_8h_rm', metaData, autoload_with=engine2)
signal_data12 =  Table('signal_data_8h', metaData, autoload_with=engine2)
now_signal_data12 =  Table('now_signal_data_8h', metaData, autoload_with=engine2)



signal_data13 =  Table('signal_data_og_8h_rm', metaData, autoload_with=engine2)
now_signal_data13 =  Table('now_signal_data_og_8h_rm', metaData, autoload_with=engine2)
signal_data14 =  Table('signal_data_og_8h', metaData, autoload_with=engine2)
now_signal_data14 =  Table('now_signal_data_og_8h', metaData, autoload_with=engine2)


ticker_list_table1 =  Table('ticker_list', metaData, autoload_with=engine2)



now_b_ticker_price_1h_test =  Table('now_b_ticker_price_1h_test', metaData, autoload_with=engine2)
b_ticker_price_1h_test =  Table('b_ticker_price_1h_test', metaData, autoload_with=engine2)


now_rma_signal_rm =  Table('now_rma_signal_rm', metaData, autoload_with=engine2)
rma_signal_rm =  Table('rma_signal_rm', metaData, autoload_with=engine2)

sibaginu_table = Table('sibaginu', metaData, autoload_with=engine2)
angle_signal_table = Table('angle_signal', metaData, autoload_with=engine2)
test_line_table = Table('test_line', metaData, autoload_with=engine2)
symbol_sideways_table = Table('symbol_sideways', metaData, autoload_with=engine2)
arrangement_table = Table('arrangement', metaData, autoload_with=engine2)
long_short_rate_table = Table('long_short_rate', metaData, autoload_with=engine2)