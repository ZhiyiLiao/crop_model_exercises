###  Y/M/D 2023/12/25_Mia_lzy
###  This function is to calculate phenology, yield, water and nitrogen.

import pandas as pd
from Phenology_Wheat import DayLength, Temperature_3_hours, Daily_thermal_effect, Daily_photoperiod_effect, Daily_vernalization_effect
from Yield_Wheat import Calculate_FDTGA_canopy_photosynthetic, Calculate_GAI, Calculate_GDD, Calculate_PARCAN, Calculate_respiratory
from Soil_water_balance import Root_RLV2, Soil_layer_all3
# from Soil_water_balance import Root_RLV2, Soil_layer_all2
from Soil_nitrogen_balance import N_layer

#######################################################################
### wheat phenology, yield module, water module and nitrogen module ###
#######################################################################


def Phenology_yield_water_nitrogen(weather, para, management, SOILPROP, SW0, Nstrawm, FW2, SNH4_0,SNO3_0,t=1):
    '''

    :param weather: 气象数据
    :param para: 品种参数
    :param management: 管理措施参数
    :param SOILPROP: 土壤参数
    :param SW0: 土壤初始各层含水量
    :param Nstrawm: 氮素累积净释放
    :param FW2: 水分效应因子
    :param SNH4_0: 土壤初始各层铵态氮含量
    :param SNO3_0: 土壤初始各层硝态氮含量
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
    depth = management['depth']

    ### change planting date and emerging date format from date format into day_of_year format
    sowdate_doy = DayLength.Doy(sowdate)
    # emedate_doy = DayLength.Doy(emedate)

    ### ecotype coeffecients
    Po = 20  ### critical photoperiod /h

    PDT_DR = 10  ### double ridges stage 二棱期
    PDT_TS = 14.5  ### Jointing stage 顶小穗形成期/拔节期
    PDT_BT = 21  ### booting stage  四分体期/孕穗期
    PDT_HD = 26.8  ### heading  抽穗期
    PDT_FL = 31  ### flowering  开花期
    PDT_GF = 39  ### grain_filling  灌浆期
    PDT_MT = 56  ### maturity  成熟期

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
    TBiomass = seed_weight / 2  # Sowing seed weight
    TDRW = 0  ########???????????????????????????????????
    sumGDD_eme = 0
    ROOTWT = 0
    sum_RTDEP = 0


    emergingYearAndDay = 0
    emerging_date = ''
    durationEM_sow = 0
    doubleridgeYearAndDay = 0
    doubleridge_date = ''
    durationDR_sow = 0
    topspikeYearAndDay = 0
    topspike_date = ''
    durationTS_sow = 0
    bootingYearAndDay = 0
    booting_date = ''
    durationBT_sow = 0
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

    results = {'durationEM_sow': durationEM_sow, 'emerging_date': emerging_date,
               'durationDR_sow': durationDR_sow, 'doubleridge_date': doubleridge_date,
               'durationTS_sow': durationTS_sow, 'tospike_date': topspike_date,
               'durationBT_sow': durationBT_sow, 'booting_date': booting_date,
               'durationHD_sow': durationHD_sow, 'heading_date': heading_date,
               'durationR1_sow': durationR1_sow, 'floweing_date': flowering_date,
               'durationGF_sow': durationGF_sow, 'startfilling_date': startfilling_date,
               'durationR7_sow': durationR7_sow, 'maturity_date': maturity_date}

    PDT_array = []
    DPE_array = []
    DTE_array = []
    DVE_array = []
    RPE_array = []
    VD_array = []
    VP_array = []
    TDRW_array = []
    TBiomass_array = []
    Yield_array = []
    ROOTWT_array = []
    LAI_array = []
    ATOPWT_array = []
    WLVG_array = []
    WST_array = []
    WSP_array = []
    PARCAN_array = []
    FDTGA_array = []
    date_array = []

    SW4_array = []
    SW3_array = []
    SW2_array = []
    SW1_array = []
    SW0_array = []
    aaa_array = []
    bbb_array = []
    Runoff_array = []
    rain_array = []

    ccc_array = []
    ddd_array = []
    SNH4_7_array = []
    SNO3_7_array = []
    SN_7_array = []
    Nstrawn_array = []


    isEmerging = True
    hasVernalized = False  # assume that this crop has not vernalized.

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
        Srad = weather["SRAD"][i_doy-1]
        rain = weather["RAIN"][i_doy-1]
        date_array.append(date)

        DL = DayLength.DayLength(date, latitude)
        # print('DL = ', DL)
        doy = int(DayLength.Doy(date))
        # print(paste("DL=",DL))
        T = Temperature_3_hours.Temperature_3_hours(Tmin, Tmax)  # calculate 3-hours temperature
        Tday = Temperature_3_hours.Temperature_daytime(Tmin, Tmax)
        Tmean = (Tmax + Tmin) / 2
        # DPE = 0

        ################
        ### seedling ###
        ################
        # isEmerging = True
        isEmerging = False
        # GDD_eme = 45 + 7 * depth  ### for rice
        GDD_eme = 40 + 10.2 * depth  ### for wheat

        if sumGDD_eme < GDD_eme:
            Tb = 0
            Tm = 32
            GDD_daily = Calculate_GDD.GDD(Tmax, Tmin, Tb, Tm)
            sumGDD_eme = sumGDD_eme + GDD_daily
            DPE_array.append(0)
            PDT_array.append(0)
            DTE_array.append(0)
            DVE_array.append(0)
            RPE_array.append(0)
            VD_array.append(0)
            VP_array.append(0)
            if sumGDD_eme >= GDD_eme:
                DPE_array.pop()
                PDT_array.pop()
                DTE_array.pop()
                DVE_array.pop()
                RPE_array.pop()
                VD_array.pop()
                VP_array.pop()
        if sumGDD_eme >= GDD_eme:
            isEmerging = True
            # print(i_doy)
            emerging_date = date
            emerging_doy = DayLength.Doy(date)
            durationEM_sow = int(i_doy - sowdate_doy)

            # 非跨年，即当年播种，当年收获
            if durationEM_sow < 0:
                durationEM_sow = durationEM_sow + 365

            # results['durationEM_sow_PTEP'] = PDT
            if emergingYearAndDay == 0:
                results['durationEM_sow'] = durationEM_sow
                results['emerging_date'] = emerging_date
                emergingYearAndDay = 1  ### means this crop is emerging.

        if (isEmerging):  # simulate from emergence
            DPE = 0

            if PDT < PDT_HD:  ### simulating from emerging to heading/earing
                if PDT < PDT_DR:
                    Tb = 0
                    To = 20
                    Tm = 32

                if PDT >= PDT_DR:
                    Tb = 3.3
                    To = 22
                    Tm = 32

                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                RPE = Daily_photoperiod_effect.DPE(Po, DL, PS)

                if hasVernalized == False:
                    DVE = Daily_vernalization_effect.DVE(PVT, T, VD)
                    # print('RPE = ', RPE)
                    # print('DL = ', DL)
                    VD = VD + DVE  ### VD vernalization days

                    if VD < 0:  # when start simulating, in the first day, maybe DVE<0, but VD must >0.
                        VD = 0

                    if PVT == 0:
                        VP = 1
                    if PVT > 0:
                        VP = VD / PVT  ### VP vernalization process
                        # print('VP = ',VP)
                        # print('VD = ',VD)

                    ### calculate daily thermal sensitivity
                    if VP < 1:
                        DTS = RPE * VP  ####VP of DVE ????????????????????????????????????????????????????????????????????
                    if VP >= 1 and PDT <= PDT_TS:
                        DTS = RPE
                        hasVernalized = True
                    if VP >= 1 and PDT > PDT_TS and PDT < PDT_HD:
                        DTS = RPE + (1 - RPE) * (PDT - PDT_TS) / (PDT_HD - PDT_TS)
                        hasVernalized = True

                DTE_array.append(DTE)
                DVE_array.append(DVE)
                RPE_array.append(RPE)
                VD_array.append(VD)
                VP_array.append(VP)
                DPE = DTE * DTS * IE

            if PDT >= PDT_HD and PDT < PDT_GF and hasVernalized == True:  ### simulating from heading/earing to the beginning of grain_filling
                Tb = 8
                To = 25
                Tm = 35
                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DPE = DTE
                # DPE = DTE * DTS
                # print('DTS:', DTS)

                DTE_array.append(DTE)
                DVE_array.append(1)
                RPE_array.append(1)
                VD_array.append(VD_array[-1])
                VP_array.append(VP_array[-1])

            if PDT >= PDT_GF and PDT < PDT_MT and hasVernalized == True:  ### simulating from the beginning of grain_filling to maturity
                Tb = 8
                To = 26
                Tm = 35
                DTE = Daily_thermal_effect.DTE(Tb, To, Tm, T, TS)
                DPE = DTE * FDF

                DTE_array.append(DTE)
                DVE_array.append(1)
                RPE_array.append(1)
                VD_array.append(VD_array[-1])
                VP_array.append(VP_array[-1])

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
        # GAI = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[0]
        GAI, TOPSF_times_WSP, ROOTWT, LAI, ATOPWT, WLVG, WST, WSP = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)
        # print(GAI)

        # calculate PARCAN, photosynthetically active radiation at canopy
        PARCAN = Calculate_PARCAN.PARCAN(latitude, dSUNH, DL, doy)
        # print('PANCAN = ', PARCAN)

        ### calculate canopy photosynthetic
        FDTGA = Calculate_FDTGA_canopy_photosynthetic.FDTGA(doy, DL, GAI, PARCAN, PLMX, latitude)

        # calculate respiratory
        TDRW = Calculate_respiratory.Respiratory(FDTGA, Tmean, Tday)

        if TDRW < 0:
            print('TDRW = ', TDRW)
        # TOPSF = ATOPWT/TOPWT
        # Yield = Yield + WSP * 0.8 * 1.125 * TOPSF
        # Yield = Yield +  0.8 * 1.125 * TOPSF_times_WSP

        # print('TBiomass',TBiomass)

        TOPSF_times_WSP = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[1]
        # print('TOPSF_times_WSP',TOPSF_times_WSP)



        ROOTWT = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[2]
        ATOPWT = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[4]
        WLVG = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[5]
        WST = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[6]
        WSP = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, T)[7]

        ROOTWT_array.append(ROOTWT)
        # ATOPWT_array.append(ATOPWT)
        WLVG_array.append(WLVG)
        WST_array.append(WST)
        WSP_array.append(WSP)



        Yield = 0.8 * 1.125 * TOPSF_times_WSP  # Noted that yield is not an accumulation value.
        # print('Yield = ', Yield)
        # print('WSP = ', WSP)
        # print('TOPSF = ', TOPSF)
        # print('TOPSF_times_WSP = ', TOPSF_times_WSP)
        TDRW_array.append(TDRW)
        TBiomass_array.append(TBiomass)
        Yield_array.append(Yield)
        # ROOTWT_array.append(ROOTWT)
        LAI_array.append(LAI)
        ATOPWT_array.append(ATOPWT)
        PARCAN_array.append(PARCAN)
        FDTGA_array.append(FDTGA)




        ############################
        ###### water balance  ######
        ############################
        RTDEP = Root_RLV2.daily_DRTDEP(Tmax, Tmin, Tb, Tm)
        sum_RTDEP = sum_RTDEP + RTDEP
        WTD = 500
        WEATHER = {'Srad': Srad, 'Tmin': Tmin, 'Tmax': Tmax, 'RAIN': rain, 'date':date}
        # if WEATHER['RAIN']>0:
        #     print('rain = ', WEATHER['RAIN'])
        #     print('date = ', WEATHER['date'])
        SW4,SW3,SW2,SW1,SW0,aaa,bbb,Pinf,Runoff = Soil_layer_all3.Soil_layer_daily_water(WEATHER, LAI, PDT, HI, TBiomass, SLA, SOILPROP, sum_RTDEP, SW0, I, WTD,Flood,t=1)
        SW4_array.append(SW4)
        SW3_array.append(SW3)
        SW2_array.append(SW2)
        SW1_array.append(SW1)
        SW0_array.append(SW0)
        aaa_array.append(aaa)
        bbb_array.append(bbb)
        Runoff_array.append(Runoff)
        rain_array.append(rain)
        SW0 = SW4.copy()  #added by myself






        ###############################
        ###### nitrogen balance  ######
        ###############################
        # print(N_organ)
        N_organ['DM'] = TBiomass/1000  # (15 t/ha = 15*1000 kg/ha)
        N_organ['Naccu'] = TBiomass * 0.02   ##植株的含氮量,0.02表示植株的含氮量为2%。###该值有待确定?????????????
        N_organ['DM_LV'] = WLVG/1000
        N_organ['Naccu_LV'] = WLVG * 0.02
        N_organ['DM_SO'] = max(WSP/1000,0.001) ##使得值穗部的干物重不为0，方便计算
        N_organ['Naccu_SO'] = max(WSP/1000,0.001) *0.02
        N_organ['DM_ST'] = WST/1000
        N_organ['Naccu_ST'] = WST * 0.02
        N_organ['DM_RT'] = ROOTWT/1000
        N_organ['Naccu_RT'] = ROOTWT * 0.02
        # print(N_organ)


        N_doy = i_doy - sowdate_doy + 1  #从第几天开始模拟，此公式中N_doy表示从出苗的第一天开始模拟
        ccc,ddd,SNH4_7,SNO3_7,SN_7,Nstrawm,FW2 = N_layer.Soil_layer_daily_N(WEATHER,SOILPROP,PDT,N_doy,SW4,Pinf,straw,Nfertilizer,SNH4_0,SNO3_0,CNI,Nstrawm,FW2,Nd,N_organ,FLDhight = 0,Flood = False)
        ccc_array.append(ccc)
        ddd_array.append(ddd)
        SNH4_7_array.append(SNH4_7)
        SNO3_7_array.append(SNO3_7)
        SN_7_array.append(SN_7)
        Nstrawn_array.append(Nstrawm)
        SNH4_0 = SNH4_7.copy()  #added by myself
        SNO3_0 = SNO3_7.copy()  #added by myself
        # print(SNH4_0)
        # print(SNO3_0)
        print(len(SNH4_7_array))











        if (
                i_doy - sowdate_doy == 710):  ### 710 = 365*2  if this crop has not been mature in 2 years, we assumed that it has died.
            durationEM_sow = 9999
            durationDR_sow = 9999
            durationTS_sow = 9999
            durationBT_sow = 9999
            durationHD_sow = 9999
            durationR1_sow = 9999
            durationR5_sow = 9999
            durationR7_sow = 9999
            results['durationEM_sow'] = durationEM_sow
            results['durationDR_sow'] = durationDR_sow
            results['durationTS_sow'] = durationTS_sow
            results['durationBT_sow'] = durationBT_sow
            results['durationHD_sow'] = durationHD_sow
            results['durationR1_sow'] = durationR1_sow
            results['durationGF_sow'] = durationR5_sow
            results['durationR7_sow'] = durationR7_sow
            break

        else:
            ### the result of  stage of heading does not output.
            # if PDT >= PDT_HD and anthesisYearAndDay == 0:    ### used to be heading stage

            if PDT >= PDT_DR and doubleridgeYearAndDay == 0:  ### output the spikelets date
                doubleridge_date = date
                doubleridge_doy = DayLength.Doy(date)
                durationDR_sow = int(i_doy - sowdate_doy)

                # 非跨年，即当年播种，当年收获
                if durationDR_sow < 0:
                    durationDR_sow = durationDR_sow + 365

                results['durationDR_sow'] = durationDR_sow
                results['doubleridge_date'] = doubleridge_date
                doubleridgeYearAndDay = 1  ### means this crop is double ridge stage.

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

            if PDT >= PDT_BT and bootingYearAndDay == 0:  ### output the spikelets date
                booting_date = date
                booting_doy = DayLength.Doy(date)
                durationBT_sow = int(i_doy - sowdate_doy)

                # 非跨年，即当年播种，当年收获
                if durationBT_sow < 0:
                    durationBT_sow = durationBT_sow + 365

                results['durationBT_sow'] = durationBT_sow
                results['booting_date'] = booting_date
                bootingYearAndDay = 1  ### means this crop is booting.

            if PDT >= PDT_HD and headingYearAndDay == 0:  ### output the heading date
                heading_date = date
                heading_doy = DayLength.Doy(date)
                print(i_doy)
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
                results['flowering_date'] = flowering_date
                anthesisYearAndDay = 1  ### means this crop is flowering.

            if PDT >= PDT_GF and startfillingYearAndDay == 0:  ### output the grain_filling date
                startfilling_date = date
                startfilling_doy = DayLength.Doy(date)
                durationR5_sow = int(i_doy - sowdate_doy)

                # 非跨年，即当年播种，当年收获
                if durationR5_sow < 0:
                    durationR5_sow = durationR5_sow + 365

                results['durationGF_sow'] = durationR5_sow
                results['startfilling_date'] = startfilling_date
                startfillingYearAndDay = 1  ### means this crop starts to filling.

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
            # df_dict = {'PDT': PDT_array, 'DPE': DPE_array, 'TDRW': TDRW_array, 'TBiomass_array':TBiomass_array}
            df_dict = {'date': date_array, 'PDT': PDT_array, 'DPE': DPE_array, 'DTE': DTE_array, 'DVE': DVE_array,
                       'RPE': RPE_array, 'VD': VD_array, 'VP': VP_array, 'TDRW': TDRW_array, 'TBiomass': TBiomass_array,
                       'Yield': Yield_array, 'ROOTWT': ROOTWT_array, 'LAI': LAI_array,
                       'PARCAN': PARCAN_array, 'FDTGA': FDTGA_array,'SW4_array':SW4_array,'SW3_array':SW3_array,'Runoff_array':Runoff_array,'rain_array':rain_array,'SNH4_7_array':SNH4_7_array,
                       'SNO3_7_array':SNO3_7_array,'SN_7_array':SN_7_array,'ATOPWT_array':ATOPWT_array,'WLVG_array':WLVG_array,'WST_array':WST_array,'WSP_array':WSP_array}
            # df = pd.DataFrame(PDT_array, DPE_array)
            # df_dict = {'TDRW': TDRW_array, 'TBiomass_array': TBiomass_array}
            df = pd.DataFrame(df_dict)
            # df.to_csv('D:/Mia/prediction_wheat9023_process.csv')
            output_csv_path = os.path.join(current_folder, 'prediction_wheat9023_process.csv')
            df.to_csv(output_csv_path, index=False)

    print(results)

    # return results, df, Yield
    return results, Yield


if __name__ == "__main__":

    ###  input weather data
    # weather = pd.read_csv('D:/Mia/DONGTAI2005_2.csv',encoding='ANSI')
    # weather = pd.read_csv('D:/Mia/DONGTAI2005.csv', encoding='ANSI')
    # HI = 0.45  # HI, a input parameter. HI = 0.35/0.40/0.45

    # para = {'TS': 1.2, 'PS': 0.0030, 'PVT': 9, 'IE': 0.65, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0030}
    # para = {'TS': 0.82, 'PS': 0.0030, 'PVT': 9, 'IE': 0.58, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0025, 'HI':0.45}  # 品种2，最终参数
    # para = {'TS': 0.65, 'PS': 0.0030, 'PVT': 11, 'IE': 0.58, 'FDF': 0.64, 'PLMX': 33, 'SLA': 0.0025, 'HI': 0.45}  # 品种2，最终参数
    # para = {'TS': 1.5, 'PS': 0.0020, 'PVT': 9, 'IE': 0.88, 'FDF': 0.64, 'PLMX': 35, 'SLA': 0.0028, 'HI': 0.45}  # 品种2，最终参数
    # para = {'TS': 1.5, 'PS': 0.0020, 'PVT': 9, 'IE': 0.88, 'FDF': 0.64, 'PLMX': 35, 'SLA': 0.0028, 'HI': 0.45}  # 品种101，最终参数
    # para = {'TS': 1.5, 'PS': 0.0030, 'PVT': 9, 'IE': 0.88, 'FDF': 0.76, 'PLMX': 30, 'SLA': 0.0025, 'HI': 0.40}  # 品种1101，最终参数

    # weather = pd.read_csv('D:/Mia/DONGTAI2005_2.csv',encoding='ANSI')
    # weather = pd.read_csv('D:/Mia/DONGTAI2005.csv', encoding='ANSI')
    # management = pd.read_csv('D:/Mia/management_01.csv',encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_01.csv', encoding='ANSI')

    # para = {'TS': 0.98, 'PS': 0.0023, 'PVT': 7, 'IE': 0.6, 'FDF': 0.70, 'PLMX': 35, 'SLA': 0.0025, 'HI': 0.40}  # 品种101，1101，生育期最终参数2
    para = {'TS': 0.98, 'PS': 0.0023, 'PVT': 7, 'IE': 0.6, 'FDF': 0.70, 'PLMX': 34, 'SLA': 0.0025,
            'HI': 0.40}  # 品种101，1101，102，103，生育期最终参数2，最终产量调参

    # management = pd.read_csv('D:/Mia/management_wheat9023_train.csv', encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_wheat9023_train.csv', encoding='ANSI')
    # management = pd.read_csv('D:/Mia/management_wheat9023_test.csv', encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_wheat9023_test.csv', encoding='ANSI')
    # management = pd.read_csv('D:/Mia/management_wheat9023_simulation.csv', encoding='ANSI')
    # observation = pd.read_csv('D:/Mia/observation_wheat9023_simulation.csv', encoding='ANSI')

    import os
    import pandas as pd

    # 获取当前文件所在的文件夹路径
    current_folder = os.path.dirname(os.path.abspath(__file__))
    # 构建csv文件的路径
    # csv_file_path_management = os.path.join(current_folder, 'management_wheat9023_test.csv')
    # csv_file_path_observation = os.path.join(current_folder, 'observation_wheat9023_test.csv')
    # csv_file_path_management = os.path.join(current_folder, 'management_wheat9023_train.csv')
    # csv_file_path_observation = os.path.join(current_folder, 'observation_wheat9023_train.csv')
    csv_file_path_management = os.path.join(current_folder, 'management_wheat9023_simulation.csv')
    csv_file_path_observation = os.path.join(current_folder, 'observation_wheat9023_simulation.csv')
    # 读取csv文件
    management = pd.read_csv(csv_file_path_management, encoding='ANSI')
    observation = pd.read_csv(csv_file_path_observation, encoding='ANSI')
    # predication = []

    order = []
    pre_emerging = []
    pre_doubleridge = []
    pre_topspike = []
    pre_booting = []
    pre_heading = []
    pre_flowering = []
    pre_grainfilling = []
    pre_maturity = []
    pre_yield = []

    pre_emerging_date = []
    pre_doubleridge_date = []
    pre_topspike_date = []
    pre_booting_date = []
    pre_heading_date = []
    pre_flowering_date = []
    pre_grainfilling_date = []
    pre_maturity_date = []
    pre_yield_date = []

    # ID_variety = 1
    # ID_variety = 2
    # ID_variety = 102
    ID_variety = 11101
    management_variety = management[management['ID_variety'] == ID_variety]
    observation_variety = observation[observation['ID_variety'] == ID_variety]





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

    # 氮模块
    PH = [6.5, 6.5, 6.5, 6.5]
    SOILC = [0.41, 0.35, 0.27, 0.24]
    FOM = [6500, 6500, 6500, 6500]  # FOM 表示有机质含量
    FON = [1.14, 1.14, 1.14, 1.14]   # FON 表示新鲜有机质中的含氮量
    TOTN = [13.2,10.5,7.6,6.9]  # TOTN表示土壤无机态氮含量
    CLAY = [0.33, 0.33, 0.33, 0.33]


    SOILPROP = {'NLAYR': NLAYR, 'DLAYR': DLAYR, 'DS': DS, 'DUL': DUL, 'SAT': SAT, 'LL': LL, 'BD': BD, 'CN': CN, 'PH': PH, 'SOILC': SOILC, 'FOM': FOM,'FON': FON, 'TOTN': TOTN,'CLAY':CLAY}
    WTD = 500
    I = 0
    t = 1

    SW0 = [0.28, 0.29, 0.30, 0.30]
    # Flood = True
    Flood = False







    # 秸秆分解
    doy = 1
    FW2  = [1]  # 水分效应因子???????是否要耦合
    Nstrawm  = [0]  # 氮素累积净释放
    # NCstraw = 16 #(g/kg)  紫云英秸秆（含氮 27.5g/kg）、标准秸秆（C︰N 为 25︰1 的秸秆，含氮 16g/kg）、水稻秸秆（含氮 5g/kg）
    # STRAW = 3000 #(kg/ha)
    straw_N_content = 16 / 1000  # (16 g/kg = 16/1000 g/g)  紫云英秸秆（含氮 27.5g/kg）、标准秸秆（C︰N 为 25︰1 的秸秆，含氮 16g/kg）、水稻秸秆（含氮 5g/kg）
    straw_amonut = 3000 * 1000 / 10000 / 10000  # (3000 kg/ha = 3000*1000/10000/10000 g/cm2)
    straw = {'straw_N_content': straw_N_content, 'straw_amount': straw_amonut}

    # SNH4_0 = [2.2, 2.2, 1.5, 1.2]  # 单位为 mg [N]/kg 土壤
    SNH4_0 = [202.2, 2.2, 1.5, 1.2]  # 单位为 mg [N]/kg 土壤
    SNO3_0 = [9.8, 7.3, 5.3, 4.10]  # 单位为 mg [N]/kg 土壤 = g/Mg

    # SN_0 = [SNO3_0[L] + SNH4_0[L] for L in range(NLAYR)]  # 单位为 mg [N]/kg 土壤

    CNI = [1, 1, 1, 1]  # CNI(L)为第 L 土层前 1 天的相对硝化潜力
    Nd = 0  # 有机质矿化标准天数Nd

    # Nfertilizer = [0.2,0,0,0]
    # Nfertilizer = {'kind': 'SNH4', 'amount': 200, 'depth': 3,
    #                'date': '20230315'}  ## 分别表示施肥种类，施肥量,施肥深度和施肥日期，施氮量的单位为kg/ha，如200kg N/ha
    Nfertilizer = {'kind': 'SNH4', 'amount': 0, 'depth': 3,
                   'date': '20230315'}

    # 植株
    DM = 0.225  # (15 t/ha = 15*1000 kg/ha)
    # DM = 225 # (0.225 t/ha = 225 kg/ha)  播种量
    # Naccu = 21.67 # (g/kg)
    Naccu = 225 * 0.02  # (kg/ha)  ##植株的含氮量
    aerfa_Nc = 3.53
    beta_Nc = -0.28
    aerfa_Nmax = 3.64
    beta_Nmax = -0.25
    aerfa_Nmin = 1.96
    beta_Nmin = -0.33

    # 叶片
    DM_LV = 0.225 / 4  # (t/ha)
    # DM_LV = 225/4  # (kg/ha)
    # Naccu_LV = 20 # (g/kg)15
    Naccu_LV = 225 * 0.02 / 4  # (kg/ha) 叶片的含氮量
    aerfa_LV_Nc = 3.76
    beta_LV_Nc = -0.22
    aerfa_LV_Nmax = 3.93
    beta_LV_Nmax = -0.20
    aerfa_LV_Nmin = 2.22
    beta_LV_Nmin = -0.24

    # 穗部  # N_curve 采用叶片的
    DM_SO = 0.001  # (t/ha)
    # DM_SO = 225/10  # (kg/ha)  #刚播种时，假设穗部没有形成
    # Naccu_SO = 25 # (g/kg)15
    Naccu_SO = 1 * 0.02  # (kg/ha) 穗部的含氮量
    aerfa_SO_Nc = 3.76
    beta_SO_Nc = -0.22
    aerfa_SO_Nmax = 3.93
    beta_SO_Nmax = -0.20
    aerfa_SO_Nmin = 2.22
    beta_SO_Nmin = -0.24

    # 茎部
    DM_ST = 0.225 / 2  # (t/ha)
    # DM_ST = 225/2  # (kg/ha)
    # Naccu_ST = 15 # (g/kg)15
    Naccu_ST = 225 / 2 * 0.02  # (kg/ha) 茎部的含氮量
    aerfa_ST_Nc = 3.76
    beta_ST_Nc = -0.22
    aerfa_ST_Nmax = 3.93
    beta_ST_Nmax = -0.20
    aerfa_ST_Nmin = 2.22
    beta_ST_Nmin = -0.24

    # 根部 # N_curve 采用叶片的
    DM_RT = 0.225 / 4  # (t/ha)
    # DM_RT = 225/4  # (kg/ha)
    # Naccu_RT = 25 # (g/kg)15
    Naccu_RT = 225 / 4 * 0.02  # (kg/ha) 根部的含氮量
    aerfa_RT_Nc = 3.76
    beta_RT_Nc = -0.22
    aerfa_RT_Nmax = 3.93
    beta_RT_Nmax = -0.20
    aerfa_RT_Nmin = 2.22
    beta_RT_Nmin = -0.24

    N_organ = {'DM': DM, 'Naccu': Naccu, 'aerfa_Nc': aerfa_Nc, 'beta_Nc': beta_Nc, 'aerfa_Nmax': aerfa_Nmax,
               'beta_Nmax': beta_Nmax, 'aerfa_Nmin': aerfa_Nmin, 'beta_Nmin': beta_Nmin,
               'DM_LV': DM_LV, 'Naccu_LV': Naccu_LV, 'aerfa_LV_Nc': aerfa_LV_Nc, 'beta_LV_Nc': beta_LV_Nc,
               'aerfa_LV_Nmax': aerfa_LV_Nmax, 'beta_LV_Nmax': beta_LV_Nmax, 'aerfa_LV_Nmin': aerfa_LV_Nmin,
               'beta_LV_Nmin': beta_LV_Nmin,
               'DM_SO': DM_SO, 'Naccu_SO': Naccu_SO, 'aerfa_SO_Nc': aerfa_SO_Nc, 'beta_SO_Nc': beta_SO_Nc,
               'aerfa_SO_Nmax': aerfa_SO_Nmax, 'beta_RO_Nmax': beta_SO_Nmax, 'aerfa_RO_Nmin': aerfa_SO_Nmin,
               'beta_SO_Nmin': beta_SO_Nmin,
               'DM_ST': DM_ST, 'Naccu_ST': Naccu_ST, 'aerfa_ST_Nc': aerfa_ST_Nc, 'beta_ST_Nc': beta_ST_Nc,
               'aerfa_ST_Nmax': aerfa_ST_Nmax, 'beta_ST_Nmax': beta_ST_Nmax, 'aerfa_ST_Nmin': aerfa_ST_Nmin,
               'beta_ST_Nmin': beta_ST_Nmin,
               'DM_RT': DM_RT, 'Naccu_RT': Naccu_RT, 'aerfa_RT_Nc': aerfa_RT_Nc, 'beta_RT_Nc': beta_RT_Nc,
               'aerfa_RT_Nmax': aerfa_RT_Nmax, 'beta_RT_Nmax': beta_RT_Nmax, 'aerfa_RT_Nmin': aerfa_RT_Nmin,
               'beta_RT_Nmin': beta_RT_Nmin,
               }








    for i in range(len(management_variety)):
        print('i = ', i)
        management_i = management_variety.iloc[i]
        year = int(management_i['year'])
        ID_station = int(management_i['ID_station'])
        # weather_str = 'D:/Mia/' + str(ID_station) + '_' + str(year) + '.csv'
        weather_str = os.path.join(current_folder, str(ID_station) + '_' + str(year) + '.csv')
        weather = pd.read_csv(weather_str, encoding='ANSI')
        prediction = Phenology_yield_water_nitrogen(weather, para, management_i, SOILPROP, SW0, Nstrawm,FW2,SNH4_0,SNO3_0,t=1)
        pre_emerging.append(prediction[0]['durationEM_sow'])
        pre_doubleridge.append(prediction[0]['durationDR_sow'])
        pre_topspike.append(prediction[0]['durationTS_sow'])
        pre_booting.append(prediction[0]['durationBT_sow'])
        pre_heading.append(prediction[0]['durationHD_sow'])
        pre_flowering.append(prediction[0]['durationR1_sow'])
        pre_grainfilling.append(prediction[0]['durationGF_sow'])
        pre_maturity.append(prediction[0]['durationR7_sow'])

        pre_emerging_date.append(prediction[0]['emerging_date'])
        pre_doubleridge_date.append(prediction[0]['doubleridge_date'])
        pre_topspike_date.append(prediction[0]['topspike_date'])
        pre_booting_date.append(prediction[0]['booting_date'])
        pre_heading_date.append(prediction[0]['heading_date'])
        pre_flowering_date.append(prediction[0]['flowering_date'])
        pre_grainfilling_date.append(prediction[0]['startfilling_date'])
        pre_maturity_date.append(prediction[0]['maturity_date'])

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

    data = {'order': order,
            'TS': TS,
            'PS': PS,
            'PVT': PVT,
            'IE': IE,
            'FDF': FDF,
            'PLMX': PLMX,
            'SLA': SLA,
            'HI': HI,
            # 'obs_spike':observation_variety['拔节期（d）'].values,
            'emerging': pre_emerging,
            'doubleridge': pre_doubleridge,
            'topspike': pre_topspike,
            # 'obs_heading':observation_variety['抽穗期（d）'].values,
            'booting': pre_booting,
            'heading': pre_heading,
            # 'obs_flowering':observation_variety['开花期（d）'].values,
            'flowering': pre_flowering,
            'grainfilling': pre_grainfilling,
            # 'obs_maturity':observation_variety['全生育期（d）'].values,
            'maturity': pre_maturity,
            # 'obs_yield':observation_variety['实际产量（kg/hm2）'].values,

            'emerging_date': pre_emerging_date,
            'doubleridge_date': pre_doubleridge_date,
            'topspike_date': pre_topspike_date,
            'booting_date': pre_booting_date,
            'heading_date': pre_heading_date,
            'flowering_date': pre_flowering_date,
            'grainfilling_date': pre_grainfilling_date,
            'maturity_date': pre_maturity_date,

            'yield': pre_yield}
    # 将字典转换为数据框
    df = pd.DataFrame(data)
    # 将数据框打印出来
    print(df)
    # df.to_csv('D:/Mia/prediction_wheat9023_train.csv')
    # df.to_csv('D:/Mia/prediction_wheat9023_test.csv')
    # df.to_csv('D:/Mia/prediction_wheat9023_simulation.csv')
    # output_csv_path = os.path.join(current_folder, 'prediction_wheat9023_train.csv')
    # output_csv_path = os.path.join(current_folder, 'prediction_wheat9023_test.csv')
    output_csv_path = os.path.join(current_folder, 'prediction_wheat9023_simulation.csv')
    df.to_csv(output_csv_path, index=False)

    # from sklearn.metrics import mean_squared_error
    # from sklearn.metrics import r2_score
    # from math import sqrt
    #
    # res_heading = []
    # res_maturity = []
    # res_yield = []
    #
    # data_topspike = {'order': order,
    #     'pre_topspike': pre_topspike,
    #     'obs_topspike': observation_variety['拔节期（d）'].values
    #                  }
    # df_topspike = pd.DataFrame(data_topspike)
    # df_topspike_2 = df_topspike[df_topspike['obs_topspike'] != 9999]
    # obs_topspike_2 = df_topspike_2['obs_topspike']
    # pre_topspike_2 = df_topspike_2['pre_topspike']
    #
    # # rmse_topspike = sqrt(mean_squared_error(obs_topspike_2, pre_topspike_2))
    # # nrmse_topspike = rmse_topspike / (sum(obs_topspike_2) / len(obs_topspike_2))
    # # r2_topspike = r2_score(obs_topspike_2, pre_topspike_2)
    # # print("rmse_tospike:", rmse_topspike)
    # # print("nrmse_tospike:", nrmse_topspike)
    # # print("r2 score_tospike:", r2_topspike)
    #
    # # rmse_heading = sqrt(mean_squared_error(observation_variety['抽穗期（d）'], pre_heading))
    # # nrmse_heading = rmse_heading /(sum(observation_variety['抽穗期（d）'])/len(observation_variety['抽穗期（d）']))
    # # r2_heading = r2_score(observation_variety['抽穗期（d）'], pre_heading)
    # # print("rmse_heading:", rmse_heading)
    # # print("nrmse_heading:", nrmse_heading)
    # # print("r2 score_heanding:", r2_heading)
    #
    #
    # # data_flowering = {'order': order,
    # #         'pre_flowering': pre_flowering,
    # #         'obs_flowering': observation_variety['开花期（d）'].values
    # #                      }
    # # df_flowering = pd.DataFrame(data_flowering)
    # # df_flowering_2 = df_flowering[df_flowering['obs_flowering'] != 9999]
    # # obs_flowering_2 = df_flowering_2['obs_flowering']
    # # pre_flowering_2 = df_flowering_2['pre_flowering']
    # # rmse_flowering = sqrt(mean_squared_error(obs_flowering_2, pre_flowering_2))
    # # nrmse_flowering = rmse_flowering / (sum(obs_flowering_2) / len(obs_flowering_2))
    # # r2_flowering = r2_score(obs_flowering_2, pre_flowering_2)
    # # print("rmse_flowering:", rmse_flowering)
    # # print("nrmse_flowering:", nrmse_flowering)
    # # print("r2 score_flowering:", r2_flowering)
    #
    # rmse_maturity = sqrt(mean_squared_error(observation_variety['全生育期（d）'], pre_maturity))
    # nrmse_maturity = rmse_maturity /(sum(observation_variety['全生育期（d）']) / len(observation_variety['全生育期（d）']))
    # r2_maturity = r2_score(observation_variety['全生育期（d）'], pre_maturity)
    # print("rmse_maturity:", rmse_maturity)
    # print("nrmse_maturity:", nrmse_maturity)
    # print("r2 score_maturity:", r2_maturity)
    #
    # rmse_yield = sqrt(mean_squared_error(observation_variety['实际产量（kg/hm2）'], pre_yield))
    # nrmse_yield = rmse_yield / (sum(observation_variety['实际产量（kg/hm2）']) / len(observation_variety['实际产量（kg/hm2）']))
    # r2_yield = r2_score(observation_variety['实际产量（kg/hm2）'], pre_yield)
    # print("rmse_yield:", rmse_yield)
    # print("nrmse_yield:", nrmse_yield)
    # print("r2 score_yield:", r2_yield)
    #
    #
    # import matplotlib.pyplot as plt
    #
    # # 绘制组图
    # # fig, axes = plt.subplots(nrows=1, ncols=3, figsize=(15, 5))
    # fig, axes = plt.subplots(nrows=1, ncols=4, figsize=(12, 4))
    #
    # # 示例数据
    # x1 = obs_topspike_2.values
    # x2 = observation_variety['抽穗期（d）'].values
    # # x3 = obs_flowering_2.values
    # x4 = observation_variety['全生育期（d）'].values
    # x5 = observation_variety['实际产量（kg/hm2）'].values
    # y1 = pre_topspike_2.values
    # y2 = pre_heading
    # # y3 = pre_flowering_2.values
    # y4 = pre_maturity
    # y5 = pre_yield
    #
    # # 在每个子图上绘制不同的图形
    # # axes[0].scatter(x1, y1)
    # # # 添加拟合线
    # # coefficients = np.polyfit(x1, y1, 1)
    # # polynomial = np.poly1d(coefficients)
    # # x_values = np.linspace(min(x1), max(x1), 100)
    # # y_values = polynomial(x_values)
    # # axes[0].plot(x_values, y_values, color='r')
    #
    # # 设置横纵坐标范围
    # # min1 = 100
    # # # min1 = 90
    # # max1 = 160
    # # axes[0].plot([min1, max1], [min1, max1], color='gray', linestyle='--')  # 添加1比1线
    # # axes[0].set_xlim(min1, max1)  # 设置 x 轴范围
    # # axes[0].set_ylim(min1, max1)  # 设置 y 轴范围
    # # txt = 'R2 = ' + str(round(r2_topspike, 2)) + '\n' + 'RMSE = ' + str(
    # #     round(rmse_topspike, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_topspike, 2)) + '\n'
    # # axes[0].text(min1 + 15, max1 - 25, txt)
    # # axes[0].set_title('topspike')
    #
    # # axes[1].scatter(x2, y2)
    # # # 添加拟合线
    # # coefficients = np.polyfit(x2, y2, 1)
    # # polynomial = np.poly1d(coefficients)
    # # x_values = np.linspace(min(x2), max(x2), 100)
    # # y_values = polynomial(x_values)
    # # axes[1].plot(x_values, y_values, color='r')
    # # # 设置横纵坐标范围
    # # min1 = 120
    # # # min1 = 120
    # # max1 = 200
    # # axes[1].plot([min1, max1], [min1, max1], color='gray', linestyle='--')  # 添加1比1线
    # # axes[1].set_xlim(min1, max1)  # 设置 x 轴范围
    # # axes[1].set_ylim(min1, max1)  # 设置 y 轴范围
    # # txt = 'R2 = ' + str(round(r2_heading, 2)) + '\n' + 'RMSE = ' + str(round(rmse_heading, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_heading, 2)) + '\n'
    # # axes[1].text(min1+15, max1-25, txt)
    # # axes[1].set_title('heading')
    #
    # # axes[2].scatter(x3, y3)
    # # # 添加拟合线
    # # coefficients = np.polyfit(x3, y3, 1)
    # # polynomial = np.poly1d(coefficients)
    # # x_values = np.linspace(min(x3), max(x3), 100)
    # # y_values = polynomial(x_values)
    # # axes[2].plot(x_values, y_values, color='r')
    # # # 设置横纵坐标范围
    # # min1 = 80
    # # # min1 = 120
    # # max1 = 200
    # # axes[2].plot([min1, max1], [min1, max1], color='gray', linestyle='--')  # 添加1比1线
    # # axes[2].set_xlim(min1, max1)  # 设置 x 轴范围
    # # axes[2].set_ylim(min1, max1)  # 设置 y 轴范围
    # # txt = 'R2 = ' + str(round(r2_flowering, 2)) + '\n' + 'RMSE = ' + str(
    # #     round(rmse_flowering, 2)) + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_flowering, 2)) + '\n'
    # # axes[2].text(min1 + 15, max1 - 25, txt)
    # # axes[2].set_title('flowering')
    #
    # # axes[2].scatter(x4, y4)
    # # # 添加拟合线
    # # coefficients = np.polyfit(x4, y4, 1)
    # # polynomial = np.poly1d(coefficients)
    # # x_values = np.linspace(min(x4), max(x4), 100)
    # # y_values = polynomial(x_values)
    # # axes[2].plot(x_values, y_values, color='r')
    # # # 设置横纵坐标范围
    # # min2 = 180
    # # # min2 = 170
    # # max2 = 240
    # # axes[2].plot([min2, max2], [min2, max2], color='gray', linestyle='--')  # 添加1比1线
    # # axes[2].set_xlim(min2, max2)  # 设置 x 轴范围
    # # axes[2].set_ylim(min2, max2)  # 设置 y 轴范围
    # # txt = 'R2 = ' + str(round(r2_maturity, 2)) + '\n' + 'RMSE = ' + str(round(rmse_maturity, 2))  + ' d' + '\n' + 'nRMSE = ' + str(round(nrmse_maturity, 2)) + '\n'
    # # axes[2].text(min2+15, max2-25, txt)
    # # axes[2].set_title('maturity')
    #
    # axes[3].scatter(x5, y5)
    # # 添加拟合线
    # coefficients = np.polyfit(x5, y5, 1)
    # polynomial = np.poly1d(coefficients)
    # x_values = np.linspace(min(x5), max(x5), 100)
    # y_values = polynomial(x_values)
    # axes[3].plot(x_values, y_values, color='r')
    # # 设置横纵坐标范围
    # # min3 = 5000
    # # max3 = 8500
    # min3 = 3000
    # max3 = 8000
    # axes[3].plot([min3, max3], [min3, max3], color='gray', linestyle='--')  # 添加1比1线
    # axes[3].set_xlim(min3, max3)  # 设置 x 轴范围
    # axes[3].set_ylim(min3, max3)  # 设置 y 轴范围
    # txt = 'R2 = ' + str(round(r2_yield, 2)) + '\n' + 'RMSE = ' + str(round(rmse_yield, 2))  + ' kg/ha' + '\n' + 'nRMSE = ' + str(round(nrmse_yield, 2)) + '\n'
    # axes[3].text(min3+500, max3-1000, txt)
    # axes[3].set_title('yield')
    #
    # # 调整子图之间的间距
    # plt.tight_layout()
    #
    # # 显示图形
    # plt.show()
    #














