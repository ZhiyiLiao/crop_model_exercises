###  Y/M/D 2023/10/07_Mia_lzy
###  This function is to calculate canopy photosynthetic.

import numpy as np
import math


def FDTGA(doy, DL, GAI, PARCAN, PLMX, latitude, PDT):
    '''

    :param doy: doy表示日序，day of year, 如1月1日一年中的第1天，doy=1
    :param DL: 每日的日长，单位为h，通过DayLength函数计算得到
    :param GAI: 绿色面积指数（叶面积指数+茎面积指数）
    :param PARCAN: 冠层光合有效辐射
    :param PLMX: 最大光合速率，品种参数
    :param latitude: 纬度，单位°
    :param WDF: water deficit factor, 水分胁迫因子，无量纲
    :param NDF: nitrogen deficit factor, 氮素胁迫因子，无量纲
    :return:
        FDTGA, 每日实际同化物
    '''
    # calculate canopy photosynthetic
    aa = -math.sin(math.radians(23.45)) * math.cos(
        math.radians(360 * (doy + 10) / 365))  # math. radians()   Convert degrees to radians
    # aa = math.sin(23.45) * math.cos(360 * (doy + 10) / 365)
    bb = (1 - aa ** 2) ** 0.5
    DISj = np.array([0.112702, 0.500000, 0.887298])
    th = 12 + 0.5 * DL * DISj
    # print('th = ', th)

    beta = []
    for thj in th:
        # beta = math.sin(math.pi/180 * latitude) * aa + math.cos(math.pi / 180 * latitude) * bb * math.cos(15*(th - 12))
        beta.append(math.sin(math.pi / 180 * latitude) * aa + math.cos(math.pi / 180 * latitude) * bb * math.cos(math.radians(15 * (thj - 12))))  # math. radians()   Convert degrees to radians
    beta = np.array(beta)
    # print('beta = ', beta)

    alfa = 0.2
    rho = (1 - (1 - alfa) ** 0.5) / (1 + (1 - alfa) ** 0.5) * (2 / (1 + 1.6 * beta))  # rho matrix 3*1
    # print('rho = ', rho)

    DISi = np.array([0.0469101, 0.2307534, 0.5000000, 0.7691465, 0.9530899])
    LGUSSi = DISi * GAI  # LGUSSi matrix 5*1

    k = 0.6  # k = 0.6 or k = 0.8 (determined by whether vertical leaf canopy or horizontal leaf canopy)
    ILai = []
    # ILai = PARCAN * (1 - rho) * k * math.exp(-k * LGUSSi)
    for rhok in rho:  # row = 3
        aaa = []
        for LGUSSij in LGUSSi:  # column = 5
            # aaa.append(PARCAN * (1 - rhok) * k * math.exp((-k) * LGUSSij))
            aaa.append(PARCAN * (1 - rhok) * math.exp((-k) * LGUSSij))
        ILai.append(aaa)  # 5*3

    epsilon = 0.45
    FGLi = []
    # FGLi = PLMX * (1 - math.exp(-epsilon * ILai / PLMX))  # PLMX is a parameter for the maximum photosynthetic rate.
    FT = 1                 # temperature effect on PLMX ?????????????????????????????????  未找到文献支持
    FCO2 = 1                # CO2 effect on PLMX ???????????????????????????????? 缺少CO2输入数据，暂不考虑

    # FA = 1                 # Age effect on PLMX ????????????????????????????????
    a = 0.0085   # 拟合得到的曲线形状系数
    # Age effect on PLMX ????????????????????????????????
    if PDT < 28:
        FA = 1
    # if PDT >=28 and PDT <= 57:
    if PDT >= 28:
        FA = math.exp(-a*(PDT-28))


    PLMX = PLMX * FT * FCO2 * FA
    for i in range(0, 3):
        aaa = []
        for j in range(0, 5):
            aaa.append(PLMX * (1 - math.exp(-epsilon * ILai[i][j] / PLMX)))  # PLMX is a parameter for the maximum photosynthetic rate.
        FGLi.append(aaa)

    WTi = np.array([0.1184635, 0.2393144, 0.2844444, 0.2393144, 0.1184635])
    # WTi = [0.1184635], [0.2393144], [0.2844444], [0.2393144], [0.1184635]]
    # TFGj = np.sum(FGLi * WTi) * GAI  # TFGj matrix 3*1; FGLi matrix 5*3

    TFGj = []
    aaa = FGLi * WTi  # aaa matrix 5*3; FGLi matrix 5*3; WTi 3*1
    for i in range(0, 3):
        TFGj.append(np.sum(aaa[i]) * GAI)  # TFGj matrix 3*1; aaa matrix 5*3

    WTj = np.array([0.277778, 0.444444, 0.277778])
    DTGA = DL * np.sum(TFGj * WTj) * 0.682 # TFGj matrix 3*1
    FH = 1  # water effect    ??????????????????????????????????????
    FN = 1  # nitrogen effect    #####??????????????????????????????????????????? the lowest value of FN can be 0.14 from LiuTiemei’s dissertation
    FHT = 1   # extremely higher temperature effect
    FLT = 1   # extremely lower temperature effect
    FDTGA = DTGA * min(FH, FN, FHT, FLT)  # FDTGA means daily factual assmilate ???????????????????
    # print('FDTGA = ', FDTGA)

    return FDTGA

if __name__ == "__main__":
    import pandas as pd
    from Phenology_Wheat import DayLength

    # weather = pd.read_csv('D:/Mia/weather.csv',encoding='ANSI')  ### The format of this file is 'ANSI', and we can check it by opening this file in notepad.
    # management = pd.read_csv('D:/Mia/management.csv',encoding='ANSI')

    import os
    import pandas as pd
    # 获取当前文件所在的文件夹路径
    current_folder = os.path.dirname(os.path.abspath(__file__))
    # 构建csv文件的路径
    csv_file_path_weather = os.path.join(current_folder, 'weather.csv')
    csv_file_path_management = os.path.join(current_folder, 'management.csv')
    weather = pd.read_csv(csv_file_path_weather, encoding='ANSI')
    management = pd.read_csv(csv_file_path_management, encoding='ANSI')

    date = weather['date'][0]
    latitude = management['latitude'][0]

    doy = int(DayLength.Doy(date))
    DL = DayLength.DayLength(date, latitude)
    GAI = 4
    PARCAN = 70
    PLMX = 50
    PDT = 18
    # FDTGA = FDTGA(doy, DL, GAI, PARCAN, PLMX, latitude)
    FDTGA = FDTGA(doy, DL, GAI, PARCAN, PLMX, latitude, PDT)
    print(FDTGA)
