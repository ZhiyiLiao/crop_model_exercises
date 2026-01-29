###  Y/M/D 2023/10/08_Mia_lzy
###  This function is to calculate respiratory.


def Respiratory(FDTGA, Tmean, Tday):
    '''

    :param FDTGA: 每日实际同化物
    :param Tmean: 每日平均温度
    :param Tday: 每日白天平均温度
    :return:
        TDRW，植株干物质的日增量［ kg DM/(hm2·d)］
    '''
    RmTo = 0.015
    Q10 = 2
    To = 35
    # To = 25
    RM = RmTo * FDTGA * Q10 ** ((Tmean - To)/10)  # Tmean means average daily temperature

    # growth respiratory
    Rg = 0.39
    RG = Rg * FDTGA

    RpTo = 0.33
    RP = FDTGA * RpTo * Q10 ** ((Tday - To)/10)  # Tmean means average daytime temperature

    PND = FDTGA - RM - RG - RP
    xi = 0.628  # xi is the coeffiient between CO2 and CH2O.
    TDRW = xi * 0.95 * PND / (1 - 0.05)

    return TDRW


if __name__ == "__main__":
    import pandas as pd
    from Crop_Wheat import Temperature_3_hours

    # weather = pd.read_csv('D:/Mia/weather.csv',encoding='ANSI')  ### The format of this file is 'ANSI', and we can check it by opening this file in notepad.
    import os
    import pandas as pd
    # 获取当前文件所在的文件夹路径
    current_folder = os.path.dirname(os.path.abspath(__file__))
    # 构建csv文件的路径
    csv_file_path_weather = os.path.join(current_folder, 'weather.csv')
    weather = pd.read_csv(csv_file_path_weather, encoding='ANSI')

    Tmin = weather['Tmin'][0]
    Tmax = weather['Tmax'][0]

    Tday = Temperature_3_hours.Temperature_daytime(Tmin, Tmax)
    Tmean = (Tmax + Tmin) / 2

    FDTGA = 0.25   # ??????this value is from chatgpt. factual daily Canopy photosynthesis rate, its unit is kg CH2O /hm^2/d.

    TDRW = Respiratory(FDTGA, Tmean, Tday)
    print(TDRW)


