###  Y/M/D 2023/11/29_Mia_lzy
###  This function is to calculate the inorganic N mining.

import math
def N_mining(SOILPROP,WEATHER,FLDhight,Flood,Nd,SW,SNH4_0,SNO3_0):
    '''

    :param SOILPROP: SOILPROP为土壤参数的字典，需用到 NLAYR层数, LL/SAT/DUL/FOM/FON/TOTN分别表示萎蔫含水量/饱和含水量/田间持水量/新鲜有机质/新鲜有机质中的含氮量/土壤无机氮含量
    :param WEATHER: 气象文件, 用到了 Tmax, Tmin，单位为℃;
    :param FLDhight: 淹水水位高度，单位为cm，默认值为0cm。
    :param Flood: 是否淹水，布尔类型
    :param Nd: 氮的矿化标准化天数；不同于ND（最大或潜在需氮量）
    :param SW: 土壤含水量（cm3/cm3）
    :param SNH4_0: 前一过程各层的铵态氮含量，单位为 mg NH4/kg 土壤
    :param SNO3_0: 前一过程各层的硝态氮含量，单位为 mg NO3/kg 土壤
    :return:
        Nminer, 土壤氮素的矿化速率
        TOTN, 土壤无机氮含量
        GRNOM, 总矿化氮量
        grcom, 新鲜有机质矿化量
        DECR_sum, 分解速率
        FW22, 影响矿化速率的湿度因子（范围为0-1，factor of water）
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

    #有机氮的矿化与微生物的固持
    Tmean = (WEATHER['Tmax'] + WEATHER['Tmin'])/2

    NLAYR = SOILPROP['NLAYR']

    LL = SOILPROP['LL']
    SAT = SOILPROP['SAT']
    DUL = SOILPROP['DUL']
    FOM = SOILPROP['FOM']
    FON = SOILPROP['FON']
    TOTN = SOILPROP['TOTN']
    ## Nminer 计算有机氮的矿化速率
    # FT1
    Q10 = 2
    T1opt = 30
    FT1_value = Q10 **((Tmean-T1opt)/10)
    FT1 = [FT1_value for i in range(NLAYR)]

    # FW1
    SWopt = [0 for i in range(NLAYR)]
    fE = [0 for i in range(NLAYR)]
    K1 = [0 for i in range(NLAYR)]
    Nminer = [0 for i in range(NLAYR)]
    FW1 = [0 for i in range(NLAYR)]
    K1opt = 5 * 10**(-4) ###??????K1opt为温度，水分等环境因素处于最佳时的矿化系数
    FWD = 0.2
    FWS = 0.4
    GRNOM = []
    grcom = []
    SAMN = []
    RNAC = []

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

        fE[L] = FT1[L] * FW1[L]
        K1[L] = K1opt * fE[L]
        SNorg = FON
        Nminer[L] = K1[L] * SNorg[L]  #Nminer表示土壤氮素的矿化速率，SNorg表示土壤有机氮量


    ## Nminer 计算有机氮的矿化速率
    if Flood == True:
        ###仅考虑温度因素影响矿化速率
        Nd = Nd + FT1[0]
    if Flood == False:
        sum_FT1FW1 = 0
        for L in range(NLAYR):
            ###考虑温度、湿度因素影响矿化速率
            sum_FT1FW1 = sum_FT1FW1 + FT1[L]*FW1[L]
        Nd = Nd + sum_FT1FW1/NLAYR
        SAMN.append(SNorg[L]*(1-math.exp(-K1opt*Nd)))


    ##计算矿化源GRNOM
    Tsoil = Tmean ###???？？？？？土壤温度和气温的关系
    FT2_value = 0.1 + 0.9*Tsoil/math.exp(9.93-0.35*Tsoil+Tsoil)
    FT2 = [FT2_value for i in range(NLAYR)]
    FW22 = [0 for i in range(NLAYR)]
    for L in range(NLAYR):
        if SW[L] < DUL[L]:
            # FW2[L] = (SW[L]-DUL[L])/(DUL[L]-LL[L])  ##值为负数，理论上应该为正数
            FW22[L] = (DUL[L]-SW[L])/(DUL[L]-LL[L]) ##根据理解修改代码
        if SW[L] > DUL[L]:
            FW22[L] = 1 - 0.5 *(SW[L]-DUL[L])/(SAT[L]-DUL[L])
        if FLDhight > 0:
            FW22[L] = 0.75
        # 仅考虑新鲜有机质，不考虑腐殖质。
        # FOM 表示新鲜有机质
        # FON 表示新鲜有机质中的氮含量
        # TOTN 表示土壤无机氮含量
        CNR = (0.4*FOM[L])/(FON[L]+TOTN[L])
        FCNR = math.exp(-0.693*(CNR-25)/25)
        RDECR = [1,1,1] # ？？？？？？？RDECR(i)为新鲜有机质的三个组分（碳水化合物、纤维素、木质素）的潜在分解速率
        DECR = [0 for i in range(NLAYR)]
        for i in range(2):
            DECR[i] = RDECR[i] * FT2[L] * FW22[L] * FCNR     # RDECR(i)为潜在分解速率
        DECR_sum = sum(DECR)
        GRNOM.append(DECR_sum * FON[L])
        grcom.append(DECR_sum * FOM[L])  #根据理解补充代码，grcom 为新鲜有机质矿化量；所以grcom = DECR_sum 分解速率*有机质含量


        ## 微生物的固持

        if Flood == True:
            REQN = 0.01
        if Flood == False:
            REQN = 0.02
        #grcom 表示新鲜有机质的矿化量
        RNAC.append(min(TOTN[L],grcom[L]*(REQN-FON[L]/FOM[L])))

    SNH4_t = [max(0,SNH4_0[L] + GRNOM[L]) for L in range(len(SNH4_0))]
    SN_t = [max(0,SNH4_t[L] + SNO3_t[L]) for L in range(len(SNH4_t))]

    return Nminer,TOTN,GRNOM,grcom,DECR_sum,FW22,SNH4_t,SNO3_t,SN_t

if __name__ == '__main__':

    # Tmean = 25
    Tmax = 35
    Tmin = 15
    WEATHER = {'Tmax':Tmax,'Tmin':Tmin}

    FLDhight = 0  #水位高度
    Flood = False

    Nd = 0  #有机质矿化标准天数Nd

    NLAYR = 4
    DLAYR = [10, 10, 10, 10]  # depth of each layer of soil(cm)
    DS = [10, 20, 30, 40]  # Cumulative depth in soil layer L (cm)
    DUL = [0.52, 0.53, 0.55, 0.56]
    SAT = [0.63, 0.59, 0.58, 0.57]
    LL = [0.28, 0.29, 0.30, 0.30]
    BD = [1.31, 1.27, 1.27, 1.30]  # soil bulk density(g/cm3), a soil physical parameter
    PH = [6.5, 6.5, 6.5, 6.5]
    SOILC = [0.41, 0.35, 0.27, 0.24]
    FOM = [6500, 6500, 6500, 6500]  # FOM 表示有机质含量
    FON = [1.14, 1.14, 1.14, 1.14]   # FON 表示新鲜有机质中的含氮量
    TOTN = [13.2,10.5,7.6,6.9]  # TOTN表示土壤无机态氮含量

    SW = [0.49, 0.53, 0.3, 0.2]  #各层土壤含水率
    SNO3_0 = [9.8, 7.3, 5.3, 4.1]
    SNH4_0 = [3.4, 3.2, 2.5, 2.2]

    SOILPROP = {'NLAYR': NLAYR, 'DLAYR': DLAYR, 'DS': DS, 'DUL': DUL, 'SAT': SAT, 'LL': LL, 'BD': BD,
                'PH': PH, 'SOILC': SOILC, 'FOM': FOM,'FON': FON, 'TOTN': TOTN}

    ddd = N_mining(SOILPROP,WEATHER,FLDhight,Flood,Nd,SW,SNH4_0,SNO3_0)
    print(ddd)