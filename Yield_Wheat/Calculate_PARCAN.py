###  Y/M/D 2023/08/02_Mia_lzy
###  This function is to calculate PARCAN, photosynthetically active radiation at canopy.

import math

from Phenology_Wheat import DayLength

###  Calculate PARCAN, its unit is J/m^2/s, photosynthetically active radiation at canopy.
def PARCAN(latitude,dSUNH,DL,doy):
    '''

    :param latitude: 纬度，单位为°
    :param dSUNH: 日照时数，h
    :param DL: 每日的日长，单位为h，通过DayLength函数计算得到
    :param doy: doy表示日序，day of year, 如1月1日一年中的第1天，doy=1
    :return:
        PARCAN, 冠层有效光合辐射
    '''
    RAD = math.pi / 180.0
    DEC = -math.asin(math.sin(23.45 * RAD) * math.cos(2.0 * math.pi * (doy + 10.0) / 365.0))  # solar declination
    SSIN = math.sin(latitude * math.pi / 180) * math.sin(DEC)
    CCOS = math.cos(latitude * math.pi / 180) * math.cos(DEC)
    SSCC = SSIN / CCOS
    RDN = SSIN + 24 * CCOS * (1 - SSCC ** 2) ** 0.5 / (DL * math.pi)
    SC = 1395  # SC is solar constant
    PAR = 0.5 * RDN * (SC * (1 + 0.033 * math.cos(2 * math.pi * doy / 365)))  # calculate PAR, photosynthetically active radiation,光合有效辐射，（J/m2/s）
    # PAR = 0.5 * RDN * (SC * (3600 * 24/10**6) * (1 + 0.033 * math.cos(2 * math.pi * doy / 365)))  # calculate PAR, photosynthetically active radiation
    PARCAN = PAR * (0.25 + 0.45 * dSUNH / DL)  # dSUNH is input data of weather for actural sunlight hour.  from the book，冠层顶部（距离地面1.5米）光合有效辐射，（J/m2/s）
    # PARCAN = PAR * (0.23 + 0.48 * dSUNH / DL)  # from Liu's dissertation

    # DL2 = 12 * (1+2*math.asin(SSCC)/math.pi) + 40/60
    # print('DL2 = ', DL2)
    # print('RDN = ', RDN)
    # print('PAR = ', PAR)
    # print('PARCAN = ', PARCAN)
    return PARCAN


if __name__ == "__main__":
    import pandas as pd
    # weather = pd.read_csv('D:/Mia/weather.csv',encoding='ANSI')  ### The format of this file is 'ANSI', and we can check it by opening this file in notepad.
    # # weather = pd.read_csv('D:/Mia/Dalby.csv',encoding='ANSI')
    # management = pd.read_csv('D:/Mia/management.csv',encoding='ANSI')
    #
    # date = weather['date'][0]
    # dSUNH = weather['SH'][0]
    # latitude = management['latitude'][0]
    #
    # DL = DayLength.DayLength(date, 30)
    # doy = DayLength.Doy(date)


    latitude = 35.3
    dSUNH = 8
    DL = 9.66719602941286
    doy = 1

    PARCAN = PARCAN(latitude, dSUNH, DL, doy)
    print('PARCAN = ', PARCAN)