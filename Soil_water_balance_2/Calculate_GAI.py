###  Y/M/D 2023/08/03_Mia_lzy
###  This function is to calculate GAI, green area index.
import numpy as np
import pandas as pd
import Temperature_3_hours

###  Y/M/D 2023/08/03_Mia_lzy
###  This function is to calculate assimilate patitioning.

import math


def GAI(PDT, HI, TBiomass, SLA, WEATHER, WDF=1):
    '''
    :param PDT: Physiological Development Time, 生理发育时间, 单位为d
    :param HI: Harvest Index, 收获指数, 无量纲
    :param TBiomass: Total Biomass, 总生物量(干重), 单位为 kg 干物质/ha/d
    :param SLA: Specific leaf area, 比叶面积, 单位为ha/kg, 一般小麦的SLA为0.002-0.003
    :param WEATHER: 气象文件, 用到了 Tmax, Tmin, 单位为℃
    :param WDF: water deficit factor, 水分胁迫因子，无量纲
    :return:
        GAI, green area index, 绿色面积指数，无量纲
        TOPSF_times_WSP, 水分胁迫因子×穗部生物量（干重），单位为 kg 干物质/ha/d
        ROOTWT, 根部生物量（干重），单位为 kg 干物质/ha/d
        LAI, leaf area index, 叶面积指数，无量纲
        ATOPWT, actual top biomass, 实际地上部生物量（干重），单位为 kg 干物质/ha/d
        WLVG, leaf biomass, 叶片生物量（干重），单位为 kg 干物质/ha/d
        WST, stem biomass, 茎秆生物量（干重），单位为 kg 干物质/ha/d
        WSP, spike biomass, 穗部生物量（干重），单位为 kg 干物质/ha/d
    '''

    Tmax = WEATHER['Tmax']
    Tmin = WEATHER['Tmin']
    T = Temperature_3_hours.Temperature_3_hours(Tmin, Tmax)  # calculate 3-hours temperature

    ### assimaltion partition and LAI
    PIS = 0.8819 / (1 + 1.215 * math.exp(-0.047 * PDT))  # above-ground partitioning efficient for wheat
    # PIS = -8.42 * 10**(-5) * PDT**2 + 0.01 * PDT + 0.63   # above-ground partitioning efficient for rice
    PIR = 1 - PIS  # under-ground partitioning efficient

    PILVG = 0.809 / (1 + 51.4 * math.exp(
        -0.112 * (56 - PDT)))  # partition for leaves from above-ground partitioning for wheat  从小麦的地上分区到叶片分区
    if PDT >= 7.4:  # partition for panicles from above-ground partitioning for wheat
        PISP = (0.11 + HI) * (math.sin((PDT - 7.4) / 46.6 * math.pi / 2)) ** (
                    4 + HI)  # HI, a input parameter, means harvest index.
    if PDT < 7.4:
        PISP = 0

    # if PDT < 26:
    #     PILVG = 0.54 - 0.0046 * PDT # partition for leaves from above-ground partitioning for rice
    # if PDT >= 26:
    #     PILVG = 1.4532 * math.exp(-0.0492*PDT)
    #
    # PPIP = HI/0.87  #潜在穗分配指数
    # if PDT >= 24:   # partition for panicles from above-ground partitioning for rice
    #     PISP = PPIP * (1/(1+math.exp(-0.2804*(PDT-39))))  # HI, a input parameter, means harvest index.
    # if PDT < 24:
    #     PISP = 0

    PIST = 1 - PILVG - PISP

    TOPWT = TBiomass * PIS  # above-ground assimilate
    ROOTWT = TBiomass * PIR  # under-ground assimilate
    # print('TOPWT = ', TOPWT)

    # WDF = 1  ### water deficiency factor. ????????????? assumed that water do not affct the accumulation for above-ground assimilate
    ATOPWT = WDF * TOPWT

    WLVG = ATOPWT * PILVG  # leaf assimilate  叶同化
    WST = ATOPWT * PIST
    WSP = ATOPWT * PISP

    LAI = WLVG * SLA  # SLA means Specific Leaf Area.
    # print('LAI = ',LAI)
    global EAI
    global EAITF

    T8_mean = np.mean(T)  # T means 8 hours temperature
    if T8_mean <= 10:
        EAITF = 0.03  # EAITF means that temperature affect EAI.
    if T8_mean > 10 and T8_mean <= 15:
        EAITF = 0.03 + 0.002 * (T8_mean - 10)
    if T8_mean > 15 and T8_mean <= 30:
        EAITF = 0.04 + (T8_mean - 15) / 300

    if PDT < 0:
        print('error: PDT<0')
    if PDT >= 0 and PDT < 27:
        EAI = 0  # before heanding, EAI = 0
    if PDT >= 27 and PDT <= 39:  # 27, 39, 56 means start heading, filling and maturing respectively  开始发芽，抽条，成熟
        SSA = 5.7 * (10 ** -5)  # SSA ia a constant, and this value is from LiuTiemei's dissertation.
        EAI = WSP * SSA  # SSA means Specific spike Area. EAI means ear area index.
    if PDT > 39 and PDT <= 56:
        EAI = EAI * (1 - EAITF)  # EAITF means that temperature affect EAI.
    GAI = LAI + EAI  ######???????????? before this line, GAI has not defined.

    TOPSF = ATOPWT / TOPWT
    # print('TOPSF = ', TOPSF)

    TOPSF_times_WSP = TOPSF * WSP

    return GAI, TOPSF_times_WSP, ROOTWT, LAI, ATOPWT, WLVG, WST, WSP


if __name__ == "__main__":
    ###  input weather data
    # weather = pd.read_csv('D:/Mia/weather.csv',encoding='ANSI')
    # print(len(weather_data))
    # print(filedata)

    ###  input management data
    # management = pd.read_csv('D:/Mia/management.csv',encoding='ANSI')

    para = {'TS': 1, 'PS': 0.00, 'PVT': 20, 'IE': 0.8, 'FDF': 0.8, 'PLMX': 50, 'SLA': 0.0030}
    # PLMX = 50, means the maximum photosynthetic rate, and this value is from LiuTiemei's dissertation.
    # 表示最大光合速率，该值来自刘铁梅的论文。
    # SLA = 0.0030, means Specific Leaf Area, and the range of it is [0.0020,0.0045]
    # print(para_dict['TS'])
    SLA = para['SLA']
    HI = 0.40  # HI, a input parameter. HI = 0.35/0.40/0.45
    Tmin = 20
    Tmax = 30
    WEATHER = {'Tmax': Tmax, 'Tmin': Tmin}

    PDT = 39  # heading
    TBiomass = 12000  # biomass of corn  玉米生物量

    a = GAI(PDT, HI, TBiomass, SLA, WEATHER)
    print(a)
