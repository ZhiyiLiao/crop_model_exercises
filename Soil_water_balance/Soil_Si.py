###  Y/M/D 2023/11/20_Mia_lzy
###  This function is to calculate Si module of soil water balance.   # 农田蒸散，仅需模拟第一层。

from Soil_water_balance import Temperature_3_hours, Root_RLV2

#### WFi 参数待确定 #####

def Si(ETp,ESp,RTDEP,RFAC1,WEATHER,SOILPROP,SW3, PDT,HI,TBiomass,SLA):
    '''

    :param ETp: 潜在作物蒸散, mm/d  ？？？？是否需要转换单位为cm/d
    :param ESp: 潜在土壤蒸发, mm/d  ？？？？是否需要转换单位为cm/d
    :param RTDEP: 根深，单位为 cm，由Root_RLV2.py文件中的daily_DRTDEP方法计算得到
    :param RFAC1: 单位重量下的根深，root length per unit weight(cm/g), its unit usually is cm/mg.
    :param WEATHER: 气象文件, 用到了 Tmax, Tmin，单位为℃
    :param SOILPROP: 土壤文件，DLAYR/NLAYR/LL分别表示各土层层度，土层数，凋萎点含水量。
    :param SW3: 前一过程各层的土壤含水量，单位为 cm3/cm3
    :param PDT: Physiological Development Time, 生理发育时间，单位为d
    :param HI: Harvest Index, 收获指数，无量纲
    :param TBiomass: TBiomass: Total Biomass, 总生物量(干重)，单位为 kg 干物质/ha/d
    :param SLA: Specific leaf area, 比叶面积，单位为ha/kg，一般小麦的SLA为0.002-0.003
    :return:
        Si, 根系吸水量，单位为 cm3/cm3
        SW4, 经过这一过程后各层的土壤含水量，单位为 cm3/cm3
        SW3, 前一过程各层的土壤含水量，单位为 cm3/cm3
    '''
    Tmax = WEATHER['Tmax']
    Tmin = WEATHER['Tmin']

    NLAYR = SOILPROP['NLAYR']
    DLAYR = SOILPROP['DLAYR']
    DUL = SOILPROP['DUL']
    BD = SOILPROP['BD']
    LL = SOILPROP['LL']

    Tp = ETp - ESp  # Tp means potential transpiration of plants
    sum_RLV = 0
    # sum_Ta = 0
    Si = []
    # SW4 = [0,0,0,0]
    SW4 = [0 for i in range(NLAYR)]
    T = Temperature_3_hours.Temperature_3_hours(Tmin, Tmax)
    RLV = Root_RLV2.RLV(NLAYR, RTDEP, DLAYR, RFAC1, PDT,HI,TBiomass,SLA,WEATHER)
    sum_RLV = sum(RLV)
    for L in range(NLAYR):
        ccc = RLV[L]/sum_RLV
        Smi = Tp * ccc
        WFi = 0.4  # WFi means the effct on Soil water transpiration, and its range is 0-1.
        # WFi = 1
        Si.append(min(SW3[L] - LL[L], WFi * Smi))  ### 作物仅能吸收LL以上的土壤水分
        # sum_Ta = sum_Ta + Si
        SW4[L] = max(LL[L], SW3[L] - Si[L])  ### 土壤水分含量最低为LL
    return Si, SW4, SW3

if __name__ == '__main__':
    NLAYR = 4
    DLAYR = [10,10,10,10]  # depth of each layer of soil(cm)
    DS = [10,20,30,40]  # Cumulative depth in soil layer L (cm)
    DUL = [0.52,0.53,0.55,0.56]
    # DUL1 = 0.096  # DUL means field water capacity,the same as SWFC.
    # Ksw1 = 21  #Its unit is cm/h, Ksw means Soil Saturated Hydraulic Conductivity. the same as KSAT.
    SAT = [0.63,0.59,0.58,0.57]
    LL = [0.28, 0.29, 0.30, 0.30]
    # LL1 = 0.025
    BD = [1.31,1.27,1.27,1.30]   #soil bulk density(g/cm3), a soil physical parameter
    SOILPROP = {'NLAYR':NLAYR,'DLAYR':DLAYR,'DS':DS,'DUL':DUL,'SAT':SAT,'LL':LL,'BD':BD}


    t = 1  # means time(d), t represents one day.
    I = 1  # irrigation(cm)

    LAI = 5
    # Fw = 8000
    PDT = 27
    HI = 0.40
    TBiomass = 8000
    SLA = 0.0023


    Tmax = 30
    Tmin = 20
    Srad = 12
    RAIN = 2      # P = 2   #precipitation(cm)
    WEATHER = {'Srad':Srad,'Tmin':Tmin,'Tmax':Tmax,'RAIN':RAIN}

    # I = 1   #irrigation(cm)
    SW0 = [0.28,0.29,0.30,0.30]
    SW3 = [0.337538559510991, 0.53, 0.55, 0.56]

    RFAC1 = 1.05 * 10**3  # root length per unit weight(cm/g)，  1.05 cm/mg
    RTDEP = 35  # the rooting depth(cm)    ### ！！！！ 需利用根深函数替换 ！！！！！

    ETp = 2.6
    ESp = 0.18

    aaa = Si(ETp,ESp,RTDEP,RFAC1,WEATHER,SOILPROP,SW3, PDT,HI,TBiomass,SLA)
    print(aaa)