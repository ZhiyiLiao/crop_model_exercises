###  Y/M/D 2024/3/1_Mia_lzy
###  从气象数据资料库中获取气象数据, 通过查找临近气象站的ID和年份找到对应的气象数据；如547150-99999-2003。
###  由于气象数据资料库中缺少【日照时数SH】或【太阳辐射有关的数据】这一指标，需要从在线数据库中获取；并进行数据的预处理得到，再手动增加。该数据的具体获取方式见【4_气象数据资源/NASA_辐射】文件夹。
import pandas as pd
import numpy as np
import os


if __name__ == '__main__':
#######################################################
### 第一步 从气象资料数据库中获取气象数据，并做预处理     #######
#######################################################

    # data = pd.read_table('D:/Mia/582510-99999-2006',header=None)
    # 获取当前文件所在的文件夹路径
    current_folder = os.path.dirname(os.path.abspath(__file__))
    file_path_data = os.path.join(current_folder, '547150-99999-2003')  # 构建csv文件的路径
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
    df['Date'] = df['Date'].dt.to_timestamp()


    ########################
    ### 第二步 处理温度数据 ####
    ########################
    data1 = df[['Date','温度']]
    data1['Date']=pd.to_datetime(data1['Date'])
    data1=data1.set_index('Date')
    T1_mean = data1.resample('d').mean() #mean取日均温，若处理降雨数据则为sum，日总降雨量
    T1_max = data1.resample('d').max() #max取日最高温
    T1_min = data1.resample('d').min()  #min取日最低温
    T1_mean = T1_mean.rename(columns={'温度': 'Tmean'})
    T1_max = T1_max.rename(columns={'温度': 'Tmax'})
    T1_min = T1_min.rename(columns={'温度': 'Tmin'})


    ########################
    ### 第三步 处理降雨数据 ####
    ########################
    data2 = df[['Date','6小时雨量']]
    data2['Date']=pd.to_datetime(data2['Date'])
    data2=data2.set_index('Date')
    T1_rain = data2.resample('d').sum()  #sum日总降雨量
    # T1_rain_f = []
    for i in range(len(T1_rain['6小时雨量'])):
        # print(i)
        # when precipitation < 0, means that this value is wrong, and change it to 0.
        if T1_rain['6小时雨量'][i] < 0:
            T1_rain['6小时雨量'][i] = 0
    T1_rain = T1_rain.rename(columns={'6小时雨量': 'RAIN'})


    ########################
    ### 第四步 合并上述数据 ####
    ########################
    # daily_T1 = pd.concat([T1_mean,T1_max,T1_min,T1_rain],axis=1)
    # daily_T1.columns = ['T1_mean', 'T1_max', 'T1_min', 'T1_rain']  ###设置列名
    daily_T1 = pd.concat([T1_max,T1_min,T1_rain],axis=1)
    daily_T1.index = daily_T1.index.strftime('%m/%d/%Y')
    daily_T1.index.name = 'date'
    print(daily_T1)
    # output_excel_path_ = os.path.join(current_folder, '547150-99999-2003.xlsx')
    output_excel_path = os.path.join(current_folder, '547150_2003.csv')
    daily_T1.to_csv(output_excel_path, index=True)
