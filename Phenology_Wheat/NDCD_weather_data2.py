import pandas as pd
import numpy as np

# data = pd.read_table('D:/Mia/582510-99999-2006',header=None)
# data = pd.read_table('D:/Mia/507450-99999-2020',header=None)
# data = pd.read_table('D:/Mia/547150-99999-2003',header=None)
# data = pd.read_table('D:/Mia/547150-99999-2003',header=None)

import os
import pandas as pd
# 获取当前文件所在的文件夹路径
current_folder = os.path.dirname(os.path.abspath(__file__))
# 构建csv文件的路径
file_path_data = os.path.join(current_folder, '547150-99999-2003')
data = pd.read_table(file_path_data, header=None)





'''
原始数据中以空格分隔的12列数据，分别为：
年、月、日、小时、温度、露点温度、气压、风向、风速、云量、1小时降雨量和6小时降雨量。
'''
# 构建空列表用于存放提取出来的各列数据
data_list = []
for line in data.values:
    line_temp = [int(x) for x in line[0].split(' ') if x != '']
    data_list.append(line_temp)


df = pd.DataFrame(data_list,columns=['年','月','日','小时','温度','露点温度','气压','风向','风速','云量','1小时雨量','6小时雨量'])


# 对数据中-9999的缺失值进行NaN替换
df = df.replace(-9999,np.nan)
# 数据说明文档中表示原始数据中温度、露点温度、气压、风速、降雨量的换算系数为10，所以要对原始数据中的对应数据除以10，进行换算。
df['温度'] = df['温度']/10
df['露点温度'] = df['露点温度']/10
df['气压'] = df['气压']/10
df['风速'] = df['风速']/10
df['1小时雨量'] = df['1小时雨量']/10
df['6小时雨量'] = df['6小时雨量']/10
# 为了便于后续重采样分析数据，给数据增加一个DataFrame列
df['Date'] = pd.PeriodIndex(year=df['年'],month=df['月'],day=df['日'],hour=df['小时'],freq='H')
df = df.set_index(df['Date'])
df.drop(columns= 'Date',inplace=True)
print(df)

# 保存为同名excel
# df.to_excel('D:/Mia/582510-99999-2006-0.xlsx')
# df.to_excel('D:/Mia/507450-99999-2020-0.xlsx')
# df.to_excel('D:/Mia/547150-99999-2003-0.xlsx')
output_excel_path = os.path.join(current_folder, '547150-99999-2003-0.xlsx')
df.to_excel(output_excel_path, index=True)










# import pandas
# import pandas as pd
# data1=pd.read_excel('D:/Mia/582510-99999-2006-0.xlsx', usecols=['Date','温度'])
# data1=pd.read_excel('D:/Mia/507450-99999-2020-0.xlsx', usecols=['Date','温度'])
# data1=pd.read_excel('D:/Mia/547150-99999-2003-0.xlsx', usecols=['Date','温度'])
excel_file_path_data1 = os.path.join(current_folder, '547150-99999-2003-0.xlsx')
data1 = pd.read_excel(excel_file_path_data1, usecols=['Date','温度'])


data1['Date']=pd.to_datetime(data1['Date'])
data1=data1.set_index('Date')
T1_mean = data1.resample('d').mean() #mean取日均温，若处理降雨数据则为sum，日总降雨量
T1_max = data1.resample('d').max() #max取日最高温
T1_min = data1.resample('d').min()  #min取日最低温



# data2=pd.read_excel('D:/Mia/582510-99999-2006-0.xlsx', usecols=['Date','6小时雨量'])
# data2=pd.read_excel('D:/Mia/507450-99999-2020-0.xlsx', usecols=['Date','6小时雨量'])
# data2=pd.read_excel('D:/Mia/547150-99999-2003-0.xlsx', usecols=['Date','6小时雨量'])
excel_file_path_data2 = os.path.join(current_folder, '547150-99999-2003-0.xlsx')
data2 = pd.read_excel(excel_file_path_data2, usecols=['Date','6小时雨量'])


data2['Date']=pd.to_datetime(data2['Date'])
data2=data2.set_index('Date')
T1_rain = data2.resample('d').sum()  #sum日总降雨量
# T1_rain_f = []
for i in range(len(T1_rain['6小时雨量'])):
    # print(i)
    # when precipitation < 0, means that this value is wrong, and change it to 0.
    if T1_rain['6小时雨量'][i] < 0:
        T1_rain['6小时雨量'][i] = 0



daily_T1 = pd.concat([T1_mean,T1_max,T1_min,T1_rain],axis=1)
daily_T1.columns = ['T1_mean', 'T1_max', 'T1_min', 'T1_rain']  ###设置列名
print(daily_T1)




# data2=pd.read_excel('F:/NOAA_NCDC_2021/2021download/578660-99999-2021.xlsx',usecols=['Date','温度'])
# data2['Date']=pd.to_datetime(data2['Date'])
# data2=data2.set_index('Date')
# T2_mean = data2.resample('d').mean()
# T2_max = data2.resample('d').max()
# T2_min = data2.resample('d').min()
# daily_T2 = pd.concat([T2_mean,T2_max,T2_min])
# print(daily_T2)
# data3=pd.read_excel('F:/NOAA_NCDC_2021/2021download/579720-99999-2021.xlsx',usecols=['Date','温度'])
# data3['Date']=pd.to_datetime(data3['Date'])
# data3=data3.set_index('Date')
# T3_mean = data3.resample('d').mean()
# T3_max = data3.resample('d').max()
# T3_min = data3.resample('d').min()
# daily_T3 = pd.concat([T3_mean,T3_max,T3_min])
# print(daily_T3)
#将excel写入对象writer
# writer = pd.ExcelWriter(r"D:/Mia/582510-99999-2006-2.xlsx", engine='xlsxwriter')
# 分别将表T1、T2、T3写入Excel中的sheet1、sheet2、sheet3
# 命名为daily_T1、daily_T2、daily_T3
# daily_T1.to_excel(r"D:/Mia/582510-99999-2006-2.xlsx", sheet_name='daily_T1')
# daily_T1.to_excel(r"D:/Mia/507450-99999-2020-2.xlsx", sheet_name='daily_T1')
# daily_T1.to_excel(r"D:/Mia/547150-99999-2003-0.xlsx", sheet_name='daily_T1')
output_excel_path_ = os.path.join(current_folder, '547150-99999-2003-0.xlsx')
daily_T1.to_excel(output_excel_path_, index=True, sheet_name='daily_T1')



# daily_T2.to_excel(writer, sheet_name='daily_T2')
# daily_T3.to_excel(writer, sheet_name='daily_T3')
# 保存读写的内容
# writer.save()
