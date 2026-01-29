###  Y/M/D 2023/11/16_Mia_lzy
###  This function is to calculate soil water balance.

# import Root_RLV
import Soil_Interception, Soil_Pinf, Soil_ESa, Soil_Si, Soil_Runoff2
import A_Dragine, A_capillary_rise, A_groundwater_inflow, A_infiltration, A_Groundwater

def Soil_layer_daily_water(WEATHER,LAI,PDT,HI,TBiomass,SLA,SOILPROP,RTDEP,SW0,I,WTD,Flood,water_table_presence
                                 ,z_gw,z_Bunds,NewCond_SurfaceStorage,Soil_fshape_cr,wt_in_soil,t=1):
    '''
    :param WEATHER: 气象文件, 用到了 Tmax, Tmin，单位为℃; P 为降雨量, 单位为cm; Srad 为太阳辐射, 单位为 MJ/m2/d
    :param LAI: leaf area index, 叶面积指数，无量纲
    :param PDT: Physiological Development Time, 生理发育时间，单位为d
    :param HI: Harvest Index, 收获指数，无量纲
    :param TBiomass: Total Biomass, 总生物量(干重)，单位为 kg 干物质/ha/d
    :param SLA: Specific leaf area, 比叶面积，单位为ha/kg，一般小麦的SLA为0.002-0.003
    :param SOILPROP: SOILPROP为土壤参数的字典，需用到NLAYR 土壤层数，DUL田间持水量（cm3/cm3），LL萎蔫系数（cm3/cm3）
    :param RTDEP: 根深，由daily_DRTDEP计算得到，单位为 cm
    :param SW0: 前一天各层的土壤含水量，单位为 cm3/cm3
    :param I: 灌溉，单位为cm
    :param WTD: 地下水位，watertable，单位为cm
    :param Flood: 是否淹水，该变量为布尔类型
    :param t: 模拟时间步长，单位为d
    :return:
        SW4, 最终过程的各层土壤含水量，单位为cm3/cm3
        SW3, 中间过程的各层土壤含水量，单位为cm3/cm3
        SW2, 中间过程的各层土壤含水量，单位为cm3/cm3
        SW1, 中间过程的各层土壤含水量，单位为cm3/cm3
        SW0, 前一天各层的土壤含水量，单位为 cm3/cm3
        aaa, 各层土壤含水量的变化量（最终过程SW4-前一天SW0）
        bbb, 各个收支过程土壤含水量的变化量（计算收支），aaa=bbb即土壤水分平衡
        Pinf, 入渗量， 单位为cm3/cm3
        Runoff, 径流量,单位为 cm3/cm3
    '''

    # WEATHER
    Srad = WEATHER['Srad']
    Tmax = WEATHER['Tmax']
    Tmin = WEATHER['Tmin']
    P = WEATHER['RAIN']

    # SIOLPROP
    NLAYR = SOILPROP['NLAYR']
    # NLAYR = 4  # layers of soil
    DLAYR = SOILPROP['DLAYR']
    # DLAYR = [10,10,10,10]  # depth of each layers of soil(cm)
    DUL = SOILPROP['DUL']
    BD = SOILPROP['BD']   #土壤容重
    CN = SOILPROP['CN']

    RFAC1 = 1.05 * 10**3  # root length per unit weight(cm/g)，  1.05 cm/mg
    k = 0.6  # k = 0.6 or k = 0.8 (extinction coefficient, determined by whether vertical leaf canopy or horizontal leaf canopy) k为消光系数

    # # 二次变更加入的变量
    # water_table_presence = 1  # 是否存在地下水位
    # z_gw = 25  # cm 地下水位深度
    # z_Bunds = 30 # cm 田埂高度
    Init_water_Adj = [0, 0, 0, 0]
    # NewCond_SurfaceStorage = 0  # 表层储水量
    # Soil_fshape_cr = 16
    # wt_in_soil = 1


    ##################################
    #Rain or irrigation 灌溉或径流     #
    ##################################
    # 模型输入中已写
    # 灌溉或降雨均为离散型变量


    ##############################
    #interception 仅第一层 截留     #
    ##############################
    Interception = Soil_Interception.Interception(WEATHER,PDT,HI,TBiomass,SLA,t =1)




    ################################
    #runoff  水田的模拟 仅第一层 径流(包含了降雨、灌溉)  #
    ################################
    # print('runoff_SW0 = ',SW0)
    Runoff, SW1, SW0, Infl = Soil_Runoff2.Runoff(Interception,Flood,WEATHER,SOILPROP,I,SW0)

    ################################
    # Groundwater  地下水位上升 （调整后参考的土壤含水量）  #
    ################################
    Init_water_Adj = A_Groundwater.groundwater(NLAYR, DLAYR, SOILPROP, z_gw, water_table_presence, SW1, Init_water_Adj)

    ################################
    # Dragine  土壤水分再分配（初次的水分渗漏情况）  #
    ################################
    SW1, DeepPerc0, FluxOut = A_Dragine.Dragin(SOILPROP, SW1, Init_water_Adj)

    ################################
    # Infiltration  土壤水分入渗（最终的渗漏）  #
    ################################
    SW1, NewCond_SurfaceStorage, DeepPerc, RunoffTot, Infl, FluxOut = A_infiltration.infiltration(
        SOILPROP,
        NewCond_SurfaceStorage, Init_water_Adj, SW1,
        Infl, z_Bunds, FluxOut, DeepPerc0, Runoff)

    ################################
    # CR  毛细管水位上升  #
    ################################
    SW1, CR, CrTot = A_capillary_rise.capillary_rise(SOILPROP, Soil_fshape_cr, SW1, Init_water_Adj, FluxOut, z_gw,
                                              water_table_presence)


    ############################################
    #Pinf means soil water infiltration amount.  表示每一层土壤经过入渗后，增加或减少的含水量#
    ############################################
    Pinf,Pinf0,SW2,SW1 = Soil_Pinf.Pinf(Interception, SOILPROP, WEATHER, I, SW1)
    # Pinf, Pinf0, SW2, SW1 = Soil_Pinf.Pinf(Interception, SOILPROP, WEATHER, I, SW1)



    #####################################################
    #ESa #仅第一层  土壤蒸发  means Soil evapotranspiration#
    #####################################################
    ESa, ETp, ESp, SW3, SW2 = Soil_ESa.ESaa(PDT, LAI, WEATHER, SOILPROP, SW2, k)
    # print('ESa_SW2 = ',SW2)
    # print('ESa_SW3 = ',SW3)



    #####################################################
    # Si water extraction function by roots 根系吸水 #####
    #####################################################
    Si, SW4, SW3 = Soil_Si.Si(ETp, ESp, RTDEP, RFAC1, WEATHER, SOILPROP, SW3, PDT,HI,TBiomass,SLA)
    # print('Si_SW3 = ',SW3)
    # print('Si_SW4 = ',SW4)

    #####################################################
    # groundwater_inflow   地下水上升进入耕作层 #####
    #####################################################
    SW1, GwIn = A_groundwater_inflow.groundwater_inflow(SOILPROP, SW1, z_gw, wt_in_soil)


    #####################################################
    #Q12  Q12 means Interlayer1-2 water redistribution ##
    #####################################################
    # D1 = DLAYR[0]  # the depth of first soil layer(cm)
    # D2 = DLAYR[1]  # the depth of second soil layer(cm)
    # resumed that the distance between underground water and surface is 500cm.

    #???????????????????????????????????????????????
    ##如何积分，x没有变量，应该是h的积分，但Kh不是h的函数????
    #???????????????????????????????????????????????
    # 定义需要积分的函数
    # Q = [0,0,0,0]
    Q = [0 for i in range(NLAYR)]
    # Q, SW5, SW4  = Q(SOILPROP,SW4,WTD)



    aaa = []
    bbb = []
    for L in range(NLAYR):
        if L == 0:
            # aaa.append(DLAYR[L]*(SW4[L]-SW1[L])/t)   ###土壤的持水能力？？？
            if Flood == True:
                aaa.append((SW4[L]-SW1[L])/t)   ###土壤的持水能力？？？
            if Flood == False:
                aaa.append((SW4[L] - SW0[L]) / t)  ###土壤的持水能力？？？
            bbb.append(P + I - Interception - Pinf[L] - Runoff - ESa - Q[L] - Si[L])
        if L > 0:
            # aaa.append(DLAYR[L]*SW4[L]/t)   ###土壤的持水能力？？？
            # aaa.append((SW4[L]-SW1[L])/t)   ###土壤的持水能力？？？
            if Flood == True:
                aaa.append((SW4[L]-SW1[L])/t)   ###土壤的持水能力？？？
            if Flood == False:
                aaa.append((SW4[L] - SW0[L]) / t)  ###土壤的持水能力？？？
            bbb.append(Pinf[L-1] - Pinf[L] + Q[L-1] - Q[L] - Si[L])
    return SW4,SW3,SW2,SW1,SW0,aaa,bbb,Pinf,Runoff, GwIn, CrTot



if __name__ == "__main__":

    t = 1   #means time(d), t represents one day.
    I = 1   #irrigation(cm)


    LAI = 5
    Fw = 8000
    PDT = 27
    HI = 0.40
    TBiomass = 8000
    SLA = 0.0023
    # T = [19.8, 19.202, 17.834, 16.014, 14.06, 12.29, 11.022, 10.574]


    RTDEP = 35  # the rooting depth(cm)    ### ！！！！ 需利用根深函数替换 ！！！！！


    Tmax = 30
    Tmin = 20
    Srad = 12
    RAIN = 2      # P = 2   #precipitation(cm)
    # RAIN = 20      # P = 2   #precipitation(cm)
    WEATHER = {'Srad':Srad,'Tmin':Tmin,'Tmax':Tmax,'RAIN':RAIN}


    NLAYR = 4
    DLAYR = [10,10,10,10]  # depth of each layer of soil(cm)
    DS = [10,20,30,40]  # Cumulative depth in soil layer L (cm)
    DUL = [0.52,0.53,0.55,0.56]
    # DUL1 = 0.096  # DUL means field water capacity,the same as SWFC.
    # Ksw1 = 21  #Its unit is cm/h, Ksw means Soil Saturated Hydraulic Conductivity. the same as KSAT.
    SAT = [0.63,0.59,0.58,0.57]
    LL = [0.28, 0.29, 0.30, 0.30]
    # LL1 = 0.025
    BD = [1.31,1.27,1.27,1.30]   #soil bulk density(cm3/cm3), a soil physical parameter
    CN = 75
    SOILPROP = {'NLAYR':NLAYR,'DLAYR':DLAYR,'DS':DS,'DUL':DUL,'SAT':SAT,'LL':LL,'BD':BD,'CN':CN}


    SW0 = [0.28,0.29,0.30,0.30]
    # SW1 = 0.31

    WTD = 500 # water table depth(cm)

    # Flood = True
    Flood = False
    ##### 当旱地以后，土壤水分收支不平衡，aaa ！= bbb，

    # 加入变量
    water_table_presence = 1  # 是否存在地下水位
    z_gw = 25  # cm 地下水位深度
    z_Bunds = 30  # cm 田埂高度
    Init_water_Adj = [0, 0, 0, 0]
    NewCond_SurfaceStorage = 0  # 表层储水量
    Soil_fshape_cr = 16
    wt_in_soil = 1

    ccc = Soil_layer_daily_water(WEATHER,LAI,PDT,HI,TBiomass,SLA,SOILPROP,RTDEP,SW0,I,WTD,Flood,water_table_presence
                                 ,z_gw,z_Bunds,NewCond_SurfaceStorage,Soil_fshape_cr,wt_in_soil,t =1)
    print(ccc)

