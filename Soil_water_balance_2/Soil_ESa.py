###  Y/M/D 2023/11/20_Mia_lzy
###  This function is to calculate ESa module of soil water balance.   # 农田蒸散，仅需模拟第一层。

import math

#### Kc ####


def ESaa(PDT,LAI,WEATHER,SOILPROP,SW2,k):
    '''
    :param PDT: Physiological Development Time, 生理发育时间，单位为d
    :param LAI: leaf area index, 叶面积指数，无量纲
    :param WEATHER: 气象文件, 用到了 Tmax, Tmin，单位为℃; Srad 为太阳辐射, 单位为 MJ/m2/d
    :param SOILPROP: SOILPROP为土壤参数的字典，需用到NLAYR 土壤层数，DUL田间持水量（cm3/cm3），LL萎蔫系数（cm3/cm3）。
    :param SW2: 前一过程各层的土壤含水量，单位为 cm3/cm3
    :param k: 冠层消光系数，extinction coefficient
    :return:
        ESa, 实际土壤蒸发, mm/d  ？？？？是否需要转换单位为cm/d
        ETp, 潜在作物蒸散, mm/d  ？？？？是否需要转换单位为cm/d
        ESp, 潜在土壤蒸发, mm/d  ？？？？是否需要转换单位为cm/d
        SW3, 经过这一过程后各层的土壤含水量，单位为 cm3/cm3
        SW2, 前一过程各层的土壤含水量，单位为 cm3/cm3
    '''
    # ESa 实际土壤蒸发
    # ETp 潜在作物蒸散
    # ESp 潜在土壤蒸发

    Tmax = WEATHER['Tmax']
    Tmin = WEATHER['Tmin']
    Srad = WEATHER['Srad']


    NLAYR = SOILPROP['NLAYR']
    DLAYR = SOILPROP['DLAYR']
    DUL = SOILPROP['DUL']
    BD = SOILPROP['BD']
    LL = SOILPROP['LL']

    # SW3 = [0,0,0,0]
    SW3 = [0 for i in range(NLAYR)]

    SoilAI = 0.08  # SoilAI means Reflectivity of bare soil in farmland, when dry land, SoilAI = 0.23; when paddy field, SoilAI = 0.08.

    if PDT <= 0:  # before seedling
        Albedo = SoilAI  # albedo 为田间反射率
    if PDT > 0 and PDT <= 14.5:  # from seedling stage to jointing stage
        Albedo = 0.23 - (0.23 - SoilAI) * math.exp(-0.75 * LAI)
    if PDT > 14.5 and PDT <= 56:  # from jointing stage to maturity stage
        Albedo = 0.23 * (LAI - 4) ** 2 / 1.1
    if PDT > 56:  ####added by myself，防止成熟最后一天PDT超过56，导致Albedo为空
        Albedo = 0.23 * (LAI - 4) ** 2 / 1.1

    if Tmax < 5:
        Kt = 0.01 * math.exp(0.18 * (Tmax + 20))
    if Tmax >= 5 and Tmax <= 24:
        Kt = 1.1
    if Tmax > 24:
        Kt = 0.05 * (Tmax - 24) + 1.1

    Td = 0.6 * Tmax + 0.4 * Tmin

    ETpRe = Kt * Srad * (0.00488 - 0.00437 * Albedo) * (Td + 29)

    Kc = 0.7  # Kc is realted to crop phenology. to simplified this process, we fixed Kc as a constant.
    if LAI <= 1.5:
        ETp = ETpRe
    if LAI > 1.5 and LAI < 5:
        ETp = ETpRe * ((Kc - 1) * LAI + (5 - 1.5 * Kc)) / 3.5  # crop coefficient
    if LAI >= 5:
        ETp = Kc * ETpRe

    if LAI < 1:
        ESp = ETp * (1 - 0.43 * LAI)
    if LAI > 1:
        ESp = ETpRe * math.exp(-k * LAI)
        # k = 0.45~0.65, k means extinction coefficient (determined by whether vertical leaf canopy or horizontal leaf canopy)

    L = 0  # 第一层
    if SW2[L] > DUL[L]:  ######？？？？？？？？？？此处的SW是否变化，是入渗前的还是入渗后的
        ESa = ESp
    if SW2[L] <= DUL[L] and SW2[L] > 1 / 3 * LL[L]:
        ESa = ESp * (SW2[L] - 1 / 3 * LL[L]) / (DUL[L] - 1 / 3 * LL[L])
    if SW2[L] <= 1 / 3 * LL[L]:
        ESa = 0
    SW3[L] = max(LL[L], SW2[L] - ESa) ### added by mysealf
    for L in range(1,NLAYR):  #第一层之后的其他层
        SW3[L] = SW2[L]

    return ESa, ETp, ESp, SW3, SW2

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
    BD = [1.31,1.27,1.27,1.30]   #soil bulk density(cm3/cm3), a soil physical parameter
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
    SW1 = [0.52, 0.53, 0.55, 0.56]
    SW2 = [0.52, 0.53, 0.55, 0.56]
    k = 0.6

    aaa = ESaa(PDT,LAI,WEATHER,SOILPROP,SW2,k)
    print(aaa)
