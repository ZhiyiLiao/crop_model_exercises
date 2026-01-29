###  Y/M/D 2023/07/25_Mia_lzy
###  This function is to calculate phenology.

import pandas as pd
from Phenology_Wheat import DayLength, Temperature_3_hours, Daily_thermal_effect, Daily_photoperiod_effect, Daily_vernalization_effect


##############################
### wheat phenology module ###
##############################
def Phenology(weather, para, management):
    '''

    :param weather: 气象数据，包括每日最高温，每日最低温
    :param para: 品种参数，字典，包括IE基本早熟性、FDF灌浆因子、PS光周期敏感性、TS温度敏感性、PVT生理春化时间
    :param management: sowdate: 播种日期，M/D/Y,月/日/年，如10/25/2023;emedate: 出苗日期，M/D/Y,月/日/年;latitude: 纬度，单位为°
    :return:
        results, 字典，包括各个生育阶段的日期，doy，和播种至该生育阶段的天数
        df, 字典，包括生理发育时间PDT，和每日生理发育效应DPE
    '''

    sowdate = management['sowdate'][0]
    emedate = management['emedate'][0]
    latitude = management['latitude'][0]

    ### change planting date and emerging date format from date format into day_of_year format
    sowdate_doy = DayLength.Doy(sowdate)
    emedate_doy = DayLength.Doy(emedate)

    ### ecotype coeffecients
    Po = 20   ########??????????????????????????????????????????????   critical photoperiod /h
    PDT_TS = 21
    PDT_head = 27     ### heading
    PDT_grai = 39   ### grain_filling
    PDT_matu = 56   ### maturity

    ### cultival parameters
    TS = para['TS']
    PS = para['PS']
    PVT = para['PVT']
    IE = para['IE']
    FDF = para['FDF']

    # RTE24Sum = 0
    # GDD = 0
    PDT = 0
    VD = 0  # initialized vernalization days

    anthesisYearAndDay = 0
    flowering_date = ''
    durationR1_sow = 0
    startfillingYearAndDay = 0
    startfilling_date = ''
    durationR5_sow = 0
    maturityYearAndDay = 0
    maturity_date = ''
    durationR7_sow = 0

    results = {'durationR1_sow': durationR1_sow, 'floweing_date': flowering_date,
               'durationR5_sow': durationR5_sow, 'startfilling_date': startfilling_date,
               'durationR7_sow': durationR7_sow, 'maturity_date': maturity_date}

    PDT_array = []
    DPE_array = []

    isEmerging = True
    hasVernalized = False  # assume that this crop has not vernalized.

    # for i in range(sowdate_doy, len(weather)):   ### start simulation from planting.
    for i in range(emedate_doy, len(weather)):      ### start simulation from emerging.
        print('this is ' + str(i-emedate_doy) + 'th time')
        Tmax = weather["Tmax"][i-1]   # input maxmum temperature from weather
        Tmin = weather["Tmin"][i-1]   # input minmum temperature from weather
        the_date = weather["date"][i-1]   # input the data of the whole year of planting date

        DL = DayLength.DayLength(the_date, latitude)
        # print(paste("DL=",DL))
        T = Temperature_3_hours.Temperature_3_hours(Tmin, Tmax)     # calculate 3-hours temperature
        # DPE = 0

        if (isEmerging):    # simulate from emergence
            DPE = 0

            if PDT < PDT_head or hasVernalized == False:   ### simulating from emerging to heading/earing
                Tb = 0
                To = 20
                Tm = 32

                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DVE = Daily_vernalization_effect.DVE(PVT, T, VD)
                RPE = Daily_photoperiod_effect.DPE(Po, DL, PS)
                VD = VD + DVE    ### VD vernalization days

                if PVT == 0:
                    VP = 1
                if PVT > 0:
                    VP = VD/PVT   ### VP vernalization process

                ### calculate daily thermal sensitivity
                if VP < 1:
                    DTS = RPE * VP  ####VP of DVE ????????????????????????????????????????????????????????????????????
                if VP >= 1 and PDT <= PDT_TS:
                    DTS = RPE
                    hasVernalized = True
                if VP >= 1 and PDT > PDT_TS and PDT < PDT_head:
                    DTS = RPE + (1-RPE)*(PDT-PDT_TS)/(PDT_head-PDT_TS)
                    hasVernalized = True
                DPE = DTE * DTS * IE

            if PDT < PDT_grai and hasVernalized == True:    ### simulating from heading/earing to the beginning of grain_filling
                Tb = 8
                To = 25
                Tm = 35
                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DPE = DTE

            if PDT < PDT_matu and hasVernalized == True:   ### simulating from the beginning of grain_filling to maturity
                Tb = 8
                To = 26
                Tm = 35
                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DPE = DTE * FDF

            PDT = PDT + DPE
            # print("DPE = ", DPE)
            # print("PDT = ", PDT)
            PDT_array.append(PDT)
            DPE_array.append(DPE)

        if (i-sowdate_doy == 710):   ### 710 = 365*2  if this crop has not been mature in 2 years, we assumed that it has died.
            durationR1_sow = 9999
            durationR5_sow = 9999
            durationR7_sow = 9999
            results['durationR1_sow'] = durationR1_sow
            results['durationR5_sow'] = durationR5_sow
            results['durationR7_sow'] = durationR7_sow
            break

        else:
            if PDT >= PDT_head and anthesisYearAndDay == 0:    ### output the flowering date
                flowering_date = the_date
                flowering_doy = DayLength.Doy(the_date)
                durationR1_sow = int(i - sowdate_doy)
                results['durationR1_sow'] = durationR1_sow
                results['floweing_date'] = flowering_date
                anthesisYearAndDay = 1     ### means this crop is flowering.

            if PDT >= PDT_grai and startfillingYearAndDay == 0:   ### output the grain_filling date
                startfilling_date = the_date
                startfilling_doy = DayLength.Doy(the_date)
                durationR5_sow = int(i - sowdate_doy)
                results['durationR5_sow'] = durationR5_sow
                results['startfilling_date'] = startfilling_date
                startfillingYearAndDay = 1    ### means this crop starts to filling.

            if PDT >= PDT_matu:            ### output the maturity date
                maturity_date = the_date
                maturity_doy = DayLength.Doy(the_date)
                durationR7_sow = int(i - sowdate_doy)
                results['durationR7_sow'] = durationR7_sow
                results['maturity_date'] = maturity_date
                maturityYearAndDay = 1     ### means this crop is mature.
                print(i - sowdate_doy)

                df_dict = {'PDT': PDT_array, 'DPE': DPE_array}
                # df = pd.DataFrame(PDT_array, DPE_array)
                df = pd.DataFrame(df_dict)
                break

    return results, df


if __name__ == "__main__":

    import os
    import pandas as pd
    # 获取当前文件所在的文件夹路径
    current_folder = os.path.dirname(os.path.abspath(__file__))
    # 构建csv文件的路径
    csv_file_path_weather = os.path.join(current_folder, 'weather.csv')
    csv_file_path_management = os.path.join(current_folder, 'management.csv')
    weather = pd.read_csv(csv_file_path_weather, encoding='ANSI')
    management = pd.read_csv(csv_file_path_management, encoding='ANSI')

    ###  input weather data
    # weather = pd.read_csv('D:/Mia/weather.csv',encoding='ANSI')
    ###  input management data
    # filedata = pd.read_csv('D:/Mia/management.csv',encoding='ANSI')
    # print(sowdate)
    # print(emedate)
    para = {'TS': 1, 'PS': 0.00, 'PVT': 20, 'IE': 0.8, 'FDF': 0.8}
    # print(para_dict['TS'])

    a = Phenology(weather, para, management)
    # print(a[0])
    # print(a[1])
    # print(a)
    print(a[1]['PDT'][0])


