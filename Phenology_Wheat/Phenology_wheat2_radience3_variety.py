###  Y/M/D 2023/08/17_Mia_lzy
###  This function is to calculate phenology by the way of TEP.

import pandas as pd
import numpy as np
from Phenology_Wheat import DayLength, Temperature_3_hours, Daily_thermal_effect, Daily_photoperiod_effect, Daily_vernalization_effect


########################################
### wheat phenology and yield module ###
########################################



# def PARCAN(latitude,dSUNH,DL,doy):
#     RAD = math.pi / 180.0
#     DEC = -math.asin(math.sin(23.45 * RAD) * math.cos(2.0 * math.pi * (doy + 10.0) / 365.0))  # solar declination
#     SSIN = math.sin(latitude * math.pi / 180) * math.sin(DEC)
#     CCOS = math.cos(latitude * math.pi / 180) * math.cos(DEC)
#     SSCC = SSIN / CCOS
#     RDN = SSIN + 24 * CCOS * (1 - SSCC ** 2) ** 0.5 / (DL * math.pi)
#     SC = 1395  # SC is solar constant
#     # PAR = 0.5 * RDN * (SC * (1 + 0.033 * math.cos(2 * math.pi * doy / 365)))  # calculate PAR, photosynthetically active radiation
#     PAR = 0.5 * RDN * (SC * (3600 * 24/10**6) * (1 + 0.033 * math.cos(2 * math.pi * doy / 365)))  # calculate PAR, photosynthetically active radiation
#     PARCAN = PAR * (0.25 + 0.45 * dSUNH / DL)  # dSUNH is input data of weather for actural sunlight hour.
#     # DL2 = 12 * (1+2*math.asin(SSCC)/math.pi) + 40/60
#     # print('DL2 = ', DL2)
#     # print('RDN = ', RDN)
#     # print('PAR = ', PAR)
#     # print('PARCAN = ', PARCAN)
#     return PARCAN



def Phenology(weather, para, management):
    '''

    :param weather: 气象数据，包括每日最高温，每日最低温
    :param para: 品种参数，字典，包括IE基本早熟性、FDF灌浆因子、PS光周期敏感性、TS温度敏感性、PVT生理春化时间
    :param management: sowdate: 播种日期，M/D/Y,月/日/年，如10/25/2023;emedate: 出苗日期，M/D/Y,月/日/年;latitude: 纬度，单位为°
    :param radience: 太阳辐射MJ/m2/d
    :return:
        results, 字典，包括各个生育阶段的日期，doy，和播种至该生育阶段的天数
        df, 字典，包括生理发育时间PDT，和每日生理发育效应DPE；PTEP 生理辐热积。
    '''
    # sowdate = management['sowdate'][0]
    # emedate = management['emedate'][0]
    # latitude = management['latitude'][0]

    sowdate = management['sowdate']
    emedate = management['emedate']
    latitude = management['latitude']


    ### change planting date and emerging date format from date format into day_of_year format
    sowdate_doy = DayLength.Doy(sowdate)
    emedate_doy = DayLength.Doy(emedate)

    ### ecotype coeffecients
    Po = 20   ########??????????????????????????????????????????????   critical photoperiod /h

    # PDT_DR = 10    ### double ridges stage 二棱期
    # PDT_TS = 14.5     ### Jointing stage 顶小穗形成期/拔节期
    # # PDT_BT = 21     ### booting stage  四分体期/孕穗期
    # PDT_HD = 26.8     ### heading  抽穗期
    # PDT_FL = 31     ### flowering  开花期
    # PDT_GF = 39     ### grain_filling  灌浆期
    # PDT_MT = 56     ### maturity  成熟期

    PTEP_DR = 47
    PTEP_TS = 76
    # PDT_BT = 137     ### booting stage  四分体期/孕穗期
    PTEP_HD = 185     ### heading
    PTEP_FL = 223  ### heading
    PTEP_GF = 314  ### grain_filling
    PTEP_MT = 476   ### maturity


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

    PTEP = 0

    topspikeYearAndDay = 0
    topspike_date = ''
    durationTS_sow = 0
    headingYearAndDay = 0
    heading_date = ''
    durationHD_sow = 0
    anthesisYearAndDay = 0
    flowering_date = ''
    durationR1_sow = 0
    startfillingYearAndDay = 0
    startfilling_date = ''
    durationGF_sow = 0
    maturityYearAndDay = 0
    maturity_date = ''
    durationR7_sow = 0

    results = {'durationTS_sow': durationTS_sow, 'tospike_date': topspike_date,
               'durationHD_sow': durationHD_sow, 'heading_date': heading_date,
               'durationR1_sow': durationR1_sow, 'floweing_date': flowering_date,
               'durationGF_sow': durationGF_sow, 'startfilling_date': startfilling_date,
               'durationR7_sow': durationR7_sow, 'maturity_date': maturity_date}

    PDT_array = []
    DPE_array = []

    PTEP_array = []
    DPTEP_array = []

    isEmerging = True
    hasVernalized = False  # assume that this crop has not vernalized.


    # for i in range(sowdate_doy, len(weather)):   ### start simulation from planting.
    for i_doy in range(emedate_doy, len(weather)):      ### start simulation from emerging.
        print('this is ' + str(i_doy-emedate_doy) + 'th time')
        Tmax = weather["Tmax"][i_doy-1]   # input maxmum temperature from weather
        Tmin = weather["Tmin"][i_doy-1]   # input minmum temperature from weather
        date = weather["date"][i_doy-1]   # input the data of the whole year of planting date
        Q = weather["SRAD"][i_doy-1]

        DL = DayLength.DayLength(date, latitude)
        # print('DL = ', DL)
        doy = int(DayLength.Doy(date))
        # print(paste("DL=",DL))
        T = Temperature_3_hours.Temperature_3_hours(Tmin, Tmax)     # calculate 3-hours temperature
        Tday = Temperature_3_hours.Temperature_daytime(Tmin, Tmax)
        Tmean = (Tmax+Tmin)/2
        # DPE = 0
        PAR = Q/2
        # print('PAR = ', PAR)
        # print('Q=', Q)

        if (isEmerging):    # simulate from emergence
            DPE = 0

            # if PDT < PDT_HD or hasVernalized == False:   ### simulating from emerging to heading/earing
            if PTEP < PTEP_HD or hasVernalized == False:  ### simulating from emerging to heading/earing

                # if PDT < PDT_DR:
                if PTEP < PTEP_DR:
                    Tb = 0
                    To = 20
                    Tm = 32

                # if PDT >= PDT_DR:
                if PTEP >= PTEP_DR:
                    Tb = 3.3
                    To = 22
                    Tm = 32

                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DTEP = DTE * PAR

                DVE = Daily_vernalization_effect.DVE(PVT, T, VD)
                RPE = Daily_photoperiod_effect.DPE(Po, DL, PS)
                # print('RPE = ', RPE)
                # print('DL = ', DL)
                print('VD = ', VD)
                VD = VD + DVE    ### VD vernalization days

                if PVT == 0:
                    VP = 1
                if PVT > 0:
                    VP = VD/PVT   ### VP vernalization process

                ### calculate daily thermal sensitivity
                if VP < 1:
                    DTS = RPE * VP  ####VP of DVE ????????????????????????????????????????????????????????????????????
                # if VP >= 1 and PDT <= PDT_TS:
                if VP >= 1 and PTEP <= PTEP_TS:
                    DTS = RPE
                    hasVernalized = True
                # if VP >= 1 and PDT > PDT_TS and PDT < PDT_HD:
                if VP >= 1 and PTEP > PTEP_TS and PTEP < PTEP_HD:
                    # DTS = RPE + (1-RPE)*(PDT-PDT_TS)/(PDT_HD-PDT_TS)
                    DTS = RPE + (1-RPE)*(PTEP-PTEP_TS)/(PTEP_HD-PTEP_TS)
                    hasVernalized = True

                DPE = DTE * DTS * IE

                DPTEP = DTEP * DTS * IE

            # if PDT >= PDT_HD and PDT < PDT_GF and hasVernalized == True:  ### simulating from heading/earing to the beginning of grain_filling
            if PTEP >= PTEP_HD and PTEP < PTEP_GF and hasVernalized == True:    ### simulating from heading/earing to the beginning of grain_filling
                Tb = 8
                To = 25
                Tm = 35
                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DPE = DTE
                DTEP = DTE * PAR

                DPTEP = DTEP

            # if PDT >= PDT_GF and PDT < PDT_MT and hasVernalized == True:  ### simulating from the beginning of grain_filling to maturity
            if PTEP >= PTEP_GF and PTEP < PTEP_MT and hasVernalized == True:   ### simulating from the beginning of grain_filling to maturity
                Tb = 8
                To = 26
                Tm = 35
                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DPE = DTE * FDF
                DTEP = DTE * PAR

                DPTEP = DTEP * FDF

            PDT = PDT + DPE

            # PDT = PTEP + DPTEP
            # print("DPE = ", DPE)
            # print("PDT = ", PDT)
            PDT_array.append(PDT)
            DPE_array.append(DPE)

            PTEP = PTEP + DPTEP
            PTEP_array.append(PTEP)
            DPTEP_array.append(DPTEP)




        if (i_doy-sowdate_doy == 710):   ### 710 = 365*2  if this crop has not been mature in 2 years, we assumed that it has died.
            durationTS_sow = 9999
            durationHD_sow = 9999
            durationR1_sow = 9999
            durationR5_sow = 9999
            durationR7_sow = 9999
            results['durationTS_sow'] = durationTS_sow
            results['durationHD_sow'] = durationHD_sow
            results['durationR1_sow'] = durationR1_sow
            results['durationGF_sow'] = durationR5_sow
            results['durationR7_sow'] = durationR7_sow
            break

        else:
            ### the result of  stage of heading does not output.
            # if PDT >= PDT_HD and anthesisYearAndDay == 0:    ### used to be heading stage

            # if PDT >= PDT_TS and topspikeYearAndDay == 0:    ### output the spikelets date
            if PTEP >= PTEP_TS and topspikeYearAndDay == 0:    ### output the spikelets date
                topspike_date = date
                topspike_doy = DayLength.Doy(date)
                durationTS_sow = int(i_doy - sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationTS_sow < 0 :
                    durationTS_sow = durationTS_sow + 365

                results['durationTS_sow_PTEP'] = PTEP
                results['durationTS_sow'] = durationTS_sow
                results['topspike_date'] = topspike_date
                topspikeYearAndDay = 1     ### means this crop is developing spikelets.

            # if PDT >= PDT_HD and headingYearAndDay == 0:    ### output the heading date
            if PTEP >= PTEP_HD and headingYearAndDay == 0:    ### output the heading date
                heading_date = date
                heading_doy = DayLength.Doy(date)
                durationHD_sow = int(i_doy - sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationHD_sow < 0 :
                    durationHD_sow = durationHD_sow + 365

                results['durationHD_sow_PTEP'] = PTEP
                results['durationHD_sow'] = durationHD_sow
                results['heading_date'] = heading_date
                headingYearAndDay = 1     ### means this crop is heading.



            # if PDT >= PDT_FL and anthesisYearAndDay == 0:    ### output the flowering date
            if PTEP >= PTEP_FL and anthesisYearAndDay == 0:    ### output the flowering date
                flowering_date = date
                flowering_doy = DayLength.Doy(date)
                durationR1_sow = int(i_doy - sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationR1_sow < 0 :
                    durationR1_sow = durationR1_sow + 365

                results['durationR1_sow_PTEP'] = PTEP
                results['durationR1_sow'] = durationR1_sow
                results['flowering_date'] = flowering_date
                anthesisYearAndDay = 1     ### means this crop is flowering.

            # if PDT >= PDT_GF and startfillingYearAndDay == 0:   ### output the grain_filling date
            if PTEP >= PTEP_GF and startfillingYearAndDay == 0:   ### output the grain_filling date
                startfilling_date = date
                startfilling_doy = DayLength.Doy(date)
                durationR5_sow = int(i_doy - sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationR5_sow < 0 :
                    durationR5_sow = durationR5_sow + 365

                results['durationGF_sow_PTEP'] = PTEP
                results['durationGF_sow'] = durationGF_sow
                results['startfilling_date'] = startfilling_date
                startfillingYearAndDay = 1    ### means this crop starts to filling.

            # if PDT >= PDT_MT:            ### output the maturity date
            if PTEP >= PTEP_MT:  ### output the maturity date
                maturity_date = date
                maturity_doy = DayLength.Doy(date)
                durationR7_sow = int(i_doy - sowdate_doy)
                # print('i = ',i)
                # print('sow_date',sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationR7_sow < 0 :
                    durationR7_sow = durationR7_sow + 365

                results['durationR7_sow_PTEP'] = PTEP
                results['durationR7_sow'] = durationR7_sow
                results['maturity_date'] = maturity_date
                maturityYearAndDay = 1     ### means this crop is mature.
                # print(i_doy - sowdate_doy)

                df_dict = {'PDT': PDT_array, 'DPE': DPE_array, 'PTEP':PTEP_array,'DPTEP':DPTEP_array}
                # df = pd.DataFrame(PDT_array, DPE_array)
                df = pd.DataFrame(df_dict)
                # df.to_csv('D:/Mia/prediction_process_03.csv')
                # df.to_csv('D:/Mia/prediction_process_02.csv')
                # df.to_csv('D:/Mia/prediction_04_process_radience.csv')
                output_csv_path = os.path.join(current_folder, 'prediction_04_process_radience.csv')
                df.to_csv(output_csv_path, index=False)
                break

    return results, df
    # return results


if __name__ == "__main__":

    ###  input weather data
    # weather = pd.read_csv('D:/Mia/DONGTAI2005_2.csv',encoding='ANSI')
    # weather = pd.read_csv('D:/Mia/DONGTAI2005.csv', encoding='ANSI')

    # 1
    # para = {'TS': 0.95, 'PS': 0.0020, 'PVT': 8, 'IE': 0.60, 'FDF': 1.05}
    # para = {'TS': 0.65, 'PS': 0.005, 'PVT': 8, 'IE': 0.55, 'FDF': 0.64}  # 品种1，原来最终参数
    # para = {'TS': 0.96, 'PS': 0.0030, 'PVT': 12, 'IE': 0.80, 'FDF': 1.05}
    # para = {'TS': 1.20, 'PS': 0.0040, 'PVT': 12, 'IE': 0.80, 'FDF': 1.05}  # 品种1，最终参数

    # 2
    # para = {'TS': 1.2, 'PS': 0.0030, 'PVT': 9, 'IE': 0.65, 'FDF': 0.64}  # 品种2，原来最终参数
    para = {'TS': 1.0, 'PS': 0.0020, 'PVT': 12, 'IE': 0.70, 'FDF': 0.78}  # 品种2，最终参数

    # 3
    # para = {'TS': 0.95, 'PS': 0.0020, 'PVT': 8, 'IE': 0.60, 'FDF': 1.05}
    # para = {'TS': 1.1, 'PS': 0.0033, 'PVT': 16, 'IE': 0.65, 'FDF': 0.64}  # 品种3，原来最终参数
    # para = {'TS': 1.1, 'PS': 0.0033, 'PVT': 16, 'IE': 0.79, 'FDF': 0.78}  # 品种3，最终参数

    # 4
    # para = {'TS': 0.95, 'PS': 0.0020, 'PVT': 8, 'IE': 0.60, 'FDF': 1.05}
    # para = {'TS': 1.3, 'PS': 0.0030, 'PVT': 19, 'IE': 0.65, 'FDF': 0.64} # 品种4，原来最终参数
    # para = {'TS': 1.18, 'PS': 0.0030, 'PVT': 24, 'IE': 0.82, 'FDF': 0.82} # 品种4，最终参数

    # 5
    # para = {'TS': 1.35, 'PS': 0.0035, 'PVT': 19, 'IE': 0.65, 'FDF': 0.73} # 品种5，原来最终参数
    # para = {'TS': 1.20, 'PS': 0.0033, 'PVT': 27, 'IE': 0.75, 'FDF': 0.97} # 品种5，最终参数

    # 6
    # para = {'TS': 1.05, 'PS': 0.0050, 'PVT': 19, 'IE': 0.68, 'FDF': 0.75}  # 品种6，原来最终参数
    # para = {'TS': 1.25, 'PS': 0.0050, 'PVT': 19, 'IE': 0.90, 'FDF': 1.00}  # 品种6，最终参数

    # 7
    # para = {'TS': 1.2, 'PS': 0.0045, 'PVT': 15, 'IE': 0.68, 'FDF': 0.75} # 品种7，原来最终参数
    # para = {'TS': 1.2, 'PS': 0.0045, 'PVT': 25, 'IE': 0.85, 'FDF': 1.05} # 品种7，最终参数

    # 8
    # para = {'TS': 1.2, 'PS': 0.004, 'PVT': 25, 'IE': 0.68, 'FDF': 0.68} # 品种8，原来最终参数
    # para = {'TS': 1.7, 'PS': 0.0037, 'PVT': 16, 'IE': 0.90, 'FDF': 1.20} # 品种8，最终参数

    # 9
    # para = {'TS': 1.2, 'PS': 0.005, 'PVT': 25, 'IE': 0.85, 'FDF': 0.85}  # 品种9，原来品种参数
    # para = {'TS': 0.8, 'PS': 0.0025, 'PVT': 25, 'IE': 0.60, 'FDF': 0.75}
    # para = {'TS': 1.25, 'PS': 0.005, 'PVT': 25, 'IE': 0.75, 'FDF': 0.78}  # 品种9，品种参数


    # 10
    # para = {'TS': 3.5, 'PS': 0.0008, 'PVT': 18, 'IE': 1.05, 'FDF': 1.05}  # 品种10，原来品种参数
    # para = {'TS': 3.5, 'PS': 0.0008, 'PVT': 18, 'IE': 0.90, 'FDF': 1.10}  # 品种10，品种参数

    # management = pd.read_csv('D:/Mia/management_01.csv',encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_01.csv', encoding='ANSI')
    # radience = pd.read_csv('D:/Mia/radience_01.csv', encoding='ANSI')

    # management = pd.read_csv('D:/Mia/management_02_train.csv', encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_02_train.csv', encoding='ANSI')

    import os
    import pandas as pd
    # 获取当前文件所在的文件夹路径
    current_folder = os.path.dirname(os.path.abspath(__file__))
    # 构建csv文件的路径
    csv_file_path_management = os.path.join(current_folder, 'management_02_train.csv')
    csv_file_path_observation = os.path.join(current_folder, 'observation_02_train.csv')
    management = pd.read_csv(csv_file_path_management, encoding='ANSI')
    observation = pd.read_csv(csv_file_path_observation, encoding='ANSI')



    # predication = []

    order = []
    pre_topspike = []
    pre_heading = []
    pre_flowering = []
    pre_maturity = []
    # pre_yield = []

    # # for i in range(13,16):
    # for i in range(len(management)):
    #     print('i = ', i)
    #     management_i = management.iloc[i]
    #     # observation_i = observation.iloc[i]
    #     # prediction = Phenology(weather, para, management_i,radience)
    #     prediction = Phenology(weather, para, management_i)
    #     print(prediction)
    #     pre_heading.append(prediction[0]['durationHD_sow'])
    #     pre_maturity.append(prediction[0]['durationR7_sow'])
    #     # print(prediction)

    # ID_variety = 1
    ID_variety = 10
    management_variety = management[management['ID_variety'] == ID_variety]
    observation_variety = observation[observation['ID_variety'] == ID_variety]
    for i in range(len(management_variety)):
        print('i = ', i)
        management_i = management_variety.iloc[i]
        year = management_i['year']
        ID_station = management_i['ID_station']
        # weather_str = 'D:/Mia/' + str(ID_station) + '_' + str(year) + '.csv'
        weather_str = os.path.join(current_folder, str(ID_station) + '_' + str(year) + '.csv')
        weather = pd.read_csv(weather_str, encoding='ANSI')
        prediction = Phenology(weather, para, management_i)
        pre_topspike.append(prediction[0]['durationTS_sow'])
        pre_heading.append(prediction[0]['durationHD_sow'])
        pre_flowering.append(prediction[0]['durationR1_sow'])
        pre_maturity.append(prediction[0]['durationR7_sow'])
        # pre_yield.append(prediction[1])
        order.append(management_i['order'])



    TS = para['TS']
    PS = para['PS']
    PVT = para['PVT']
    IE = para['IE']
    FDF = para['FDF']

    data = {'order':order,
            'TS':TS,
            'PS':PS,
            'PVT':PVT,
            'IE':IE,
            'FDF':FDF,

            'obs_spike':observation_variety['拔节期（d）'].values,
            'topspike': pre_topspike,
            'obs_heading':observation_variety['抽穗期（d）'].values,
            'heading': pre_heading,
            'obs_flowering':observation_variety['开花期（d）'].values,
            'flowering': pre_flowering,
            'obs_maturity':observation_variety['全生育期（d）'].values,
            'maturity': pre_maturity
            }

    # 将字典转换为数据框
    df = pd.DataFrame(data)
    # 将数据框打印出来
    print(df)
    df.to_csv('D:/Mia/prediction_04_train_radience.csv')
    # df.to_csv('D:/Mia/prediction_04_test_radience.csv')


    from sklearn.metrics import mean_squared_error
    from sklearn.metrics import r2_score
    from math import sqrt

    res_heading = []
    res_maturity = []

    data_topspike = {'order': order,
                     'pre_topspike': pre_topspike,
                     'obs_topspike': observation_variety['拔节期（d）'].values
                     }
    df_topspike = pd.DataFrame(data_topspike)
    df_topspike_2 = df_topspike[df_topspike['obs_topspike'] != 9999]
    obs_topspike_2 = df_topspike_2['obs_topspike']
    pre_topspike_2 = df_topspike_2['pre_topspike']

    rmse_topspike = sqrt(mean_squared_error(obs_topspike_2, pre_topspike_2))
    nrmse_topspike = rmse_topspike / (sum(obs_topspike_2) / len(obs_topspike_2))
    r2_topspike = r2_score(obs_topspike_2, pre_topspike_2)
    print("rmse_tospike:", rmse_topspike)
    print("nrmse_tospike:", nrmse_topspike)
    print("r2 score_tospike:", r2_topspike)

    rmse_heading = sqrt(mean_squared_error(observation_variety['抽穗期（d）'], pre_heading))
    nrmse_heading = rmse_heading / (sum(observation_variety['抽穗期（d）']) / len(observation_variety['抽穗期（d）']))
    r2_heading = r2_score(observation_variety['抽穗期（d）'], pre_heading)
    print("rmse_heading:", rmse_heading)
    print("nrmse_heading:", nrmse_heading)
    print("r2 score_heanding:", r2_heading)

    data_flowering = {'order': order,
                      'pre_flowering': pre_flowering,
                      'obs_flowering': observation_variety['开花期（d）'].values
                      }
    df_flowering = pd.DataFrame(data_flowering)
    df_flowering_2 = df_flowering[df_flowering['obs_flowering'] != 9999]
    obs_flowering_2 = df_flowering_2['obs_flowering']
    pre_flowering_2 = df_flowering_2['pre_flowering']
    rmse_flowering = sqrt(mean_squared_error(obs_flowering_2, pre_flowering_2))
    nrmse_flowering = rmse_flowering / (sum(obs_flowering_2) / len(obs_flowering_2))
    r2_flowering = r2_score(obs_flowering_2, pre_flowering_2)
    print("rmse_flowering:", rmse_flowering)
    print("nrmse_flowering:", nrmse_flowering)
    print("r2 score_flowering:", r2_flowering)

    rmse_maturity = sqrt(mean_squared_error(observation_variety['全生育期（d）'], pre_maturity))
    nrmse_maturity = rmse_maturity / (sum(observation_variety['全生育期（d）']) / len(observation_variety['全生育期（d）']))
    r2_maturity = r2_score(observation_variety['全生育期（d）'], pre_maturity)
    print("rmse_maturity:", rmse_maturity)
    print("nrmse_heading:", nrmse_heading)
    print("r2 score_maturity:", r2_maturity)


    import matplotlib.pyplot as plt

    # 绘制组图
    # fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(10, 5))
    fig, axes = plt.subplots(nrows=1, ncols=4, figsize=(20, 5))
    # 示例数据
    x1 = obs_topspike_2.values
    x2 = observation_variety['抽穗期（d）'].values
    x3 = obs_flowering_2.values
    x4 = observation_variety['全生育期（d）'].values
    y1 = pre_topspike_2.values
    y2 = pre_heading
    y3 = pre_flowering_2.values
    y4 = pre_maturity

    print(x1,x2,y1,y2)


    # 在每个子图上绘制不同的图形
    axes[0].scatter(x1, y1)
    # 添加拟合线
    coefficients = np.polyfit(x1, y1, 1)
    polynomial = np.poly1d(coefficients)
    x_values = np.linspace(min(x1), max(x1), 100)
    y_values = polynomial(x_values)
    axes[0].plot(x_values, y_values, color='r')
    # 设置横纵坐标范围
    min1 = 50
    # min1 = 90
    max1 = 160
    axes[0].plot([min1, max1], [min1, max1], color='gray', linestyle='--')  # 添加1比1线
    axes[0].set_xlim(min1, max1)  # 设置 x 轴范围
    axes[0].set_ylim(min1, max1)  # 设置 y 轴范围
    txt = 'R2 = ' + str(round(r2_topspike, 2)) + '\n' + 'RMSE = ' + str(
        round(rmse_topspike, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_topspike, 2)) + '\n'
    axes[0].text(min1 + 15, max1 - 25, txt)
    axes[0].set_title('topspike')

    axes[1].scatter(x2, y2)
    # 添加拟合线
    coefficients = np.polyfit(x2, y2, 1)
    polynomial = np.poly1d(coefficients)
    x_values = np.linspace(min(x2), max(x2), 100)
    y_values = polynomial(x_values)
    axes[1].plot(x_values, y_values, color='r')
    # 设置横纵坐标范围
    min1 = 75
    # min1 = 120
    max1 = 200
    axes[1].plot([min1, max1], [min1, max1], color='gray', linestyle='--')  # 添加1比1线
    axes[1].set_xlim(min1, max1)  # 设置 x 轴范围
    axes[1].set_ylim(min1, max1)  # 设置 y 轴范围
    txt = 'R2 = ' + str(round(r2_heading, 2)) + '\n' + 'RMSE = ' + str(round(rmse_heading, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_heading, 2)) + '\n'
    axes[1].text(min1+15, max1-25, txt)
    axes[1].set_title('heading')

    axes[2].scatter(x3, y3)
    # 添加拟合线
    coefficients = np.polyfit(x3, y3, 1)
    polynomial = np.poly1d(coefficients)
    x_values = np.linspace(min(x3), max(x3), 100)
    y_values = polynomial(x_values)
    axes[2].plot(x_values, y_values, color='r')
    # 设置横纵坐标范围
    min1 = 80
    # min1 = 120
    max1 = 200
    axes[2].plot([min1, max1], [min1, max1], color='gray', linestyle='--')  # 添加1比1线
    axes[2].set_xlim(min1, max1)  # 设置 x 轴范围
    axes[2].set_ylim(min1, max1)  # 设置 y 轴范围
    txt = 'R2 = ' + str(round(r2_flowering, 2)) + '\n' + 'RMSE = ' + str(
        round(rmse_flowering, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_flowering, 2)) + '\n'
    axes[2].text(min1 + 15, max1 - 25, txt)
    axes[2].set_title('flowering')

    axes[3].scatter(x4, y4)
    # 添加拟合线
    coefficients = np.polyfit(x4, y4, 1)
    polynomial = np.poly1d(coefficients)
    x_values = np.linspace(min(x4), max(x4), 100)
    y_values = polynomial(x_values)
    axes[3].plot(x_values, y_values, color='r')
    # 设置横纵坐标范围
    min2 = 110
    # min2 = 170
    max2 = 240
    axes[3].plot([min2, max2], [min2, max2], color='gray', linestyle='--')  # 添加1比1线
    axes[3].set_xlim(min2, max2)  # 设置 x 轴范围
    axes[3].set_ylim(min2, max2)  # 设置 y 轴范围
    txt = 'R2 = ' + str(round(r2_maturity, 2)) + '\n' + 'RMSE = ' + str(round(rmse_maturity, 2))  + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_maturity, 2)) + '\n'
    axes[3].text(min2+15, max2-25, txt)
    axes[3].set_title('maturity')

    # 调整子图之间的间距
    plt.tight_layout()

    # 显示图形
    plt.show()
