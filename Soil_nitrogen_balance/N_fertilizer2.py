###  Y/M/D 2023/11/24_Mia_lzy
###  This function is to calculate the inorganic N after N fertilizer.
###  未完成
import pandas as pd

#判断这一天是否施氮肥,功能尚未实现，需补充！！！

def N_fertilizer(SNH4_0,SNO3_0,Nfertilizer_path,SOILPROP):
    '''

    :param SNH4_0: 前一过程各层的铵态氮含量，单位为 mg NH4/kg 土壤
    :param SNO3_0: 前一过程各层的硝态氮含量，单位为 mg NO3/kg 土壤
    :param Nfertilizer: 字典类型，施氮情景，如氮肥施用量, 单位为 kg N/ha
    :param SOILPROP: SOILPROP为土壤参数的字典，需用到 DLAYR土层厚度（cm）, BD容重（g/cm3）
    :return:
        SNH4_t, 经过这一过程后各层的铵态氮含量，单位为 mg NH4/kg 土壤
        SNO3_t, 经过这一过程后各层的硝态氮含量，单位为 mg NO3/kg 土壤
        SN_t, 经过这一过程后各层的总氮含量，单位为 mg N/kg 土壤，SN_t = SNH4_t + SNO3_t
        Nfer, 肥料施入土壤后，土壤增加的含氮量，单位为 mg N/ka 土壤 （视肥料种类确定铵态氮和硝态氮）
    '''
    path = Nfertilizer_path
    Nfertilizer = pd.read_csv(path, encoding='ANSI')
    for i in range(3):
        N_fertilizer_i = Nfertilizer.iloc[i]

    Nfer = [0,0,0,0]
    # Nfer[0] = Nfertilizer['amount']*1000*1000/10000/10000/(SOILPROP['DLAYR'][0]*SOILPROP['BD'][0])  ##施肥量的单位kg/ha换算为土壤氮含量的单位mg/g

    # SNH4_0 = tuple(SNH4_0)
    # SNO3_0 = tuple(SNO3_0)
    # SNH4_t = list(SNH4_0)
    # SNO3_t = list(SNO3_0)

    SNH4_t = SNH4_0.copy()
    SNO3_t = SNO3_0.copy()

    # print('SNH4',SNH4_0)
    # print('SNO3',SNO3_0)
    if N_f == True:  #判断这一天是否施氮肥,功能尚未实现，需补充
        Nfer[0] = Nfertilizer['amount']*1000*1000/10000/10000/(SOILPROP['DLAYR'][0]*SOILPROP['BD'][0])*1000  ##施肥量的单位kg/ha换算为土壤氮含量的单位mg/kg
        if (Nfertilizer['kind'] == 'SNH4'):
            SNH4_t[0] = Nfer[0]+SNH4_0[0]  #氮肥的施入只改变第一层土壤的含氮量
        if (Nfertilizer['kind'] == 'SNO3'):
            SNO3_t[0] = Nfer[0]+SNO3_0[0]  #氮肥的施入只改变第一层土壤的含氮量
        SN_t = [SNH4_t[L] + SNO3_t[L] for L in range(len(SNH4_t))]
        # print('SNH4',SNH4_0)
        # print('SNO3',SNO3_0)
    if N_f == False: #判断这一天是否施氮肥
        SN_t = [SNH4_t[L] + SNO3_t[L] for L in range(len(SNH4_t))]
    return SNH4_t,SNO3_t,SN_t,Nfer

if __name__ == '__main__':
    Nfertilizer = {'kind':'SNH4','amount':200,'depth':3,'date':'20230315'}  ## 分别表示施肥种类，施肥量,施肥深度和施肥日期，施氮量的单位为kg/ha，如200kg N/ha
    Nfertilizer_path = 'D:/Mia/fertilizer.csv'

    SNO3_0 = [9.8, 7.3, 5.3, 4.1]  #单位为 mg [N]/kg 土壤 = g/Mg, 列表格式
    # SNO3_0 = (9.8, 7.3, 5.3, 4.1)  #单位为 mg [N]/kg 土壤 = g/Mg, 元组格式
    # SNH4_0 = [3.4, 3.2, 2.5, 2.2]   # Nfixed <0  #单位为 mg [N]/kg 土壤
    SNH4_0 = [2.2, 2.2, 1.5, 1.2]   #单位为 mg [N]/kg 土壤, 列表格式
    # SNH4_0 = (2.2, 2.2, 1.5, 1.2)   #单位为 mg [N]/kg 土壤, 元组格式
    # SN = [SNO3[L]+SNH4[L] for L in range(len(SNH4))]    #单位为 mg [N]/kg 土壤

    BD = [1.31, 1.27, 1.27, 1.30]  # soil bulk density(g/cm3), a soil physical parameter
    DLAYR = [10, 10, 10, 10]  # depth of each layer of soil(cm)
    SOILPROP = {'BD':BD,'DLAYR':DLAYR}
    ccc = N_fertilizer(SNH4_0,SNO3_0,Nfertilizer,SOILPROP)
    print(ccc)