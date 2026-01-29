###  Y/M/D 2023/07/25_Mia_lzy
###  This function is to calculate day length.

import math
import datetime

def Doy(date):
    '''

    :param date: 日期，格式为月/日/年，如12/23/2023
    :return:
        doy: 一年中的第几天，day of year, 如1月1日，doy=1
    '''
    year = int(date.split('/')[2])
    month = int(date.split('/')[0])
    day = int(date.split('/')[1])
    date = datetime.date(year, month, day)
    return int(date.strftime('%j'))

# print("day_of_year = ", doy_sowdate)

def DayLength (date, latitude):
    '''

    :param date: 日期，格式为月/日/年，如12/23/2023
    :param latitude: 纬度，单位为°
    :return:
        day_length: 一天中日出-日落的时间，即日长，单位为h
    '''
    ### calculate day_of_year
    day_of_year = Doy(date)
    # print("day_of_year = ", day_of_year)
    # print(type(day_of_year))
    # print("latitude = ", latitude)


    ### calculate day length
    RAD = math.pi/180.0
    DEC = -math.asin(math.sin(23.45 * RAD) * math.cos(2.0 * math.pi * (day_of_year + 10.0) / 365.0))
    dSINLD = math.sin(RAD * latitude) * math.sin(DEC)
    dCOSLD = math.cos(RAD * latitude) * math.cos(DEC)
    if (dCOSLD == 0.0):
        dCOSLD = 0.001
    SSCC = dSINLD / dCOSLD
    day_length = 12.0 * (1.0 + 2.0 * math.asin(SSCC) / math.pi)
    return day_length

if __name__ == "__main__":
    # DayLength('20230726', 0)

    import pandas as pd
    filedata = pd.read_csv('D:/Mia/weather.csv',encoding='ANSI')  ### The format of this file is 'ANSI', and we can check it by opening this file in notepad.
    # print(filedata)
    date = filedata['date']
    # print(date[0])
    dl = DayLength(date[0], 20)
    # print(dl)
    dl2 = DayLength('1/1/1981', 35.3)
    print(dl2)







    ###  calculate day of year
    # import time
    # localtime = time.localtime(time.time())
    # print(localtime)
    # print(localtime[7])
    # print(localtime.tm_yday)  ##日序
    # print(time.time())