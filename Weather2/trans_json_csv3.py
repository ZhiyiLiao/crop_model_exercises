###  Y/M/D 2024/3/1_Mia_lzy
###  从传感器获取气象数据, 需要先运行get_weather.py 得到json格式气象数据作为输入，如res_202311.json。
###  增加获取传感器中的LUX这一气象指标，将LUX转换为日照时数。

import json
import pandas as pd
import numpy as np
from datetime import datetime
import os


if __name__ == '__main__':

    #######################################################
    ### 第一步 将获取的室外气象站的json格式气象数据转换为csv格式  ###
    #######################################################

    current_folder = os.path.dirname(os.path.abspath(__file__))
    # print(current_folder)
    filename = os.path.join(current_folder, "res_202311.json")
    with open(filename, 'r') as json_file:
    # with open('D:/Mia/res_202311.json', 'r') as json_file:
        data = json.load(json_file)

    line = data['data']
    hour = []
    tem = []
    rain = []
    lux = []
    hum = []
    pre = []
    data2 = {'hour':hour,'tem':tem,'rain':rain,'lux':lux,'hum':hum,'pre':pre}

    for i in range(0,len(data['data'])):
        hour.append(line[i]['HOUR'])
        tem.append(line[i]['TEMPERATURE'])
        rain.append(line[i]['RAINFALL'])
        lux.append(line[i]['LUX'])
        hum.append(line[i]['HUMIDITY'])
        pre.append(line[i]['PRESSURE'])
    df = pd.DataFrame(data2)
    print(df)
    # df.to_csv('D:/Mia/weather_202311_0.csv')


    #######################################################
    ### 第二步 对原始数据的日期格式进行修改                   ####
    ###       将转换得到的csv格式中逐小时的数据，转换为每天的数据 ###
    #######################################################
    # 对数据中-9999的缺失值进行NaN替换
    df = df.replace(-9999,np.nan)
    def convert_date_format(date_str):
        date_object = datetime.strptime(date_str, '%Y-%m-%d %H')
        formatted_date_str = date_object.strftime('%Y-%m-%d %H:%M')
        return formatted_date_str
    # date_column = ["2023-11-01 00", "2023-11-02 01", "2023-11-03 02"]
    date_column = df['hour']
    # formatted_dates = pd.Series(date_column).apply(convert_date_format)
    df['Date'] = pd.Series(date_column).apply(convert_date_format)


    ########################
    ### 第三步 处理温度数据 ####
    ########################
    # data1=pd.read_excel('D:/Mia/export_202311301646_3.xlsx',usecols=['Date','tem'])
    # data1=pd.read_excel('D:/Mia/weather_202311_1.xlsx',usecols=['Date','tem'])
    data1 = df[['Date','tem']]
    data1['Date']=pd.to_datetime(data1['Date'])
    data1=data1.set_index('Date')
    data1['tem'] = data1['tem'].astype(float)  ###字符串类型转换成浮点类型
    T1_mean = data1.resample('d').mean().round(1) #mean取日均温，若处理降雨数据则为sum，日总降雨量
    T1_max = data1.resample('d').max().round(1) #max取日最高温
    T1_min = data1.resample('d').min().round(1)  #min取日最低温
    T1_mean = T1_mean.rename(columns={'tem': 'Tmean'})
    T1_max = T1_max.rename(columns={'tem': 'Tmax'})
    T1_min = T1_min.rename(columns={'tem': 'Tmin'})


    ########################
    ### 第四步 处理降雨数据 ####
    ########################
    # data2=pd.read_excel('D:/Mia/export_202311301646_3.xlsx',usecols=['Date','rainfall'])
    # data2=pd.read_excel('D:/Mia/weather_202311_1.xlsx',usecols=['Date','rainfall'])
    data2 = df[['Date','rain']]
    data2['Date']=pd.to_datetime(data2['Date'])
    data2=data2.set_index('Date')
    data2['rain'] = data2['rain'].astype(float)  ###字符串类型转换成浮点类型
    T1_rain = data2.resample('d').sum().round(1) #sum日总降雨量
    for i in range(len(T1_rain['rain'])):  ###排除异常值
        # print(i)
        # when precipitation < 0, means that this value is wrong, and change it to 0.
        if T1_rain['rain'][i] < 0:
            T1_rain['rain'][i] = 0.0
    T1_rain = T1_rain.rename(columns={'rain': 'RAIN'})

    ########################
    ### 第五步 处理LUX数据 ####
    ########################
    data3 = df[['Date','lux']]
    data3['Date'] = pd.to_datetime(data3['Date']) # 假设data3是一个包含日期（Date）和逐小时照度值（lux）的数据框
    data3 = data3.set_index('Date') # 将日期列转换为Datetime类型，并设置为索引
    data3['lux'] = data3['lux'].astype(float)  ###字符串类型转换成浮点类型
    # 定义日照照度阈值
    sunlight_threshold = (120 / 0.51 * 54) / 1000  # 单位是klux
    # 根据照度阈值判断是否为日照，并统计逐日的日照时数
    data3['SH'] = data3['lux'] > sunlight_threshold   # 'SH' means 'Sunlight'.
    T1_daily_sunlight_hours = data3.resample('d')['SH'].sum()
    # 打印逐日的日照时数
    # print("逐日的日照时数:")
    # print(T1_daily_sunlight_hours)


    ########################
    ### 第六步 合并上述数据 ####
    ########################
    # daily_T1 = pd.concat([T1_mean,T1_max,T1_min,T1_rain],axis=1)
    daily_T1 = pd.concat([T1_max,T1_min,T1_rain, T1_daily_sunlight_hours],axis=1)
    # daily_T1['Date'] = pd.to_datetime(daily_T1['Date']).dt.strftime('%m/%d/%Y')
    daily_T1.index = daily_T1.index.strftime('%m/%d/%Y')
    daily_T1.index.name = 'date'
    print(daily_T1)

    # daily_T1.to_excel(r"D:/Mia/57278_2023_11_2.xlsx", sheet_name='daily_T1')
    output_csv_path = os.path.join(current_folder, '57278_2023_11.csv')
    daily_T1.to_csv(output_csv_path, index=True)
