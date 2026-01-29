###  Y/M/D 2023/09/18_Mia_lzy
###  This function is to calculate phenology and yield.
### 预测出苗，有移栽，预测返青期！！    ###  适用于品种ID为4的水稻生育期、产量模拟

import pandas as pd
import numpy as np
# import Daily_vernalization_effect
from Phenology_Wheat import Calculate_GDD, Temperature_3_hours, DayLength
from Phenology_Rice import Daily_thermal_effect_rice, Daily_photoperiod_effect_rice
from Yield_Wheat import Calculate_PARCAN
from Yield_Rice import Calculate_GAI_rice, Calculate_respiratory_rice, Calculate_FDTGA_canopy_photosynthetic_rice

########################################
### rice phenology and yield module ####
########################################


def Phenology_yield(weather, para, management):
    '''

    :param weather: 气象数据
    :param para: 品种参数
    :param management: 管理措施参数
    :param HI: 收获指数
    :return:
        results，输出结果
        Yield，产量，kg/ha
    '''
    # HI = 0.40  #HI, a input parameter. HI = 0.35/0.40/0.45

    # sowdate = management['sowdate'][0]
    # emedate = management['emedate'][0]
    # latitude = management['latitude'][0]
    # seed_weight = int(management['seed_weight'][0])
    sowdate = management['sowdate']
    emedate = management['emedate']
    tradate = management['tradate']
    recdate = management['recdate']
    latitude = management['latitude']
    seed_weight = int(management['seed_weight'])
    depth = management['depth']

    ### change planting date and emerging date format from date format into day_of_year format
    sowdate_doy = DayLength.Doy(sowdate)
    # emedate_doy = DayLength.Doy(emedate)
    tradate_doy = DayLength.Doy(tradate)
    # recdate_doy = DayLength.Doy(recdate)

    ### ecotype coeffecients
    Po = 10.5  ### critical photoperiod /h

    PDT_DR = 8  ### 光敏感开始
    PDT_fennieshi = 9  ###分蘖始期
    PDT_suifenhua = 13  ###穗分化
    PDT_TS = 18  ### 光敏感结束
    PDT_BT = 28  ### booting stage  四分体期/孕穗期
    PDT_HD = 32  ### heading  抽穗期
    PDT_FL = 34  ### flowering  开花期
    PDT_MT = 57  ### maturity  成熟期

    ### cultival parameters
    TS = para['TS']
    PS = para['PS']
    To = para['To']
    IE = para['IE']
    FDF = para['FDF']
    PLMX = para['PLMX']
    SLA = para['SLA']
    HI = para['HI']

    # RTE24Sum = 0
    # GDD = 0
    PDT = 0
    # Yield = 0
    TBiomass = seed_weight / 2  # Sowing seed weight
    TDRW = 0  ########???????????????????????????????????
    sumGDD_eme = 0
    sumGDD_trans = 0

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
    TDRW_array = []
    TBiomass_array = []

    ################
    ### seedling ###
    ################
    for i_doy in range(sowdate_doy, len(weather)):  ### start simulation from planting.
        print('this is ' + str(i_doy - sowdate_doy) + 'th time')
        # for i_doy in range(emedate_doy, len(weather)):      ### start simulation from emerging.
        #     print('this is ' + str(i_doy-emedate_doy) + 'th time')

        # # 设置断点
        # if i_doy-emedate_doy == 16:
        #     pdb.set_trace()

        Tmax = weather["Tmax"][i_doy - 1]  # input maxmum temperature from weather
        Tmin = weather["Tmin"][i_doy - 1]  # input minmum temperature from weather
        date = weather["date"][i_doy - 1]  # input the data of the whole year of planting date
        dSUNH = weather["SH"][i_doy - 1]

        DL = DayLength.DayLength(date, latitude)
        # print('DL = ', DL)
        doy = int(DayLength.Doy(date))
        # print(paste("DL=",DL))
        T = Temperature_3_hours.Temperature_1_hours(Tmin, Tmax)  # calculate 3-hours temperature
        Tday = Temperature_3_hours.Temperature_daytime(Tmin, Tmax)
        Tmean = (Tmax + Tmin) / 2
        # DPE = 0

        Tb = 10
        # To = 20   ##品种参数
        Tm = 40

        ################
        ### seedling ###
        ################
        # isEmerging = True
        isEmerging = False
        GDD_eme = 45 + 7 * depth

        if sumGDD_eme < GDD_eme:
            GDD_daily = Calculate_GDD.GDD(Tmax, Tmin, Tb, Tm)
            sumGDD_eme = sumGDD_eme + GDD_daily
        if sumGDD_eme >= GDD_eme:
            isEmerging = True
            # print(i_doy)

        # hasVernalized = False  # assume that this crop has not vernalized.

        if (isEmerging):  # simulate from emergence
            DPE = 0

            if PDT < PDT_DR:  ### simulating from emerging to 光敏感开始

                DTE = Daily_thermal_effect_rice.DTE(Tb, To, Tm, T, TS)
                DPE = DTE * IE

            if PDT >= PDT_DR and PDT < PDT_TS:  ### simulating from 光敏感开始 to 光敏感结束

                DTE = Daily_thermal_effect_rice.DTE(Tb, To, Tm, T, TS)
                RPE = Daily_photoperiod_effect_rice.DPE(Po, DL, PS)
                DPE = DTE * RPE

            if PDT >= PDT_TS and PDT < PDT_HD:  ### simulating from 光敏感结束 to 开始灌浆

                DTE = Daily_thermal_effect_rice.DTE(Tb, To, Tm, T, TS)
                DPE = DTE

            if PDT >= PDT_HD and PDT < PDT_MT:  ### simulating from 开始灌浆 to 生理成熟

                DTE = Daily_thermal_effect_rice.DTE(Tb, To, Tm, T, TS)
                DPE = DTE * FDF

            #####################
            ### transplanting ###
            #####################  # predict recover stage
            GDD = Calculate_GDD.GDD(Tmax, Tmin, Tb, Tm)
            sumGDD_trans = sumGDD_trans +GDD
            if i_doy == tradate_doy:
                TSTR = sumGDD_trans
                SHCKD = 0.3769
                TSHCKD = SHCKD * TSTR
            if i_doy >= tradate_doy and sumGDD_trans < (TSTR+TSHCKD):   ### predict recover stage
                DPE = 0
                print('i = ',i_doy)

            #####################
            ### transplanting ###
            #####################
            # if i_doy >= tradate_doy and i_doy <= recdate_doy:     ### read records of recover stage
            #     DPE = 0

            PDT = PDT + DPE
            # print("DPE = ", DPE)
            # print("PDT = ", PDT)
            PDT_array.append(PDT)
            DPE_array.append(DPE)

        ############################
        ###### calculate yield #####
        ############################

        TBiomass = TBiomass + TDRW  # TBiomass means total biomass
        # print('TBiomass = ', TBiomass)

        # ### assimaltion partition
        GAI = Calculate_GAI_rice.GAI(PDT, HI, TBiomass, SLA, T)[0]
        # print(GAI)

        # calculate PARCAN, photosynthetically active radiation at canopy
        PARCAN = Calculate_PARCAN.PARCAN(latitude, dSUNH, DL, doy)
        # print('PANCAN = ', PARCAN)

        ### calculate canopy photosynthetic
        FDTGA = Calculate_FDTGA_canopy_photosynthetic_rice.FDTGA(doy, DL, GAI, PARCAN, PLMX, latitude, PDT)

        # calculate respiratory
        TDRW = Calculate_respiratory_rice.Respiratory(FDTGA, Tmean, Tday)

        if TDRW < 0:
            print('TDRW = ', TDRW)
        # TOPSF = ATOPWT/TOPWT
        # Yield = Yield + WSP * 0.8 * 1.125 * TOPSF
        # Yield = Yield +  0.8 * 1.125 * TOPSF_times_WSP
        TDRW_array.append(TDRW)
        TBiomass_array.append(TBiomass)

        # print('TBiomass',TBiomass)

        TOPSF_times_WSP = Calculate_GAI_rice.GAI(PDT, HI, TBiomass, SLA, T)[1]
        print('TOPSF_times_WSP', TOPSF_times_WSP)

        Yield = 0.87 * 1.140 * TOPSF_times_WSP  # Noted that yield is not an accumulation value.
        # print('Yield = ', Yield)
        # print('WSP = ', WSP)
        # print('TOPSF = ', TOPSF)
        # print('TOPSF_times_WSP = ', TOPSF_times_WSP)

        if (
                i_doy - sowdate_doy == 710):  ### 710 = 365*2  if this crop has not been mature in 2 years, we assumed that it has died.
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

            if PDT >= PDT_TS and topspikeYearAndDay == 0:  ### output the spikelets date
                topspike_date = date
                topspike_doy = DayLength.Doy(date)
                durationTS_sow = int(i_doy - sowdate_doy)

                # 非跨年，即当年播种，当年收获
                if durationTS_sow < 0:
                    durationTS_sow = durationTS_sow + 365

                # results['durationTS_sow_PTEP'] = PDT
                results['durationTS_sow'] = durationTS_sow
                results['topspike_date'] = topspike_date
                topspikeYearAndDay = 1  ### means this crop is flowering.

            if PDT >= PDT_HD and headingYearAndDay == 0:  ### output the heading date
                heading_date = date
                heading_doy = DayLength.Doy(date)
                durationHD_sow = int(i_doy - sowdate_doy)

                # 非跨年，即当年播种，当年收获
                if durationHD_sow < 0:
                    durationHD_sow = durationHD_sow + 365

                # results['durationHD_sow_PTEP'] = PDT
                results['durationHD_sow'] = durationHD_sow
                results['heading_date'] = heading_date
                headingYearAndDay = 1  ### means this crop is heading.

            if PDT >= PDT_FL and anthesisYearAndDay == 0:  ### output the flowering date
                flowering_date = date
                flowering_doy = DayLength.Doy(date)
                durationR1_sow = int(i_doy - sowdate_doy)

                # 非跨年，即当年播种，当年收获
                if durationR1_sow < 0:
                    durationR1_sow = durationR1_sow + 365

                results['durationR1_sow'] = durationR1_sow
                results['floweing_date'] = flowering_date
                anthesisYearAndDay = 1  ### means this crop is flowering.

            if PDT >= PDT_MT:  ### output the maturity date
                maturity_date = date
                maturity_doy = DayLength.Doy(date)
                durationR7_sow = int(i_doy - sowdate_doy)
                # print('i = ',i)
                # print('sow_date',sowdate_doy)

                # 非跨年，即当年播种，当年收获
                if durationR7_sow < 0:
                    durationR7_sow = durationR7_sow + 365

                results['durationR7_sow'] = durationR7_sow
                results['maturity_date'] = maturity_date
                maturityYearAndDay = 1  ### means this crop is mature.
                # print(i_doy - sowdate_doy)

                break
            # df_dict = {'PDT': PDT_array, 'DPE': DPE_array}
            # df_dict = {'PDT': PDT_array, 'DPE': DPE_array, 'TDRW': TDRW_array, 'TBiomass_array': TBiomass_array}
            df_dict = {'TDRW': TDRW_array, 'TBiomass_array': TBiomass_array}

            # df = pd.DataFrame(PDT_array, DPE_array)
            df = pd.DataFrame(df_dict)
            # df.to_csv('D:/Mia/prediction_rice_process.csv')
            output_csv_path = os.path.join(current_folder, 'prediction_rice_process.csv')
            df.to_csv(output_csv_path, index=False)


    print(results)

    # return results, df, Yield
    return results, Yield
    # return results


if __name__ == "__main__":

    ###  input weather data
    # weather = pd.read_csv('D:/Mia/DONGTAI2005_2.csv',encoding='ANSI')
    # weather = pd.read_csv('D:/Mia/DONGTAI2005.csv', encoding='ANSI')
    # HI = 0.45  # HI, a input parameter. HI = 0.35/0.40/0.45

    # para
    # para = {'TS': 1.5, 'PS': 0.0010, 'PVT': 30, 'IE': 0.75, 'FDF': 0.65, 'PLMX': 35, 'SLA': 0.0030, 'HI': 0.40}
    # para = {'TS': 3.5, 'PS': 0.0008, 'To': 25, 'IE': 1.05, 'FDF': 1.05}
    # para = {'TS': 2.8, 'PS': 0.09, 'To': 30, 'IE': 0.45, 'FDF': 1.1}
    # para = {'TS': 2.8, 'PS': 0.09, 'To': 30, 'IE': 0.45, 'FDF': 1.1, 'PLMX': 45, 'SLA': 0.0030, 'HI': 0.45}
    # para = {'TS': 2.0, 'PS': 0.06, 'To': 32, 'IE': 0.35, 'FDF': 0.8, 'PLMX': 40, 'SLA': 0.0040, 'HI': 0.40}
    # para = {'TS': 1.5, 'PS': 0.08, 'To': 32, 'IE': 0.45, 'FDF': 0.65, 'PLMX': 40, 'SLA': 0.0040, 'HI': 0.40}
    # para = {'TS': 1.35, 'PS': 0.077, 'To': 33.5, 'IE': 0.45, 'FDF': 0.67, 'PLMX': 45, 'SLA': 0.0042, 'HI': 0.47}  #品种4
    # para = {'TS': 1.35, 'PS': 0.077, 'To': 25, 'IE': 0.28, 'FDF': 0.67, 'PLMX': 40, 'SLA': 0.0030, 'HI': 0.40}
    # para = {'TS': 1.38, 'PS': 0.077, 'To': 27, 'IE': 0.30, 'FDF': 0.67, 'PLMX': 40, 'SLA': 0.0030, 'HI': 0.40}
    # para = {'TS': 1.38, 'PS': 0.077, 'To': 27, 'IE': 0.30, 'FDF': 0.57, 'PLMX': 45, 'SLA': 0.0040, 'HI': 0.47}  #品种5
    # para = {'TS': 1.38, 'PS': 0.077, 'To': 27, 'IE': 0.30, 'FDF': 0.57, 'PLMX': 45, 'SLA': 0.0040, 'HI': 0.47}  #品种6
    para = {'TS': 1.38, 'PS': 0.077, 'To': 27, 'IE': 0.30, 'FDF': 0.57, 'PLMX': 45, 'SLA': 0.0040, 'HI': 0.47}  #品种7


    # management = pd.read_csv('D:/Mia/management_rice_train.csv', encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_rice_train.csv', encoding='ANSI')
    # management = pd.read_csv('D:/Mia/management_rice_test.csv', encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_rice_test.csv', encoding='ANSI')

    import os
    import pandas as pd
    # 获取当前文件所在的文件夹路径
    current_folder = os.path.dirname(os.path.abspath(__file__))
    # 构建csv文件的路径
    csv_file_path_management = os.path.join(current_folder, 'management_rice_test.csv')
    csv_file_path_observation = os.path.join(current_folder, 'observation_rice_test.csv')
    # csv_file_path_management = os.path.join(current_folder, 'management_rice_train.csv')
    # csv_file_path_observation = os.path.join(current_folder, 'observation_rice_train.csv')
    # 读取csv文件
    management = pd.read_csv(csv_file_path_management, encoding='ANSI')
    observation = pd.read_csv(csv_file_path_observation, encoding='ANSI')


    # predication = []

    order = []
    pre_topspike = []
    pre_heading = []
    pre_flowering = []
    pre_maturity = []
    pre_yield = []

    ID_variety = 7
    # ID_variety = 2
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
        prediction = Phenology_yield(weather, para, management_i)
        # pre_topspike.append(prediction[0]['durationTS_sow'])
        pre_heading.append(prediction[0]['durationHD_sow'])
        # pre_heading.append(prediction[0]['durationHD_sow'])
        # pre_flowering.append(prediction[0]['durationR1_sow'])
        pre_maturity.append(prediction[0]['durationR7_sow'])
        # pre_maturity.append(prediction[0]['durationR7_sow'])
        pre_yield.append(prediction[1])
        order.append(management_i['order'])

    # for i in range(len(management)):
    #     print('i = ', i)
    #     management_i = management.iloc[i]
    #     # observation_i = observation.iloc[i]
    #     prediction = Phenology_yield(weather, para, management_i, HI)
    #     pre_topspike.append(prediction[0]['durationTS_sow'])
    #     pre_heading.append(prediction[0]['durationHD_sow'])
    #     pre_flowering.append(prediction[0]['durationR1_sow'])
    #     pre_maturity.append(prediction[0]['durationR7_sow'])
    #     pre_yield.append(prediction[1])
    #     # print(prediction)

    TS = para['TS']
    PS = para['PS']
    To = para['To']
    IE = para['IE']
    FDF = para['FDF']
    PLMX = para['PLMX']
    SLA = para['SLA']
    HI = para['HI']

    data = {'order': order,
            'TS': TS,
            'PS': PS,
            'To': To,
            'IE': IE,
            'FDF': FDF,
            'PLMX': PLMX,
            'SLA': SLA,
            'HI': HI,
            # 'obs_spike':observation_variety['拔节期（d）'].values,
            # 'topspike': pre_topspike,
            'obs_heading': observation_variety['抽穗期（d）'].values,
            'heading': pre_heading,
            # 'obs_flowering':observation_variety['开花期（d）'].values,
            # 'flowering': pre_flowering,
            'obs_maturity': observation_variety['成熟期（d）'].values,
            'maturity': pre_maturity,
            'obs_yield': observation_variety['实际产量（kg/hm2）'].values,
            'yield': pre_yield
            }
    # 将字典转换为数据框
    df = pd.DataFrame(data)
    # 将数据框打印出来
    print(df)
    # df.to_csv('D:/Mia/prediction_rice_train.csv')
    df.to_csv('D:/Mia/prediction_rice_test.csv')
    # output_csv_path = os.path.join(current_folder, 'prediction_rice_train.csv')
    output_csv_path = os.path.join(current_folder, 'prediction_rice_test.csv')
    df.to_csv(output_csv_path, index=False)

    from sklearn.metrics import mean_squared_error
    from sklearn.metrics import r2_score
    from math import sqrt

    res_heading = []
    res_maturity = []
    res_yield = []

    # data_topspike = {'order': order,
    #     'pre_topspike': pre_topspike,
    #     'obs_topspike': observation_variety['拔节期（d）'].values
    #                  }
    # df_topspike = pd.DataFrame(data_topspike)
    # df_topspike_2 = df_topspike[df_topspike['obs_topspike'] != 9999]
    # obs_topspike_2 = df_topspike_2['obs_topspike']
    # pre_topspike_2 = df_topspike_2['pre_topspike']
    #
    # rmse_topspike = sqrt(mean_squared_error(obs_topspike_2, pre_topspike_2))
    # nrmse_topspike = rmse_topspike / (sum(obs_topspike_2) / len(obs_topspike_2))
    # r2_topspike = r2_score(obs_topspike_2, pre_topspike_2)
    # print("rmse_tospike:", rmse_topspike)
    # print("nrmse_tospike:", nrmse_topspike)
    # print("r2 score_tospike:", r2_topspike)

    rmse_heading = sqrt(mean_squared_error(observation_variety['抽穗期（d）'], pre_heading))
    nrmse_heading = rmse_heading / (sum(observation_variety['抽穗期（d）']) / len(observation_variety['抽穗期（d）']))
    r2_heading = r2_score(observation_variety['抽穗期（d）'], pre_heading)
    print("rmse_heading:", rmse_heading)
    print("nrmse_heading:", nrmse_heading)
    print("r2 score_heanding:", r2_heading)

    # data_flowering = {'order': order,
    #         'pre_flowering': pre_flowering,
    #         'obs_flowering': observation_variety['开花期（d）'].values
    #                      }
    # df_flowering = pd.DataFrame(data_flowering)
    # df_flowering_2 = df_flowering[df_flowering['obs_flowering'] != 9999]
    # obs_flowering_2 = df_flowering_2['obs_flowering']
    # pre_flowering_2 = df_flowering_2['pre_flowering']
    # rmse_flowering = sqrt(mean_squared_error(obs_flowering_2, pre_flowering_2))
    # nrmse_flowering = rmse_flowering / (sum(obs_flowering_2) / len(obs_flowering_2))
    # r2_flowering = r2_score(obs_flowering_2, pre_flowering_2)
    # print("rmse_flowering:", rmse_flowering)
    # print("nrmse_flowering:", nrmse_flowering)
    # print("r2 score_flowering:", r2_flowering)

    rmse_maturity = sqrt(mean_squared_error(observation_variety['成熟期（d）'], pre_maturity))
    nrmse_maturity = rmse_maturity / (sum(observation_variety['成熟期（d）']) / len(observation_variety['成熟期（d）']))
    r2_maturity = r2_score(observation_variety['成熟期（d）'], pre_maturity)
    print("rmse_maturity:", rmse_maturity)
    print("nrmse_maturity:", nrmse_maturity)
    print("r2 score_maturity:", r2_maturity)

    rmse_yield = sqrt(mean_squared_error(observation_variety['实际产量（kg/hm2）'], pre_yield))
    nrmse_yield = rmse_yield / (
                sum(observation_variety['实际产量（kg/hm2）']) / len(observation_variety['实际产量（kg/hm2）']))
    r2_yield = r2_score(observation_variety['实际产量（kg/hm2）'], pre_yield)
    print("rmse_yield:", rmse_yield)
    print("nrmse_yield:", nrmse_yield)
    print("r2 score_yield:", r2_yield)

    import matplotlib.pyplot as plt

    # 绘制组图
    # fig, axes = plt.subplots(nrows=1, ncols=3, figsize=(15, 5))
    fig, axes = plt.subplots(nrows=1, ncols=5, figsize=(25, 5))

    # 示例数据
    # x1 = obs_topspike_2.values
    x2 = observation_variety['抽穗期（d）'].values
    # x3 = obs_flowering_2.values
    x4 = observation_variety['成熟期（d）'].values
    x5 = observation_variety['实际产量（kg/hm2）'].values
    # y1 = pre_topspike_2.values
    y2 = pre_heading
    # y3 = pre_flowering_2.values
    y4 = pre_maturity
    y5 = pre_yield

    # 在每个子图上绘制不同的图形
    # axes[0].scatter(x1, y1)
    # # 添加拟合线
    # coefficients = np.polyfit(x1, y1, 1)
    # polynomial = np.poly1d(coefficients)
    # x_values = np.linspace(min(x1), max(x1), 100)
    # y_values = polynomial(x_values)
    # axes[0].plot(x_values, y_values, color='r')
    # # 设置横纵坐标范围
    # min1 = 50
    # # min1 = 90
    # max1 = 160
    # axes[0].plot([min1, max1], [min1, max1], color='gray', linestyle='--')  # 添加1比1线
    # axes[0].set_xlim(min1, max1)  # 设置 x 轴范围
    # axes[0].set_ylim(min1, max1)  # 设置 y 轴范围
    # txt = 'R2 = ' + str(round(r2_topspike, 2)) + '\n' + 'RMSE = ' + str(
    #     round(rmse_topspike, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_topspike, 2)) + '\n'
    # axes[0].text(min1 + 15, max1 - 25, txt)
    # axes[0].set_title('topspike')

    axes[1].scatter(x2, y2)
    # 添加拟合线
    coefficients = np.polyfit(x2, y2, 1)
    polynomial = np.poly1d(coefficients)
    x_values = np.linspace(min(x2), max(x2), 100)
    y_values = polynomial(x_values)
    axes[1].plot(x_values, y_values, color='r')
    # 设置横纵坐标范围
    min1 = 60
    # min1 = 120
    max1 = 120
    axes[1].plot([min1, max1], [min1, max1], color='gray', linestyle='--')  # 添加1比1线
    axes[1].set_xlim(min1, max1)  # 设置 x 轴范围
    axes[1].set_ylim(min1, max1)  # 设置 y 轴范围
    txt = 'R2 = ' + str(round(r2_heading, 2)) + '\n' + 'RMSE = ' + str(
        round(rmse_heading, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_heading, 2)) + '\n'
    axes[1].text(min1 + 15, max1 - 25, txt)
    axes[1].set_title('heading')

    # axes[2].scatter(x3, y3)
    # # 添加拟合线
    # coefficients = np.polyfit(x3, y3, 1)
    # polynomial = np.poly1d(coefficients)
    # x_values = np.linspace(min(x3), max(x3), 100)
    # y_values = polynomial(x_values)
    # axes[2].plot(x_values, y_values, color='r')
    # # 设置横纵坐标范围
    # min1 = 80
    # # min1 = 120
    # max1 = 200
    # axes[2].plot([min1, max1], [min1, max1], color='gray', linestyle='--')  # 添加1比1线
    # axes[2].set_xlim(min1, max1)  # 设置 x 轴范围
    # axes[2].set_ylim(min1, max1)  # 设置 y 轴范围
    # txt = 'R2 = ' + str(round(r2_flowering, 2)) + '\n' + 'RMSE = ' + str(
    #     round(rmse_flowering, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_flowering, 2)) + '\n'
    # axes[2].text(min1 + 15, max1 - 25, txt)
    # axes[2].set_title('flowering')

    axes[3].scatter(x4, y4)
    # 添加拟合线
    coefficients = np.polyfit(x4, y4, 1)
    polynomial = np.poly1d(coefficients)
    x_values = np.linspace(min(x4), max(x4), 100)
    y_values = polynomial(x_values)
    axes[3].plot(x_values, y_values, color='r')
    # 设置横纵坐标范围
    min2 = 100
    # min2 = 170
    max2 = 160
    axes[3].plot([min2, max2], [min2, max2], color='gray', linestyle='--')  # 添加1比1线
    axes[3].set_xlim(min2, max2)  # 设置 x 轴范围
    axes[3].set_ylim(min2, max2)  # 设置 y 轴范围
    txt = 'R2 = ' + str(round(r2_maturity, 2)) + '\n' + 'RMSE = ' + str(
        round(rmse_maturity, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_maturity, 2)) + '\n'
    axes[3].text(min2 + 15, max2 - 25, txt)
    axes[3].set_title('maturity')

    axes[4].scatter(x5, y5)
    # 添加拟合线
    coefficients = np.polyfit(x5, y5, 1)
    polynomial = np.poly1d(coefficients)
    x_values = np.linspace(min(x5), max(x5), 100)
    y_values = polynomial(x_values)
    axes[4].plot(x_values, y_values, color='r')
    # 设置横纵坐标范围
    # min3 = 5000
    # max3 = 8500
    min3 = 4500
    max3 = 12500
    axes[4].plot([min3, max3], [min3, max3], color='gray', linestyle='--')  # 添加1比1线
    axes[4].set_xlim(min3, max3)  # 设置 x 轴范围
    axes[4].set_ylim(min3, max3)  # 设置 y 轴范围
    txt = 'R2 = ' + str(round(r2_yield, 2)) + '\n' + 'RMSE = ' + str(
        round(rmse_yield, 2)) + ' kg/ha' + '\n' + 'nRMSE = ' + str(round(nrmse_yield, 2)) + '\n'
    axes[4].text(min3 + 500, max3 - 1000, txt)
    axes[4].set_title('yield')

    # 调整子图之间的间距
    plt.tight_layout()

    # 显示图形
    plt.show()















