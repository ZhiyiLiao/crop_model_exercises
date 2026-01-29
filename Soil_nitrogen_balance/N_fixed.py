###  Y/M/D 2023/12/19_Mia_lzy
###  This function is to calculate fixed inorganic N.

# 土壤中氮的固定，主要模拟铵态氮的变化
import math
def N_fixed(SNH4_0,SNO3_0,SOILPROP):
    '''

    :param SNH4_0: 前一过程各层的铵态氮含量，单位为 mg NH4/kg 土壤
    :param SNO3_0: 前一过程各层的硝态氮含量，单位为 mg NO3/kg 土壤
    :param SOILPROP: SOILPROP为土壤参数的字典，需用到 NLAYR层数, CLAY黏粒含量（范围在0-1之间）
    :return:
        Nfixed, 固定的氮，mg N/kg 土壤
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

    NLAYR = SOILPROP['NLAYR']
    CLAY = SOILPROP['CLAY']
    # SNH4 = SOILPROP['SNH4']
    Nfixed = []
    for L in range(NLAYR):
        # print(0.47*math.log(SNH4[L]))
        if SNH4_0[L] <= 0:  ###added by myself
            SNH4_0[L] = 0.01
        Nfixed.append((0.41-0.47*math.log(SNH4_0[L]))*(CLAY[L]/0.63))   # SNH4_0[L] > 0
        if Nfixed[L]<0:
            Nfixed[L] = 0

    SNH4_t = [max(0,SNH4_0[L] + Nfixed[L]) for L in range(len(SNH4_0))]
    SN_t = [max(0,SNH4_t[L] + SNO3_t[L]) for L in range(len(SNH4_t))]
    return Nfixed,SNH4_t,SNO3_t,SN_t

if __name__ == '__main__':
    SNH4_0 = [2.2,2.2,1.5,1.2]   #单位为 mg [N]/kg 土壤 = g/Mg
    SNO3_0 = [9.8, 7.3, 5.3, 4.1]   #单位为 mg [N]/kg 土壤 = g/Mg
    # SNH4 = [3.4,3.2,2.5,2.2]    # Nfixed <0
    CLAY = [0.33,0.33,0.33,0.33]
    NLAYR =4
    SOILPROP = {'NLAYR':NLAYR,'CLAY':CLAY}
    ccc = N_fixed(SNH4_0,SNO3_0,SOILPROP)
    print(ccc)