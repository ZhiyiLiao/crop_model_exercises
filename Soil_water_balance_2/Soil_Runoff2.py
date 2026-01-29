###  Y/M/D 2023/11/17_Mia_lzy
###  This function is to calculate Runoff module of soil water balance.  #降雨或灌溉的入渗量，每一层都需要模拟。


###### 待补充旱田部分的算法，参考DSSAT中的RNOFF文件


# import Soil_Interception
def Runoff(Interception, Flood, WEATHER, SOILPROP, I, SW0):
    '''
    :param Interception: 作物叶片截留，通过Soil_Interception.py计算
    :param Flood: 是否淹水，布尔类型
    :param WEATHER: 气象文件，P/rain 表示降雨，单位为cm，一般记录时降雨的单位为mm，需转换为cm。
    :param SOILPROP: 土壤文件，DUL/SAT/LL/CN分别表示田间持水量，饱和含水量，凋萎点含水量，土壤某方程中的系数。
    :param I: 灌溉量，单位为cm。
    :param SW0: 前一过程各层的土壤含水量，单位为 cm3/cm3
    :return:
        Runoff, 地表径流量，cm  (这个函数里面将土面之上所有的过程都有考虑，那么在整个过程中，我们考虑其中入渗过程即可)
        SW1, 经过这一过程后各层的土壤含水量，单位为 cm3/cm3
        SW0, 前一过程各层的土壤含水量，单位为 cm3/cm3
    '''
    DUL = SOILPROP['DUL']
    NLAYR = SOILPROP['NLAYR']
    SAT = SOILPROP['SAT']
    LL = SOILPROP['LL']
    CN = SOILPROP['CN']

    P = WEATHER['RAIN']

    # SW1 = [0,0,0,0]
    SW1 = [0 for i in range(NLAYR)]
    if Flood == True:

        FldH = 4   # flooding depth, cm  水田淹水深度
        # Interception = Soil_Interception.Interception(WEATHER,t,PDT,HI,TBiomass,SLA)
        Pinf = P + I - Interception
        FldH = FldH + Pinf
        BundH = 30   # height of ridge, cm  田埂高
        if FldH > BundH:
            Runoff = FldH - BundH   #### SW会改变吗？？？？？？？？！！！！！！！！
            depth = BundH
        if FldH <= BundH:
            Runoff = 0
            depth  = FldH
        # SW = []
        for L in range(NLAYR):
            SW1[L] = DUL[L]
    if Flood == False:
        #参考DSSAT模型!!!  关于CN的计算具体见肖浏俊师兄的PPT runoff by Williams-SCS curve number (CN) technique
        #参考DSSAT源代码中\dssat-csm-os-develop\Soil\SoilWater.for文件

        # 土壤储水量 Soil storage
        # SMX = 254.0 * (100.0 / CN - 1.0) # (mm)
        SMX = 254.0 * (100.0 / CN - 1.0) / 10  #(cm)

        # 初始吸收比率 Initial abstraction ratio
        # 地表径流与土壤地表两层含水量的平均值有关。Runoff is related to the average soil water content of the top two layers of soil
        SWABI = 0.15 * ((SAT[0] - SW0[0]) / (SAT[0] - LL[0] * 0.5) +(SAT[1] - SW0[1]) / (SAT[1] - LL[1] * 0.5))
        SWABI = max(0.0, SWABI)

        # 暂不考虑土壤表层的覆盖物
        IABS = SWABI

        # WATAVL, Water available for infiltration or runoff (rainfall plus irrigation) (cm/d)
        # 可用于入渗或径流的水量（= 降雨量+灌溉量）单位为cm/d，与降雨和灌溉的单位一致
        WATAVL = P + I

        # PB, Determines threshold amount of rainfall that will occur before runoff starts (mm/d)
        # 确定在径流开始之前，将发生的降雨或灌溉阈值（毫米/天）
        PB = WATAVL - IABS * SMX
        if WATAVL > 0.001:
            if PB > 0:
                Runoff = PB ** 2 / (WATAVL + (1.0 - IABS) * SMX)
            else:
                Runoff = 0.0
        else:
            Runoff = 0.0

        for L in range(NLAYR):
            if L <= 1:
                SW1[L] = DUL[L] #土壤前两层为饱和含水量
            else:
                SW1[L] = SW0[L]

    # 初步计算入渗量：降雨加上灌溉减去 叶片截留 - 径流(从田埂上流出的水量)  在后面计算入渗过程也需要计算入渗一次，看这么多水是否能够下的去
    Infl = P + I - Interception - Runoff
    Infl = max(0, Infl)

    # return Runoff, depth, SW1, SW0

    return Runoff, SW1, SW0, Infl
    # print(1)

if __name__ == '__main__':

    Tmax = 30
    Tmin = 20
    Srad = 12
    RAIN = 2      # P = 2   #precipitation(cm)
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
    CN = 75 ###具体见肖浏俊师兄的PPT，Williams-SCS curve number (CN)????????????????????????????????????????
    SOILPROP = {'NLAYR':NLAYR,'DLAYR':DLAYR,'DS':DS,'DUL':DUL,'SAT':SAT,'LL':LL,'BD':BD,'CN':CN}


    t = 1   #means time(d), t represents one day.
    I = 1   #irrigation(cm)

    LAI = 5
    # Fw = 8000
    PDT = 27
    HI = 0.40
    TBiomass = 8000
    SLA = 0.0023

    SW0 = [0.28,0.29,0.30,0.30]


    # Flood = True
    Flood = False

    # I = 1   #irrigation(cm)
    Interception = 0.009035012903468592
    aaa = Runoff(Interception, Flood, WEATHER,SOILPROP,I,SW0)
    print(aaa)


