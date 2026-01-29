###  Y/M/D 2023/08/04_Mia_lzy
###  This function is to calculate phenology, yield, water on wheat. #暂未模拟水分胁迫下的产量

import pandas as pd
import numpy as np
from Phenology_Wheat import DayLength, Temperature_3_hours, Daily_thermal_effect, Daily_photoperiod_effect, Daily_vernalization_effect
from Yield_Wheat import Calculate_FDTGA_canopy_photosynthetic, Calculate_GAI, Calculate_PARCAN, Calculate_respiratory
from Soil_water_balance import Root_RLV2, Soil_layer_all3
# from Soil_water_balance import Root_RLV2, Soil_layer_all2

################################################
### wheat phenology, yield, and water module ###
################################################


def Phenology_yield_water(weather, para, management, SOILPROP, SW0, I, t = 1):
    '''

    :param weather: 气象数据
    :param para: 品种参数
    :param management: 管理措施参数
    :param SOILPROP: 土壤参数
    :param SW0: 土壤初始各层含水量
    :param I: 灌溉量，cm
    :param t: 时间步长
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
    latitude = management['latitude']
    seed_weight = int(management['seed_weight'])

    ### change planting date and emerging date format from date format into day_of_year format
    sowdate_doy = DayLength.Doy(sowdate)
    emedate_doy = DayLength.Doy(emedate)

    ### ecotype coeffecients
    Po = 20         ### critical photoperiod /h

    PDT_DR = 10    ### double ridges stage 二棱期
    PDT_TS = 14.5     ### Jointing stage 顶小穗形成期/拔节期
    # PDT_BT = 21     ### booting stage  四分体期/孕穗期
    PDT_HD = 26.8     ### heading  抽穗期
    PDT_FL = 31     ### flowering  开花期
    PDT_GF = 39     ### grain_filling  灌浆期
    PDT_MT = 56     ### maturity  成熟期

    ### cultival parameters
    TS = para['TS']
    PS = para['PS']
    PVT = para['PVT']
    IE = para['IE']
    FDF = para['FDF']
    PLMX = para['PLMX']
    SLA = para['SLA']
    HI = para['HI']

    # RTE24Sum = 0
    # GDD = 0
    PDT = 0
    VD = 0  # initialized vernalization days
    # Yield = 0
    TBiomass = seed_weight/2  # Sowing seed weight
    TDRW = 0 ########???????????????????????????????????
    ROOTwt = 0
    sum_RTDEP = 0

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
    ROOTwt_array = []
    LAI_array = []
    SW4_array = []
    SW3_array = []
    SW2_array = []
    SW1_array = []
    SW0_array = []
    aaa_array = []
    bbb_array = []
    date_array = []


    isEmerging = True
    hasVernalized = False  # assume that this crop has not vernalized.


    # for i in range(sowdate_doy, len(weather)):   ### start simulation from planting.
    for i_doy in range(emedate_doy, len(weather)):      ### start simulation from emerging.
        print('this is ' + str(i_doy-emedate_doy) + 'th time')

        # # 设置断点
        # if i_doy-emedate_doy == 16:
        #     pdb.set_trace()

        Tmax = weather["Tmax"][i_doy-1]   # input maxmum temperature from weather
        Tmin = weather["Tmin"][i_doy-1]   # input minmum temperature from weather
        date = weather["date"][i_doy-1]   # input the data of the whole year of planting date
        dSUNH = weather["SH"][i_doy-1]
        Srad = weather["SRAD"][i_doy-1]
        rain = weather["RAIN"][i_doy-1]
        date_array.append(date)

        DL = DayLength.DayLength(date, latitude)
        # print('DL = ', DL)
        doy = int(DayLength.Doy(date))
        # print(paste("DL=",DL))
        T = Temperature_3_hours.Temperature_3_hours(Tmin, Tmax)     # calculate 3-hours temperature
        Tday = Temperature_3_hours.Temperature_daytime(Tmin, Tmax)
        Tmean = (Tmax+Tmin)/2
        # DPE = 0

        if (isEmerging):    # simulate from emergence
            DPE = 0

            if PDT < PDT_HD or hasVernalized == False:   ### simulating from emerging to heading/earing
                if PDT < PDT_DR:
                    Tb = 0
                    To = 20
                    Tm = 32

                if PDT >= PDT_DR:
                    Tb = 3.3
                    To = 22
                    Tm = 32

                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DVE = Daily_vernalization_effect.DVE(PVT, T, VD)
                RPE = Daily_photoperiod_effect.DPE(Po, DL, PS)
                # print('RPE = ', RPE)
                # print('DL = ', DL)
                VD = VD + DVE    ### VD vernalization days
                if VD < 0:  #when start simulating, in the first day, maybe DVE<0, but VD must >0.
                    VD = 0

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
                if VP >= 1 and PDT > PDT_TS and PDT < PDT_HD:
                    DTS = RPE + (1-RPE)*(PDT-PDT_TS)/(PDT_HD-PDT_TS)
                    hasVernalized = True
                DPE = DTE * DTS * IE

            if PDT >= PDT_HD and PDT < PDT_GF and hasVernalized == True:    ### simulating from heading/earing to the beginning of grain_filling
                Tb = 8
                To = 25
                Tm = 35
                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DPE = DTE
                # DPE = DTE * DTS
                # print('DTS:', DTS)

            if PDT >= PDT_GF and PDT < PDT_MT and hasVernalized == True:   ### simulating from the beginning of grain_filling to maturity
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



        ############################
        ###### calculate yield #####
        ############################

        TBiomass = TBiomass + TDRW  #TBiomass means total biomass
        # print('TBiomass = ', TBiomass)

        # ### assimaltion partition
        GAI = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[0]
        # print(GAI)
        LAI = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[3]
        LAI_array.append(LAI)



        # calculate PARCAN, photosynthetically active radiation at canopy
        PARCAN = Calculate_PARCAN.PARCAN(latitude, dSUNH, DL, doy)
        # print('PANCAN = ', PARCAN)

        ### calculate canopy photosynthetic
        FDTGA = Calculate_FDTGA_canopy_photosynthetic.FDTGA(doy, DL, GAI, PARCAN, PLMX, latitude)

        # calculate respiratory
        TDRW = Calculate_respiratory.Respiratory(FDTGA, Tmean, Tday)

        if TDRW < 0:
            print('TDRW = ',TDRW)
        # TOPSF = ATOPWT/TOPWT
        # Yield = Yield + WSP * 0.8 * 1.125 * TOPSF
        # Yield = Yield +  0.8 * 1.125 * TOPSF_times_WSP
        TDRW_array.append(TDRW)
        TBiomass_array.append(TBiomass)


        # print('TBiomass',TBiomass)

        TOPSF_times_WSP = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[1]
        # print('TOPSF_times_WSP',TOPSF_times_WSP)

        ROOTwt = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[2]
        ROOTwt_array.append(ROOTwt)

        Yield = 0.8 * 1.125 * TOPSF_times_WSP   # Noted that yield is not an accumulation value.
        # print('Yield = ', Yield)
            # print('WSP = ', WSP)
            # print('TOPSF = ', TOPSF)
            # print('TOPSF_times_WSP = ', TOPSF_times_WSP)


        ############################
        ###### water balance  ######
        ############################

        RTDEP = Root_RLV2.daily_DRTDEP(Tmax, Tmin, Tb, Tm)
        sum_RTDEP = sum_RTDEP + RTDEP
        WTD = 500
        WEATHER = {'Srad': Srad, 'Tmin': Tmin, 'Tmax': Tmax, 'RAIN': rain}
        SW4,SW3,SW2,SW1,SW0,aaa,bbb,Pinf,Runoff = Soil_layer_all3.Soil_layer_daily_water(WEATHER, LAI, PDT, HI, TBiomass, SLA, SOILPROP, sum_RTDEP, SW0, I, WTD, Flood, t =1)
        SW4_array.append(SW4)
        SW3_array.append(SW3)
        SW2_array.append(SW2)
        SW1_array.append(SW1)
        SW0_array.append(SW0)
        aaa_array.append(aaa)
        bbb_array.append(bbb)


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

            if PDT >= PDT_TS and topspikeYearAndDay == 0:    ### output the spikelets date
                topspike_date = date
                topspike_doy = DayLength.Doy(date)
                durationTS_sow = int(i_doy - sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationTS_sow < 0 :
                    durationTS_sow = durationTS_sow + 365

                # results['durationTS_sow_PTEP'] = PDT
                results['durationTS_sow'] = durationTS_sow
                results['topspike_date'] = topspike_date
                topspikeYearAndDay = 1     ### means this crop is flowering.

            if PDT >= PDT_HD and headingYearAndDay == 0:    ### output the heading date
                heading_date = date
                heading_doy = DayLength.Doy(date)
                durationHD_sow = int(i_doy - sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationHD_sow < 0 :
                    durationHD_sow = durationHD_sow + 365

                # results['durationHD_sow_PTEP'] = PDT
                results['durationHD_sow'] = durationHD_sow
                results['heading_date'] = heading_date
                headingYearAndDay = 1     ### means this crop is heading.

            if PDT >= PDT_FL and anthesisYearAndDay == 0:    ### output the flowering date
                flowering_date = date
                flowering_doy = DayLength.Doy(date)
                durationR1_sow = int(i_doy - sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationR1_sow < 0 :
                    durationR1_sow = durationR1_sow + 365

                results['durationR1_sow'] = durationR1_sow
                results['floweing_date'] = flowering_date
                anthesisYearAndDay = 1     ### means this crop is flowering.

            if PDT >= PDT_GF and startfillingYearAndDay == 0:   ### output the grain_filling date
                startfilling_date = date
                startfilling_doy = DayLength.Doy(date)
                durationR5_sow = int(i_doy - sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationR5_sow < 0 :
                    durationR5_sow = durationR5_sow + 365

                results['durationGF_sow'] = durationR5_sow
                results['startfilling_date'] = startfilling_date
                startfillingYearAndDay = 1    ### means this crop starts to filling.

            if PDT >= PDT_MT:            ### output the maturity date
                maturity_date = date
                maturity_doy = DayLength.Doy(date)
                durationR7_sow = int(i_doy - sowdate_doy)
                # print('i = ',i)
                # print('sow_date',sowdate_doy)

                #非跨年，即当年播种，当年收获
                if durationR7_sow < 0 :
                    durationR7_sow = durationR7_sow + 365

                results['durationR7_sow'] = durationR7_sow
                results['maturity_date'] = maturity_date
                maturityYearAndDay = 1     ### means this crop is mature.
                # print(i_doy - sowdate_doy)


                break
            df_dict = {'date':date_array,'PDT': PDT_array, 'DPE': DPE_array, 'TDRW': TDRW_array, 'TBiomass_array':TBiomass_array, 'ROOTwt_array':ROOTwt_array,'LAI':LAI_array,'SW4_array':SW4_array,'SW4_array':SW3_array,'SW2_array':SW2_array,'SW1_array':SW1_array,'SW0_array':SW0_array,'aaa_array':aaa_array,'bbb_array':bbb_array}
            # df = pd.DataFrame(PDT_array, DPE_array)
            df = pd.DataFrame(df_dict)
            # df.to_csv('D:/Mia/prediction_02_process.csv')
            output_csv_path = os.path.join(current_folder, 'prediction_02_process.csv')
            df.to_csv(output_csv_path, index=False)

    print(results)

    # return results, df, Yield
    return results, Yield



if __name__ == "__main__":

###  input weather data
    # weather = pd.read_csv('D:/Mia/DONGTAI2005_2.csv',encoding='ANSI')
    # weather = pd.read_csv('D:/Mia/DONGTAI2005.csv', encoding='ANSI')
    # HI = 0.45  # HI, a input parameter. HI = 0.35/0.40/0.45

    # para = {'TS': 1, 'PS': 0.001, 'PVT': 0, 'IE': 1.0, 'FDF': 0.9, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 1, 'PS': 0.001, 'PVT': 0, 'IE': 1.1, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 1.2, 'PS': 0.001, 'PVT': 0, 'IE': 1.1, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.7, 'PS': 0.001, 'PVT': 15, 'IE': 1.1, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.7, 'PS': 0.001, 'PVT': 14, 'IE': 1.1, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.7, 'PS': 0.001, 'PVT': 13, 'IE': 1.1, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.7, 'PS': 0.001, 'PVT': 12, 'IE': 1.1, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.7, 'PS': 0.001, 'PVT': 25, 'IE': 1.1, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.78, 'PS': 0.001, 'PVT': 28, 'IE': 1.2, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.78, 'PS': 0.005, 'PVT': 25, 'IE': 0.6, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.78, 'PS': 0.005, 'PVT': 18, 'IE': 0.55, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.78, 'PS': 0.005, 'PVT': 16, 'IE': 0.55, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.78, 'PS': 0.005, 'PVT': 14, 'IE': 0.55, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.78, 'PS': 0.005, 'PVT': 12, 'IE': 0.55, 'FDF': 0.85, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.78, 'PS': 0.005, 'PVT': 12, 'IE': 0.55, 'FDF': 0.83, 'PLMX': 35, 'SLA': 0.0030}
    # para = {'TS': 0.78, 'PS': 0.005, 'PVT': 11, 'IE': 0.55, 'FDF': 0.80, 'PLMX': 40, 'SLA': 0.0028}
    # para = {'TS': 0.78, 'PS': 0.005, 'PVT': 11, 'IE': 0.55, 'FDF': 0.80, 'PLMX': 36, 'SLA': 0.0030}   ###weather = DONGTAI2005

    # para = {'TS': 0.65, 'PS': 0.005, 'PVT': 8, 'IE': 0.55, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0030}

    #1
    # para = {'TS': 0.75, 'PS': 0.005, 'PVT': 8, 'IE': 0.55, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0030}
    # para = {'TS': 1.05, 'PS': 0.0050, 'PVT': 0, 'IE': 0.68, 'FDF': 0.75, 'PLMX': 60, 'SLA': 0.0045}
    # para = {'TS': 1.2, 'PS': 0.0020, 'PVT': 12, 'IE': 0.50, 'FDF': 0.75, 'PLMX': 60, 'SLA': 0.0045}
    # para = {'TS': 1, 'PS': 0.004, 'PVT': 2, 'IE': 0.50, 'FDF': 0.75, 'PLMX': 60, 'SLA': 0.0045}
    # para = {'TS': 0.65, 'PS': 0.005, 'PVT': 8, 'IE': 0.55, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0025, 'HI':0.45}  # 品种1，最终参数

    #2
    # para = {'TS': 1.2, 'PS': 0.0030, 'PVT': 9, 'IE': 0.65, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0030}
    # para = {'TS': 1.2, 'PS': 0.0030, 'PVT': 9, 'IE': 0.65, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0030, 'HI':0.45}  # 品种2，最终参数

    # 3
    # para = {'TS': 1.5, 'PS': 0.005, 'PVT': 18, 'IE': 0.80, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0030}
    # para = {'TS': 1.2, 'PS': 0.0045, 'PVT': 15, 'IE': 0.65, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0030}
    # para = {'TS': 1.1, 'PS': 0.0033, 'PVT': 16, 'IE': 0.65, 'FDF': 0.64, 'PLMX': 36, 'SLA': 0.0030, 'HI':0.45}  # 品种3，最终参数

    # 4
    # para = {'TS': 1.1, 'PS': 0.0033, 'PVT': 16, 'IE': 0.65, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0030}
    # para = {'TS': 1.3, 'PS': 0.0030, 'PVT': 19, 'IE': 0.65, 'FDF': 0.64, 'PLMX': 35, 'SLA': 0.0031, 'HI':0.45} # 品种4，最终参数

    # 5
    # para = {'TS': 1.1, 'PS': 0.0033, 'PVT': 16, 'IE': 0.65, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0030}
    # para = {'TS': 1.35, 'PS': 0.0035, 'PVT': 19, 'IE': 0.65, 'FDF': 0.73, 'PLMX': 33, 'SLA': 0.0030, 'HI':0.40} # 品种5，最终参数

    # 6
    # para = {'TS': 1.2, 'PS': 0.004, 'PVT': 25, 'IE': 0.68, 'FDF': 0.75, 'PLMX': 32, 'SLA': 0.0035, 'HI':0.40} # 品种6，测试
    # para = {'TS': 1.05, 'PS': 0.0050, 'PVT': 19, 'IE': 0.68, 'FDF': 0.75, 'PLMX': 40, 'SLA': 0.0026, 'HI':0.45}  # 品种6，测试
    # para = {'TS': 1.05, 'PS': 0.0050, 'PVT': 19, 'IE': 0.68, 'FDF': 0.75, 'PLMX': 32, 'SLA': 0.0035, 'HI':0.40}  # 品种6，最终参数

    # 7
    # para = {'TS': 1.2, 'PS': 0.004, 'PVT': 25, 'IE': 0.68, 'FDF': 0.75, 'PLMX': 60, 'SLA': 0.0045} # 品种7，测试
    # para = {'TS': 1.2, 'PS': 0.0045, 'PVT': 15, 'IE': 0.68, 'FDF': 0.75, 'PLMX': 32, 'SLA': 0.0033, 'HI':0.40} # 品种7，最终参数

    # 8
    # para = {'TS': 1.2, 'PS': 0.0048, 'PVT': 12, 'IE': 0.68, 'FDF': 0.68, 'PLMX': 60, 'SLA': 0.0045} # 品种8，测试，更符合春性的品种特点
    # para = {'TS': 1.2, 'PS': 0.004, 'PVT': 25, 'IE': 0.68, 'FDF': 0.68, 'PLMX': 30, 'SLA': 0.0033, 'HI':0.40} # 品种8，最终参数

    # 9
    # para = {'TS': 1.2, 'PS': 0.0055, 'PVT': 18, 'IE': 0.70, 'FDF': 0.64, 'PLMX': 60, 'SLA': 0.0045}
    # para = {'TS': 3.0, 'PS': 0.0008, 'PVT': 26, 'IE': 1.05, 'FDF': 1.05, 'PLMX': 60, 'SLA': 0.0045}
    # para = {'TS': 1.0, 'PS': 0.006, 'PVT': 18, 'IE': 0.80, 'FDF': 0.80, 'PLMX': 60, 'SLA': 0.0045}
    # para = {'TS': 2.2, 'PS': 0.003, 'PVT': 25, 'IE': 0.85, 'FDF': 0.85, 'PLMX': 60, 'SLA': 0.0045}
    # para = {'TS': 1.2, 'PS': 0.005, 'PVT': 25, 'IE': 0.85, 'FDF': 0.85, 'PLMX': 55, 'SLA': 0.0055, 'HI':0.55}  # 品种9，最终品种参数

    # 10
    # para = {'TS': 1.0, 'PS': 0.009, 'PVT': 18, 'IE': 1.15, 'FDF': 0.75, 'PLMX': 60, 'SLA': 0.0045}  #品种10，测试，除拔节期以外，其他时期的结果都好。
    # para = {'TS': 3.5, 'PS': 0.0090, 'PVT': 18, 'IE': 1.05, 'FDF': 1.05, 'PLMX': 60, 'SLA': 0.0055, 'HI': 0.55}
    # para = {'TS': 1.5, 'PS': 0.0010, 'PVT': 30, 'IE': 0.75, 'FDF': 0.65, 'PLMX': 35, 'SLA': 0.0030, 'HI': 0.40}
    para = {'TS': 3.5, 'PS': 0.0008, 'PVT': 18, 'IE': 1.05, 'FDF': 1.05, 'PLMX': 60, 'SLA': 0.0055, 'HI':0.55}  # 品种10，最终品种参数


    # weather = pd.read_csv('D:/Mia/DONGTAI2005_2.csv',encoding='ANSI')
    # weather = pd.read_csv('D:/Mia/DONGTAI2005.csv', encoding='ANSI')
    # management = pd.read_csv('D:/Mia/management_01.csv',encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_01.csv', encoding='ANSI')

    # management = pd.read_csv('D:/Mia/management_02_train.csv', encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_02_train.csv', encoding='ANSI')
    # management = pd.read_csv('D:/Mia/management_02_test.csv', encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_02_test.csv', encoding='ANSI')

    import os
    import pandas as pd
    # 获取当前文件所在的文件夹路径
    current_folder = os.path.dirname(os.path.abspath(__file__))
    # 构建csv文件的路径
    csv_file_path_management = os.path.join(current_folder, 'management_02_test.csv')
    csv_file_path_observation = os.path.join(current_folder, 'observation_02_test.csv')
    # csv_file_path_management = os.path.join(current_folder, 'management_02_train.csv')
    # csv_file_path_observation = os.path.join(current_folder, 'management_02_train.csv')
    # 读取csv文件
    management = pd.read_csv(csv_file_path_management, encoding='ANSI')
    observation = pd.read_csv(csv_file_path_observation, encoding='ANSI')

# predication = []

    # SOILPROP
    NLAYR = 4
    DLAYR = [10, 10, 10, 10]  # depth of each layer of soil(cm)
    DS = [10, 20, 30, 40]  # Cumulative depth in soil layer L (cm)
    DUL = [0.52, 0.53, 0.55, 0.56]
    # DUL1 = 0.096  # DUL means field water capacity,the same as SWFC.
    # Ksw1 = 21  #Its unit is cm/h, Ksw means Soil Saturated Hydraulic Conductivity. the same as KSAT.
    SAT = [0.63, 0.59, 0.58, 0.57]
    LL = [0.28, 0.29, 0.30, 0.30]
    # LL1 = 0.025
    BD = [1.31, 1.27, 1.27, 1.30]  # soil bulk density(g/cm3), a soil physical parameter
    CN = 75  ###具体见肖浏俊师兄的PPT，Williams-SCS curve number (CN)????????????????????????????????????????

    SOILPROP = {'NLAYR': NLAYR, 'DLAYR': DLAYR, 'DS': DS, 'DUL': DUL, 'SAT': SAT, 'LL': LL, 'BD': BD, 'CN': CN}
    WTD = 500
    I = 0
    t = 1

    SW0 = [0.28, 0.29, 0.30, 0.30]
    # Flood = True
    Flood = False



    order = []
    pre_topspike = []
    pre_heading = []
    pre_flowering = []
    pre_maturity = []
    pre_yield = []

    # ID_variety = 1
    # ID_variety = 2
    ID_variety = 10
    management_variety = management[management['ID_variety'] == ID_variety]
    observation_variety = observation[observation['ID_variety'] == ID_variety]
    for i in range(len(management_variety)):
        print('i = ', i)
        management_i = management_variety.iloc[i]
        year = management_i['year']
        ID_station = management_i['ID_station']
        # weather_str = 'D:/Mia/' +str(ID_station) + '_' + str(year) +'.csv'
        weather_str = os.path.join(current_folder, str(ID_station) + '_' + str(year) + '.csv')
        weather = pd.read_csv(weather_str, encoding='ANSI')
        # prediction = Phenology_yield(weather, para, management_i)
        prediction = Phenology_yield_water(weather, para, management_i, SOILPROP, SW0, I, t =1)
        pre_topspike.append(prediction[0]['durationTS_sow'])
        pre_heading.append(prediction[0]['durationHD_sow'])
        pre_flowering.append(prediction[0]['durationR1_sow'])
        pre_maturity.append(prediction[0]['durationR7_sow'])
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
    PVT = para['PVT']
    IE = para['IE']
    FDF = para['FDF']
    PLMX = para['PLMX']
    SLA = para['SLA']
    HI = para['HI']

    data = {'order':order,
            'TS':TS,
            'PS':PS,
            'PVT':PVT,
            'IE':IE,
            'FDF':FDF,
            'PLMX':PLMX,
            'SLA':SLA,
            'HI':HI,
            'obs_spike':observation_variety['拔节期（d）'].values,
            'topspike': pre_topspike,
            'obs_heading':observation_variety['抽穗期（d）'].values,
            'heading': pre_heading,
            'obs_flowering':observation_variety['开花期（d）'].values,
            'flowering': pre_flowering,
            'obs_maturity':observation_variety['全生育期（d）'].values,
            'maturity': pre_maturity,
            'obs_yield':observation_variety['实际产量（kg/hm2）'].values,
            'yield': pre_yield}
    # 将字典转换为数据框
    df = pd.DataFrame(data)
    # 将数据框打印出来
    print(df)
    # df.to_csv('D:/Mia/prediction_02_train.csv')
    # df.to_csv('D:/Mia/prediction_02_test.csv')
    # output_csv_path = os.path.join(current_folder, 'prediction_02_train.csv')
    output_csv_path = os.path.join(current_folder, 'prediction_02_test.csv')
    df.to_csv(output_csv_path, index=False)


    from sklearn.metrics import mean_squared_error
    from sklearn.metrics import r2_score
    from math import sqrt

    res_heading = []
    res_maturity = []
    res_yield = []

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
    nrmse_heading = rmse_heading /(sum(observation_variety['抽穗期（d）'])/len(observation_variety['抽穗期（d）']))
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
    nrmse_maturity = rmse_maturity /(sum(observation_variety['全生育期（d）']) / len(observation_variety['全生育期（d）']))
    r2_maturity = r2_score(observation_variety['全生育期（d）'], pre_maturity)
    print("rmse_maturity:", rmse_maturity)
    print("nrmse_maturity:", nrmse_maturity)
    print("r2 score_maturity:", r2_maturity)

    rmse_yield = sqrt(mean_squared_error(observation_variety['实际产量（kg/hm2）'], pre_yield))
    nrmse_yield = rmse_yield / (sum(observation_variety['实际产量（kg/hm2）']) / len(observation_variety['实际产量（kg/hm2）']))
    r2_yield = r2_score(observation_variety['实际产量（kg/hm2）'], pre_yield)
    print("rmse_yield:", rmse_yield)
    print("nrmse_yield:", nrmse_yield)
    print("r2 score_yield:", r2_yield)


    import matplotlib.pyplot as plt

    # 绘制组图
    # fig, axes = plt.subplots(nrows=1, ncols=3, figsize=(15, 5))
    fig, axes = plt.subplots(nrows=1, ncols=5, figsize=(25, 5))

    # 示例数据
    x1 = obs_topspike_2.values
    x2 = observation_variety['抽穗期（d）'].values
    x3 = obs_flowering_2.values
    x4 = observation_variety['全生育期（d）'].values
    x5 = observation_variety['实际产量（kg/hm2）'].values
    y1 = pre_topspike_2.values
    y2 = pre_heading
    y3 = pre_flowering_2.values
    y4 = pre_maturity
    y5 = pre_yield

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
    txt = 'R2 = ' + str(round(r2_yield, 2)) + '\n' + 'RMSE = ' + str(round(rmse_yield, 2))  + ' kg/ha' + '\n' + 'nRMSE = ' + str(round(nrmse_yield, 2)) + '\n'
    axes[4].text(min3+500, max3-1000, txt)
    axes[4].set_title('yield')

    # 调整子图之间的间距
    plt.tight_layout()

    # 显示图形
    plt.show()















