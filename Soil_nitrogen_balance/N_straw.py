###  Y/M/D 2023/11/29_Mia_lzy
###  This function is to calculate the inorganic N in straw.

import math
def N_straw(WEATHER,SOILPROP,straw,Flood,Nd,doy,FW2,Nstrawm,SNH4_0,SNO3_0):
    '''

    :param WEATHER: WEATHER: 气象文件, 用到了 Tmax, Tmin，单位为℃; P 为降雨量, 单位为cm;
    :param SOILPROP: SOILPROP为土壤参数的字典，需用到NLAYR 土壤层数
    :param straw: 字典类型，包含秸秆量（单位需转换，kg/ha→g/cm2）和秸秆含氮量（%）
    :param Flood: 是否淹水，布尔类型
    :param Nd: 秸秆分解标准化天数；不同于ND（最大或潜在需氮量）
    :param doy: doy表示日序，day of year
    :param FW2: 影响秸秆分解速率的土壤湿度因子（值为0-1），列表类型
    :param Nstrawm: 秸秆分解净释放氮量（需注意单位）
    :param SNH4_0: 前一过程各层的铵态氮含量，单位为 mg NH4/kg 土壤
    :param SNO3_0: 前一过程各层的硝态氮含量，单位为 mg NO3/kg 土壤
    :return:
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

    # DLAYR = SOILPROP['DLAYR']
    NLAYR = SOILPROP['NLAYR']

    NCstraw = straw['straw_N_content']
    STRAW = straw['straw_amount']

    P = WEATHER['RAIN']
    Tmean = (WEATHER['Tmax'] + WEATHER['Tmin'])/2

    # FT1 从N_mining 矿化模块借用
    Q10 =2
    T1opt =30
    # FT1_value = Q10 ** ((Tmean - T1opt) / 10)
    # FT1 = [FT1_value for i in range(NLAYR)]
    FT1 = Q10 ** ((Tmean - T1opt) / 10)

    # NCstraw为秸秆含氮量
    FN = 0.570 + 0.126 * NCstraw
    if P >= 4:
        PC = 1
    if P < 4:
        PC = P/4
    # FW2 为水分影响因子
    t = doy
    # FW2 = 0.7*FW2[t-1] + 0.3*PC
    FW2.append(0.7*FW2[t-1] + 0.3*PC)
    # FW2 = [0.7*FW + 0.3*PC for FW in FW2[t-1]]  # 根据前一天的FW计算得到
    # FW2_array = []
    # FW2_array.append(FW2)
    K2opt = 0.01
    # STRAW 秸秆量
    # STRAWL 秸秆分解残余量

    # Nd表示标准化天数，从N_mining 模块借用  (## Nminer 计算有机氮的矿化速率)
    if Flood == True:
        ###仅考虑温度因素影响矿化速率
        Nd = Nd + FT1[0]
    if Flood == False:
        # sum_FT1FW2 = 0
        # for L in range(NLAYR):
        #     ###考虑温度、湿度因素影响矿化速率
        #     sum_FT1FW2 = sum_FT1FW2 + FT1[L]*FW2[L]
        sum_FT1FW2 = FT1 * FW2[doy]
        Nd = Nd + sum_FT1FW2/NLAYR


    STRAWL = STRAW * math.exp(-K2opt*FN*FW2[doy]*FT1*Nd)

    c2 = 1.0  ##c2 为与秸秆种类有关的矫正系数，绿肥取 1.2，油菜茎、荚壳取 1.0，禾谷类秸秆取 0.8。
    NCstrawl = (0.05-NCstraw)*(Nd/150**c2+NCstraw)
    Nstrawl = STRAWL*NCstrawl
    # Nstrawm = STRAW*NCstraw-Nstrawl
    # delta_Nstrawm = Nstrawm-Nstrawm[t-1]
    Nstrawm.append(STRAW*NCstraw-Nstrawl)
    delta_Nstrawm = [0 for i in range(len(SNH4_0))]
    delta_Nstrawm[0] = Nstrawm[t]-Nstrawm[t-1]


    # print('SNH4',SNH4_0)
    # print('SNO3',SNO3_0)
    if delta_Nstrawm[0]<0: ###added by myself
        delta_Nstrawm[0] = 0
    SNH4_t[0] += delta_Nstrawm[0]
    SN_t = [SNH4_t[L] + SNO3_t[L] for L in range(len(SNH4_t))]

    # print('SNH4',SNH4_0)
    # print('SNO3',SNO3_0)

    return FW2,NCstrawl,Nstrawl,Nstrawm,delta_Nstrawm,SNH4_t,SNO3_t,SN_t

if __name__ == '__main__':
    print(1)

    NLAYR = 4
    DLAYR = [10,10,10,10]  # depth of each layer of soil(cm)
    DS = [10,20,30,40]  # Cumulative depth in soil layer L (cm)
    DUL = [0.52,0.53,0.55,0.56]
    SAT = [0.63,0.59,0.58,0.57]
    LL = [0.28, 0.29, 0.30, 0.30]
    BD = [1.31,1.27,1.27,1.30]   #soil bulk density(g/cm3), a soil physical parameter
    SNO3_0 = [9.8,7.3,5.3,4.1]
    SNH4_0 = [3.4,3.2,2.5,2.2]
    SOILPROP = {'NLAYR':NLAYR,'DLAYR':DLAYR,'DS':DS,'DUL':DUL,'SAT':SAT,'LL':LL,'BD':BD}

    Nd = 0  #秸秆分解标准化天数

    doy = 1
    # FW2 = [[1,1,1,1]]
    FW2 = [1]  #水分效应因子
    Nstrawm = [0] #氮素累积净释放
    # NCstraw = 16 #(g/kg)  紫云英秸秆（含氮 27.5g/kg）、标准秸秆（C︰N 为 25︰1 的秸秆，含氮 16g/kg）、水稻秸秆（含氮 5g/kg）
    # STRAW = 3000 #(kg/ha)

    Flood = False

    straw_N_content = 16/1000  # (16 g/kg = 16/1000 g/g)  紫云英秸秆（含氮 27.5g/kg）、标准秸秆（C︰N 为 25︰1 的秸秆，含氮 16g/kg）、水稻秸秆（含氮 5g/kg）
    straw_amonut = 3000*1000/10000/10000 #(3000 kg/ha = 3000*1000/10000/10000 g/cm2)
    straw = {'straw_N_content':straw_N_content,'straw_amount':straw_amonut}


    P = 3 #降雨（cm）
    RAIN = P
    Tmin = 20
    Tmax = 30
    # Tmean = 25
    WEATHER = {'Tmin':Tmin,'Tmax':Tmax,'RAIN':RAIN}

    ccc = N_straw(WEATHER,SOILPROP,straw,Flood,Nd,doy,FW2,Nstrawm,SNH4_0,SNO3_0)
    print(ccc)