###  Y/M/D 2023/11/29_Mia_lzy
###  This function is to calculate the inorganic N of nitrification and denitrification.


## SOILPROP中变量SOILC有疑问，可在DSSAT源码Soil/GHG/Denit-ceres.for文件中找到该变量，搜索SOILC或SSOMC

# 硝化与反硝化，主要模拟硝态氮的含量
import math
def N_denitrification(SOILPROP,WEATHER,SW,Flood,CNI,SNH4_0,SNO3_0):
    '''

    :param SOILPROP: SOILPROP为土壤参数的字典，需用到NLAYR 土壤层数，DUL田间持水量（cm3/cm3），LL萎蔫系数（cm3/cm3）,SAT饱和含水量（cm3/cm3），PH值，SOILC土壤碳含量，FOM土壤新鲜有机质含量
    :param WEATHER: WEATHER: 气象文件, 用到了 Tmax, Tmin，单位为℃;
    :param SW: 各土层土壤含水量，单位为cm3/cm3
    :param Flood: 是否淹水，该变量为布尔类型
    :param CNI: 列表类型，CNI(L)为第 L 土层前 1 天的相对硝化潜力
    :param SNH4_0: 前一过程各层的铵态氮含量，单位为 mg NH4/kg 土壤
    :param SNO3_0: 前一过程各层的硝态氮含量，单位为 mg NO3/kg 土壤
    :return:
        CNI, 经过这一过程后，CNI(L)为第 L 土层的相对硝化潜力
        DNRATE, 反硝化速率
        SNH4_t, 经过这一过程后各层的铵态氮含量，单位为 mg NH4/kg 土壤
        SNO3_t, 经过这一过程后各层的硝态氮含量，单位为 mg NO3/kg 土壤
        SN_t, 经过这一过程后各层的总氮含量，单位为 mg N/kg 土壤，SN_t = SNH4_t + SNO3_t
    '''

    # SNH4_0 = tuple(SNH4_0)
    # SNO3_0 = tuple(SNO3_0)
    # SNH4_t = list(SNH4_0)
    # SNO3_t = list(SNO3_0)
    SNH4_t = SNH4_0.copy()
    SNO3_t = SNO3_0.copy()

    Tmean = (WEATHER['Tmax'] + WEATHER['Tmin'])/2

    NLAYR = SOILPROP['NLAYR']
    DUL = SOILPROP['DUL']
    LL = SOILPROP['LL']
    SAT = SOILPROP['SAT']
    PH = SOILPROP['PH']
    SOILC = SOILPROP['SOILC']
    # HUM = SOILPROP['HUM']
    FOM = SOILPROP['FOM']

    # FT1
    Q10 = 2
    T1opt = 30
    FT1_value = Q10 **((Tmean-T1opt)/10)
    FT1 = [FT1_value for i in range(NLAYR)]
    # FW1
    FW1 = [0 for i in range(NLAYR)]
    SWopt = [0 for i in range(NLAYR)]
    SWopt = [0 for i in range(NLAYR)]
    FWD = 0.2
    FWS = 0.4
    PHFACT = []
    DNRATE = []

    for L in range(NLAYR):
        a = 0.9 #a = 0.8,clay; a=0.9, loam; a=1,sandy.
        SWopt[L] = DUL[L] * a
        if SW[L] <= LL[L]:
            FW1[L] = FWD
        if SW[L] > LL[L] and SW[L] <= SWopt[L]:
            FW1[L] = FWD +(1-FWD)*(SW[L]-LL[L])/(SWopt[L]-LL[L])
        if SW[L] > SWopt[L] and SW[L] <= SAT[L]:
            FW1[L] = 1-(1-FWS)*(SW[L]-SWopt[L])/(SAT[L]-SWopt[L])
        if SW[L] > SAT[L]:
            FW1[L] = FWS
        # PHFACT
        PHFACT.append(min(1.0, 0.33 * PH[L] - 1.36))
        if Flood == True:
            PHFACT.append(1.0)

        SANC = 1 - math.exp(-0.01363*SNH4_0[L])
        ELNC = min(FT1[L],FW1[L],SANC)
        RP2 = CNI[L]*math.exp(2.302*ELNC)
        A = min(RP2,FW1[L],FT1[L],PHFACT[L])
        B = ((A*40*SNH4_0[L])/(SNH4_0[L]+90))*SNH4_0[L]
        RNTRF = min(B,SNH4_0[L])

        SNO3_t[L] = SNO3_0[L]+RNTRF
        SNH4_t[L] = SNH4_0[L]-RNTRF
        ST = Tmean # ST soil temperature, resumed that it equals air temperature.

        # 计算反硝化速率DNRATE，单位为kg [N] / ha / d
        if Flood == True:   ##淹水时才计算反硝化速率
            # SOILC = 0.38 *HUM[L]
            FSW = (SAT[L]-SW[L])/(SAT[L]-DUL[L])
            FST = 0.1 *math.exp(0.046*ST)
            CW = 24.5 + 0.0031*SOILC[L] +0.4*FOM[L]
            # CW = 24.5 + 0.0031*SOILC[L] +0.4*FMO
            DNRATE.append(6*10**-5*CW*SNO3_0[L]*FSW*FST*DLAYR[L])
        if Flood == False:  ##未淹水时，反硝化速率为0
            DNRATE.append(0)

    SNO3_t = [max(0,SNO3_t[L] - DNRATE[L]) for L in range(len(SNO3_0))]
    SN_t = [max(0,SNH4_t[L] + SNO3_t[L]) for L in range(len(SNH4_t))]

    return CNI,DNRATE,SNH4_t,SNO3_t,SN_t



if __name__ == '__main__':

    NLAYR = 4  # 土壤分层的总层数
    DLAYR = [10,10,10,10]   # depth of each layer of soil(cm)，每一层土壤的厚度
    DS = [10,20,30,40]   # Cumulative depth in soil layer L (cm)，连续土层的深度，相对于DLAYR参数
    DUL = [0.52,0.53,0.55,0.56]   #DUL  各土层的田间持水量
    SAT = [0.63,0.59,0.58,0.57]   #SAT  各土层的饱和含水量
    LL = [0.28, 0.29, 0.30, 0.30]   #LL  各土层的萎蔫系数
    BD = [1.31,1.27,1.27,1.30]   #soil bulk density(g/cm3), a soil physical parameter，土壤容重
    SNO3_0 = [9.8,7.3,5.3,4.1]   #各土层的硝态氮含量，单位为 mg NH4/kg 土壤
    SNH4_0 = [3.4,3.2,2.5,2.2]   #各土层的铵态氮含量
    PH = [6.5,6.5,6.5,6.5]    #各土层的PH值
    SOILC = [0.41,0.35,0.27,0.24]  #土壤碳含量（包括新鲜有机质和腐殖质中的碳，单位为kg/ha，则列表中的值不对，SOILC = 0.38 *HUM[L]）；
    # SOILC = [0.41,0.35,0.27,0.24] （另一种认为是土壤有机质中的碳含量）
    # FOM = [1.14,1.14,1.14,1.14]  # FOM 表示有机质含量
    FOM = [6500, 6500, 6500, 6500]  # FOM 表示各土层的有机质含量,单位为kg/ha
    SOILPROP = {'NLAYR':NLAYR,'DLAYR':DLAYR,'DS':DS,'DUL':DUL,'SAT':SAT,'LL':LL,'BD':BD,'PH':PH,'SOILC':SOILC,'FOM':FOM}
    Flood = False    # 是否淹水
    # Flood = True    # 是否淹水

    # Tmean = 25    # 平均气温
    Tmax = 35
    Tmin = 15
    WEATHER = {'Tmax':Tmax,'Tmin':Tmin}

    SW = [0.49, 0.53, 0.3, 0.2]  #各层土壤含水率
    CNI = [1,1,1,1]  # CNI(L)为第 L 土层前 1 天的相对硝化潜力

    ddd = N_denitrification(SOILPROP,WEATHER,SW,Flood,CNI,SNH4_0,SNO3_0)

    print(ddd)

