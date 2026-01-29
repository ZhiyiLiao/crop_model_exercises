###  Y/M/D 2023/11/17_Mia_lzy
###  This function is to calculate interception module of soil water balance.   # 降雨的截留，仅需模拟第一层。
import math
from Soil_water_balance import Calculate_GAI
# from Soil_water_balance import Calculate_GAI, Temperature_3_hours

# interception
# def Interception(WEATHER,SOILPROP,t,PDT,HI,TBiomass,SLA,I,SW):
def Interception(WEATHER, PDT, HI, TBiomass, SLA, t = 1):
    '''

    :param WEATHER: 气象文件, 用到了 Tmax, Tmin，单位为℃; P 为降雨量, 单位为cm
    :param PDT: Physiological Development Time, 生理发育时间，单位为d
    :param HI: Harvest Index, 收获指数，无量纲
    :param TBiomass: Total Biomass, 总生物量(干重)，单位为 kg 干物质/ha/d
    :param SLA: Specific leaf area, 比叶面积，单位为ha/kg，一般小麦的SLA为0.002-0.003
    :param t: 模拟时间步长
    :return:
        Interception, 作物叶片截留, 单位为cm3/cm3
    '''
    P = WEATHER['RAIN']
    Tmin = WEATHER['Tmin']
    Tmax = WEATHER['Tmax']
    k = 0.6  # k = 0.6 or k = 0.8 (extinction coefficient, determined by whether vertical leaf canopy or horizontal leaf canopy) k为消光系数
    # T = Temperature_3_hours.Temperature_3_hours(Tmin, Tmax)

    # NLAYR = SOILPROP['NLAYR']
    # DLAYR = SOILPROP['DLAYR']
    # DUL = SOILPROP['DUL']
    # BD = SOILPROP['BD']

    # LAI = 5
    LAI = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, WEATHER)[3]
    # Fw = 8000
    Fw = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, WEATHER)[4]   # Fw 地上部鲜重？

    eta = math.exp(- k *LAI)
    f = 0.2  # f means 0.2kg water/kg fresh weight,f为单位鲜重生物量的截留能力（0.2kg水/kg 鲜重）
    intcap = (1-eta) * f * Fw/10000/10000*1000    # Fw means fresh weight of the crop,its unit is kg/ha. turns to g/cm2 ???? Fw = 地上部鲜重？ ,intercap(cm)
    Interception = min(P,intcap/t)
    # if Interception > 0:
    #     Pv = P + I - Interception  # 有效降水或灌溉
    #     # depth = (Pv+SW[0])
    #     for L in range(NLAYR):
    #         if Pv+SW[L] - DUL[L]*DLAYR[L] > 0 :
    #             tem = Pv + SW[L] - DUL[L]*DLAYR[L]
    #
    if Interception <= 0:  ###补充代码，避免出现截留量<0的情况
        print('interception < 0, please check')
        Interception = 0
    # return Interception,SW
    return Interception


if __name__ == '__main__':
    Tmax = 30
    Tmin = 20
    Srad = 12
    RAIN = 2      # P = 2   #precipitation(cm)
    WEATHER = {'Srad':Srad,'Tmin':Tmin,'Tmax':Tmax,'RAIN':RAIN}

    t = 1   #means time(d), t represents one day.
    I = 1   #irrigation(cm)

    LAI = 5
    # Fw = 8000
    PDT = 27
    HI = 0.40
    TBiomass = 8000
    SLA = 0.0023

    SW = [0.28,0.29,0.30,0.30]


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





    aaa = Interception(WEATHER,PDT,HI,TBiomass,SLA,t = 1)
    # aaa = Interception(WEATHER,t,PDT,HI,TBiomass,SLA,I,SW)
    print(aaa)