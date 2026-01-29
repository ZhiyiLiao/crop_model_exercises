###  Y/M/D 2023/11/08_Mia_lzy
###  This function is to calculate photoperiod_effect.

from Soil_water_balance import Calculate_GDD, Calculate_GAI
# from Phenology_Wheat import Calculate_GDD
# from Yield_Wheat import Calculate_GAI ###不同于上一个Calculate_GAI，修改了温度的参数形式
import numpy as np


# 计算每天的根深，需计算累积的根深
def daily_DRTDEP(Tmax, Tmin, Tb, Tm):
    '''

    :param Tmax: 每日最高温，从气象文件中获取，单位为 ℃
    :param Tmin: 每日最低温，从气象文件中获取，单位为 ℃
    :param Tb: 作物生长最低温，作物特性，单位为 ℃
    :param Tm: 作物生长最适温，作物特性，单位为 ℃
    :return:
        DRTDEP: Daily root depth, 每日的根深，单位为 cm
    '''

    WAI = 1  #soil water effect？？？，its range is 0-1
    GDD = Calculate_GDD.GDD(Tmax, Tmin, Tb, Tm)
    # print(GDD)
    # RTGR = 0.22      # for wheat
    RTGR = 0.15      # for paddy rice
    # RTGR = 0.018    # for winter wheat
    DRTDEP = RTGR * GDD * WAI   #DRTDEP(cm)
    max_DRTDEP = 180  ### 冬小麦的最大有效根深1.8m
    if DRTDEP >= max_DRTDEP:  ### 达到最大有效根深后，根系深度不再增加
        DRTDEP = max_DRTDEP

    return DRTDEP


def RLV(NLAYR, RTDEP, DLAYR, RFAC1, PDT, HI, TBiomass,SLA,WEATHER):
    '''

    :param NLAYR: 土壤层数，为土壤文件参数，可从SOILPROP字典中获取，单位为层
    :param RTDEP: 根深，单位为 cm，由Root_RLV2.py文件中的daily_DRTDEP方法计算得到
    :param DLAYR: 各土层厚度，为土壤文件参数，单位为 cm
    :param RFAC1: 单位重量下的根深，root length per unit weight(cm/g), its unit usually is cm/mg.
    :param PDT: Physiological Development Time, 生理发育时间，单位为d
    :param HI: Harvest Index, 收获指数，无量纲
    :param TBiomass: TBiomass: Total Biomass, 总生物量(干重)，单位为 kg 干物质/ha/d
    :param SLA: Specific leaf area, 比叶面积，单位为ha/kg，一般小麦的SLA为0.002-0.003
    :param WEATHER: 气象文件, 用到了 Tmax, Tmin，单位为℃
    :return:
        RLV: Root Length Volume, 指单位体积土壤中根系的总长度，单位为 cm/cm3
    '''
    CUMDEP = 0
    RLV = np.zeros(NLAYR)   # cm/cm3

    GRORT = Calculate_GAI.GAI(PDT, HI, TBiomass, SLA, WEATHER)[2]  # under-ground assimilate(kg/ha)
    for L in range(1, NLAYR + 1):
        DEP = min(RTDEP - CUMDEP, DLAYR[L - 1])
        # print('DEP',DEP)
        RLINIT = GRORT/10000/10000*1000 * RFAC1 * DEP / (RTDEP)  ##GRORT(g/cm2) 1ha = 10000*10000cm2, 1kg = 1000g, RLNEW(cm)
        CUMDEP += DEP
        RLV[L - 1] = RLINIT / DLAYR[L - 1]

        if CUMDEP >= RTDEP:
            break

    return RLV




if __name__ == '__main__':

    NLAYR = 4  # layers of soil
    RTDEP = 3  # the rooting depth(cm)    ### ！！！！ 需利用根深函数替换 ！！！！！
    # RTDEP = 10  # the rooting depth(cm)    ### ！！！！ 需利用根深函数替换 ！！！！！
    # RTDEP = 15  # the rooting depth(cm)    ### ！！！！ 需利用根深函数替换 ！！！！！
    DLAYR = [10,10,10,10]  # depth of each layers of soil(cm)
    # WTNEW = 0.116  # the initial weight of the seed or seedling(0.116 g/plant)
    # WTNEW = 2000  # the initial weight of the seed or seedling(0.116 g/plant)
    # PLTPOP = 365.5 # the current plant population(plant/m2)
    # FRRT = 0.60 #Fraction of vegetative tissue growth that goes to roots on a day g[root] / g[veg]
    RFAC1 = 1.05 * 10**3  # root length per unit weight(cm/g)  ### its unit usually is cm/mg.


    Tmin = 20
    Tmax = 30
    WEATHER = {'Tmax':Tmax,'Tmin':Tmin}

    # RFAC1 = 1.05   # root length per unit weight(cm/g)
    # aaa = RLV(NLAYR, RTDEP, DLAYR, RFAC1,27,0.40,6000,0.0023,25)
    aaa = RLV(NLAYR, RTDEP, DLAYR, RFAC1,27,0.40,8000,0.0023,WEATHER)
    bbb = RLV(NLAYR, RTDEP, DLAYR, RFAC1,31,0.40,9000,0.0023,WEATHER)
    print(aaa)
    print(bbb)

    print(daily_DRTDEP(30, 22, 10, 40))


