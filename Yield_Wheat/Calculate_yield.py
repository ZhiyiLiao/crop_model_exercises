###  Y/M/D 2023/08/04_Mia_lzy
###  This function is to calculate phenology and yield.

import pandas as pd
from Phenology_Wheat import DayLength, Temperature_3_hours, Daily_thermal_effect, Daily_photoperiod_effect, Daily_vernalization_effect
from Yield_Wheat import Calculate_FDTGA_canopy_photosynthetic, Calculate_GAI, Calculate_PARCAN, Calculate_respiratory


########################################
### wheat phenology and yield module ###
########################################


def Phenology_yield(weather, para, management, HI):
    '''

    :param weather: 气象数据
    :param para: 品种参数
    :param management: 管理措施参数
    :param HI: 收获指数
    :return:
        results，输出结果
        Yield，产量，kg/ha
    '''

    HI = 0.40  #HI, a input parameter. HI = 0.35/0.40/0.45

    sowdate = management['sowdate'][0]
    emedate = management['emedate'][0]
    latitude = management['latitude'][0]
    seed_weight = int(management['seed_weight'][0])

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
    PLMX = para['PLMX']
    SLA = para['SLA']

    # RTE24Sum = 0
    # GDD = 0
    PDT = 0
    VD = 0  # initialized vernalization days
    # Yield = 0
    TBiomass = seed_weight/2  # Sowing seed weight
    TDRW = 0 ########???????????????????????????????????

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
    for i_doy in range(emedate_doy, len(weather)):      ### start simulation from emerging.
        print('this is ' + str(i_doy-emedate_doy) + 'th time')
        Tmax = weather["Tmax"][i_doy-1]   # input maxmum temperature from weather
        Tmin = weather["Tmin"][i_doy-1]   # input minmum temperature from weather
        date = weather["date"][i_doy-1]   # input the data of the whole year of planting date
        dSUNH = weather["SH"][i_doy-1]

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
                    DTS = DTE  + (1-RPE)*(PDT-PDT_TS)/(PDT_head-PDT_TS)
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




        ############################
        ###### calculate yield #####
        ############################

        TBiomass = TBiomass + TDRW  #TBiomass means total biomass
        # print('TBiomass = ', TBiomass)

        # ### assimaltion partition
        GAI = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[0]
        # print(GAI)

        # calculate PARCAN, photosynthetically active radiation at canopy
        PARCAN = Calculate_PARCAN.PARCAN(latitude, dSUNH, DL, doy)

        ### calculate canopy photosynthetic
        FDTGA = Calculate_FDTGA_canopy_photosynthetic.FDTGA(doy, DL, GAI, PARCAN, PLMX, latitude)

        # calculate respiratory
        TDRW = Calculate_respiratory.Respiratory(FDTGA, Tmean, Tday)

        TOPSF_times_WSP = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[1]
        # TOPSF = ATOPWT/TOPWT
        # Yield = Yield + WSP * 0.8 * 1.125 * TOPSF
        # Yield = Yield +  0.8 * 1.125 * TOPSF_times_WSP
        Yield = 0.8 * 1.125 * TOPSF_times_WSP   # Noted that yield is not an accumulation value.
        # print('Yield = ', Yield)
            # print('WSP = ', WSP)
            # print('TOPSF = ', TOPSF)
            # print('TOPSF_times_WSP = ', TOPSF_times_WSP)



        if (i_doy-sowdate_doy == 710):   ### 710 = 365*2  if this crop has not been mature in 2 years, we assumed that it has died.
            durationR1_sow = 9999
            durationR5_sow = 9999
            durationR7_sow = 9999
            results['durationR1_sow'] = durationR1_sow
            results['durationR5_sow'] = durationR5_sow
            results['durationR7_sow'] = durationR7_sow
            break

        else:
            if PDT >= PDT_head and anthesisYearAndDay == 0:    ### output the flowering date
                flowering_date = date
                flowering_doy = DayLength.Doy(date)
                durationR1_sow = int(i_doy - sowdate_doy)
                results['durationR1_sow'] = durationR1_sow
                results['floweing_date'] = flowering_date
                anthesisYearAndDay = 1     ### means this crop is flowering.

            if PDT >= PDT_grai and startfillingYearAndDay == 0:   ### output the grain_filling date
                startfilling_date = date
                startfilling_doy = DayLength.Doy(date)
                durationR5_sow = int(i_doy - sowdate_doy)
                results['durationR5_sow'] = durationR5_sow
                results['startfilling_date'] = startfilling_date
                startfillingYearAndDay = 1    ### means this crop starts to filling.

            if PDT >= PDT_matu:            ### output the maturity date
                maturity_date = date
                maturity_doy = DayLength.Doy(date)
                durationR7_sow = int(i_doy - sowdate_doy)
                # print('i = ',i)
                # print('sow_date',sowdate_doy)
                results['durationR7_sow'] = durationR7_sow
                results['maturity_date'] = maturity_date
                maturityYearAndDay = 1     ### means this crop is mature.
                # print(i_doy - sowdate_doy)

                df_dict = {'PDT': PDT_array, 'DPE': DPE_array}
                # df = pd.DataFrame(PDT_array, DPE_array)
                df = pd.DataFrame(df_dict)
                break

    # return results, df, Yield
    return results, Yield


if __name__ == "__main__":

    # weather = pd.read_csv('D:/Mia/DONGTAI2005.csv',encoding='ANSI')
    # management = pd.read_csv('D:/Mia/management_01.csv',encoding='ANSI')

    import os
    import pandas as pd
    # 获取当前文件所在的文件夹路径
    current_folder = os.path.dirname(os.path.abspath(__file__))
    # 构建csv文件的路径
    csv_file_path_weather = os.path.join(current_folder, 'DONGTAI2005.csv')
    csv_file_path_management = os.path.join(current_folder, 'management_01.csv')
    weather = pd.read_csv(csv_file_path_weather, encoding='ANSI')
    management = pd.read_csv(csv_file_path_management, encoding='ANSI')

    # print(sowdate)
    # print(emedate)
    # para = {'TS': 1, 'PS': 0.001, 'PVT': 0, 'IE': 1, 'FDF': 0.9, 'PLMX': 50, 'SLA': 0.0030}
    para = {'TS': 1, 'PS': 0.001, 'PVT': 0, 'IE': 1, 'FDF': 0.9, 'PLMX': 40, 'SLA': 0.0030}
        #PLMX = 50, the unit is kg CO2/hm2/h, means the maximum photosynthetic rate, and this value is from LiuTiemei's dissertation.
        #SLA = 0.0030, the unit is hm2/kg, means Specific Leaf Area, and the range of it is [0.0020,0.0045]
    # print(para_dict['TS'])
    HI = 0.40  # HI, a input parameter. HI = 0.35/0.40/0.45
    a = Phenology_yield(weather, para, management, HI)
    # print(a[0])
    # print(a[1])
    print(a)
    # print(a[1]['PDT'][0])



