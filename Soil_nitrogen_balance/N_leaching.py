###  Y/M/D 2023/11/29_Mia_lzy
###  This function is to calculate the inorganic N leaching.

# 土壤中氮的淋洗，主要模拟硝态氮的变化
def N_leaching(SOILPROP,SW,FLOW,SNO3_0,SNH4_0):
    '''

    :param SOILPROP: SOILPROP为土壤参数的字典，需用到 NLAYR层数, DLAYR土层厚度（cm）
    :param SW: 土壤含水量（cm3/cm3）
    :param FLOW: 土壤层间水分流动，主要为土壤水分入渗量，单位为cm3/cm3/d
    :param SNH4_0: 前一过程各层的铵态氮含量，单位为 mg NH4/kg 土壤
    :param SNO3_0: 前一过程各层的硝态氮含量，单位为 mg NO3/kg 土壤
    :return:
        SNH4_t, 经过这一过程后各层的铵态氮含量，单位为 mg NH4/kg 土壤
        SNO3_t, 经过这一过程后各层的硝态氮含量，单位为 mg NO3/kg 土壤
        SN_t, 经过这一过程后各层的总氮含量，单位为 mg N/kg 土壤，SN_t = SNH4_t + SNO3_t
        NOUT, 表示每层土壤流失到下一层土壤的含氮量，单位为 mg N/kg 土壤
    '''

    # SNH4_0 = tuple(SNH4_0)
    # SNO3_0 = tuple(SNO3_0)
    # SNH4_t = list(SNH4_0)
    # SNO3_t = list(SNO3_0)

    SNH4_t = SNH4_0.copy()
    SNO3_t = SNO3_0.copy()

    ### For dry land 旱地, not for flooded land.
    DLAYR = SOILPROP['DLAYR']
    NLAYR = SOILPROP['NLAYR']
    # SNO3 = SOILPROP['SNO3']

    NOUT = []
    for L in range(NLAYR):
        if SNO3_0[L] <= 1:
            NOUT.append(0)
        if SNO3_0[L] > 1:
            ccc = SNO3_0[L]*FLOW[L]/(SW[L]*DLAYR[L]+FLOW[L])
            NOUT.append(ccc)
            SNO3_t[L] = max(0,SNO3_0[L] - NOUT[L])  ## the residual SNO3 of soil layer L
    SN_t = [SNH4_t[L] + SNO3_t[L] for L in range(len(SNH4_t))]

    ### For flooded land 水田 ????


    return SNH4_t,SNO3_t,SN_t,NOUT   #NOUT表示每层土壤流失到下一层土壤的含氮量；SNO3表示土壤中的硝态氮含量。

if __name__ == '__main__':
    NLAYR = 4
    DLAYR = [10,10,10,10]  # depth of each layer of soil(cm)
    DS = [10,20,30,40]  # Cumulative depth in soil layer L (cm)
    DUL = [0.52,0.53,0.55,0.56]
    SAT = [0.63,0.59,0.58,0.57]
    LL = [0.28, 0.29, 0.30, 0.30]
    BD = [1.31,1.27,1.27,1.30]   #soil bulk density(g/cm3), a soil physical parameter
    SOILPROP = {'NLAYR':NLAYR,'DLAYR':DLAYR,'DS':DS,'DUL':DUL,'SAT':SAT,'LL':LL,'BD':BD}

    SNO3_0 = [9.8,7.3,5.3,4.1]
    SNH4_0 = [3.4,3.2,2.5,2.2]
    SW0 = [0.28,0.29,0.30,0.30]

    sum_Pinf = [2.95,2.95,2.95,2.95]  ##from Soil_Pinf
    FLOW = sum_Pinf

    print(SNO3_0)
    aaa = N_leaching(SOILPROP,SW0,FLOW,SNO3_0,SNH4_0)
    print(aaa)