###  Y/M/D 2023/11/24_Mia_lzy
###  This function is to calculate the inorganic N balance module.

from Soil_nitrogen_balance import N_fertilizer,N_leaching,N_mining,N_fixed,N_denitrification,N_uptake,N_straw
# import N_leaching
# import N_mining
# import N_fixed
# import N_denitrification
# import N_uptake
# import N_straw
# import N_fertilizer
def Soil_layer_daily_N(WEATHER,SOILPROP,PDT,doy,SW,FLOW,straw,Nfertilizer,SNH4_0,SNO3_0,CNI,Nstrawm,FW2,Nd,N_organ,FLDhight = 0,Flood = False):
    '''

    :param WEATHER: 气象文件, 用到了 Tmax, Tmin，单位为℃; P 为降雨量, 单位为cm; Srad 为太阳辐射, 单位为 MJ/m2/d
    :param SOILPROP: SOILPROP为土壤参数的字典，需用到 NLAYR层数, CLAY黏粒含量（范围在0-1之间）等参数
    :param PDT: Physiological Development Time, 生理发育时间，单位为d
    :param doy: doy表示日序，day of year, 如1月1日一年中的第1天，doy=1
    :param SW: 土壤含水量（cm3/cm3）
    :param FLOW: 土壤层间水分流动，主要为土壤水分入渗量，单位为cm3/cm3/d
    :param straw: 字典类型，包含秸秆量（单位需转换，kg/ha→g/cm2）和秸秆含氮量（%）
    :param Nfertilizer: 字典类型，施氮情景，如氮肥施用量, 单位为 kg N/ha
    :param SNH4_0: 前一天各层的铵态氮含量，单位为 mg NH4/kg 土壤
    :param SNO3_0: 前一天各层的硝态氮含量，单位为 mg NO3/kg 土壤
    :param CNI: 列表类型，CNI(L)为第 L 土层前 1 天的相对硝化潜力
    :param Nstrawm: 秸秆分解净释放氮量（需注意单位）
    :param FW2: 影响秸秆分解速率的土壤湿度因子（值为0-1），（注意各个过程水分（湿度）影响因子的计算是否一致）
    :param Nd: 秸秆分解/氮的矿化过程的标准化天数；不同于ND（最大或潜在需氮量）
    :param N_organ: 字典，各个器官的临界氮浓度曲线总的参数和干物质
    :param FLDhight: 淹水水位高度，单位为cm，默认值为0cm。
    :param Flood: 是否淹水，布尔类型
    :return:
        aaa, 各层土壤无机氮含量的变化量（最终过程SN7-前一天SN0）
        bbb, 各个收支过程土壤无机氮含量的变化量（计算收支），aaa=bbb即土壤水分平衡
        SNH4_7, 经过这一天后各层的铵态氮含量，单位为 mg NH4/kg 土壤
        SNO3_7, 经过这一天后各层的硝态氮含量，单位为 mg NO3/kg 土壤
        SN_7, 经过这一天后各层的总氮含量，单位为 mg N/kg 土壤，SN_t = SNH4_t + SNO3_t
        Nstrawm, 秸秆分解净释放氮量（需注意单位）
        FW2, 影响秸秆分解速率的土壤湿度因子（值为0-1），（注意各个过程水分（湿度）影响因子的计算是否一致）
        CNI是否需要输出？？？
    '''
    NLAYR = SOILPROP['NLAYR']
    # print(SNH4_0)
    # print(SNO3_0)
    SN_0 = [SNH4_0[L] + SNO3_0[L] for L in range(NLAYR)]
    ##########################
    #####  N fertilizer  #####
    ##########################
    # print('SNH4',SNH4_0)
    # print('SNO3',SNO3_0)
    SNH4_1, SNO3_1, SN_1, Nfer = N_fertilizer.N_fertilizer(SNH4_0,SNO3_0,Nfertilizer,SOILPROP)   # NH4+ or NO3-
    Nfertilizer = Nfer
    # print('SNH4',SNH4_0)
    # print('SNO3',SNO3_0)

    ##########################
    ####### N mining #########
    ##########################
    Nminer,TOTN,GRNOM,grcom,DECR_sum,FW22,SNH4_2,SNO3_2,SN_2 = N_mining.N_mining(SOILPROP,WEATHER,FLDhight,Flood,Nd,SW,SNH4_1,SNO3_1) # NH4+
    Nmineralize = GRNOM   #有机氮的矿化量


    ##########################
    ####### N fixed #########
    ##########################
    Nfixed,SNH4_3,SNO3_3,SN_3 = N_fixed.N_fixed(SNH4_2,SNO3_2,SOILPROP)  # NH4+
    Na = Nfixed   #氮的固定量（铵态氮）


    #########################
    ####### N straw #######
    #########################
    FW2,NCstrawl,Nstrawl,Nstrawm,delta_Nstrawm,SNH4_4,SNO3_4,SN_4 = N_straw.N_straw(WEATHER,SOILPROP,straw,Flood,Nd,doy,FW2,Nstrawm,SNH4_3,SNO3_3)  # NH4+ 经过查找资料，认为秸秆分解的氮在初期为铵态氮，后期经过硝化反应有可能转变为硝态氮
    N_increase = delta_Nstrawm   #有机氮的分解



    ##########################
    ####### N leaching #######
    ##########################
    ### For dry land 旱地, not for flooded land.
    SNH4_5,SNO3_5,SN_5,NOUT= N_leaching.N_leaching(SOILPROP,SW,FLOW,SNO3_4,SNH4_4)    #NOUT表示每层土壤流失到下一层土壤的含氮量；SNO3表示土壤中的硝态氮含量。  # NO3-
    # print(NOUT)
    # print(SNO3_5)
    Nl = NOUT   #氮的淋洗(硝态氮)


    ##################################
    ####### N dinitrification #######
    ##################################
    CNI,DNRATE,SNH4_6,SNO3_6,SN_6 = N_denitrification.N_denitrification(SOILPROP, WEATHER, SW, Flood, CNI,SNH4_5,SNO3_5)   # NO3-
    Nde = DNRATE   #反硝化作用


    #########################
    ####### N uptake #######
    #########################
    FN1,FN2,FN4,FN3,ANup,ANup_array,NR,SNH4_7,SNO3_7,SN_7 = N_uptake.N_uptake(N_organ,SNH4_6,SNO3_6,PDT)   # NH4+ or NO3-
    Nu = ANup_array   #氮的吸收



    aaa = []
    bbb = []
    for L in range(NLAYR):
        t = 1
        aaa.append((SN_7[L]-SN_0[L])/t)  ###土壤无机氮的变化量
        bbb.append(Na[L] + Nfertilizer[L] + Nmineralize[L] + N_increase[L] - Nde[L] - Nl[L] - Nu[L])

    return aaa,bbb,SNH4_7,SNO3_7,SN_7,Nstrawm,FW2
    # return aaa, bbb, SNH4_0,SNO3_0,SN_0,SNH4_1,SNO3_1,SN_1,SNH4_2,SNO3_2,SN_2,SNH4_3,SNO3_3,SN_3,SNH4_4,SNO3_4,SN_4,SNH4_5,SNO3_5,SN_5,SNH4_6,SNO3_6,SN_6,SNH4_7,SNO3_7,SN_7

if __name__ == '__main__':
    # print(1)

    P = 3 #降雨（cm）
    RAIN = P
    Tmin = 20
    Tmax = 30
    # Tmean = 25
    WEATHER = {'Tmin':Tmin,'Tmax':Tmax,'RAIN':RAIN}

    NLAYR = 4
    DLAYR = [10, 10, 10, 10]  # depth of each layer of soil(cm)
    DS = [10, 20, 30, 40]  # Cumulative depth in soil layer L (cm)
    DUL = [0.52, 0.53, 0.55, 0.56]
    SAT = [0.63, 0.59, 0.58, 0.57]
    LL = [0.28, 0.29, 0.30, 0.30]
    BD = [1.31, 1.27, 1.27, 1.30]  # soil bulk density(g/cm3), a soil physical parameter
    PH = [6.5, 6.5, 6.5, 6.5]
    SOILC = [0.41, 0.35, 0.27, 0.24]  # 土壤碳含量
    FOM = [6500, 6500, 6500, 6500]  # FOM 表示有机质含量
    FON = [1.14, 1.14, 1.14, 1.14]   # FON 表示新鲜有机质中的含氮量
    TOTN = [13.2,10.5,7.6,6.9]  # TOTN表示土壤无机态氮含量
    CLAY = [0.33,0.33,0.33,0.33]   #土壤黏粒含量
    SOILPROP = {'NLAYR': NLAYR, 'DLAYR': DLAYR, 'DS': DS, 'DUL': DUL, 'SAT': SAT, 'LL': LL, 'BD': BD,
                'PH': PH, 'SOILC': SOILC, 'FOM': FOM,'FON': FON, 'TOTN': TOTN,'CLAY':CLAY}


    straw_N_content = 16/1000  # (16 g/kg = 16/1000 g/g)  紫云英秸秆（含氮 27.5g/kg）、标准秸秆（C︰N 为 25︰1 的秸秆，含氮 16g/kg）、水稻秸秆（含氮 5g/kg）
    straw_amonut = 3000*1000/10000/10000 #(3000 kg/ha = 3000*1000/10000/10000 g/cm2)
    straw = {'straw_N_content':straw_N_content,'straw_amount':straw_amonut}


    # Flood = True    # 是否淹水
    # Flood = False    # 是否淹水
    # FLDhight = 0  #水位高度

    sum_Pinf = [2.95,2.95,2.95,2.95]  ##from Soil_Pinf
    FLOW = sum_Pinf


    SNO3_0 = [9.8, 7.3, 5.3, 4.10]   #单位为 mg [N]/kg 土壤 = g/Mg
    # SNH4_0 = [3.4, 3.2, 2.5, 2.2]   # Nfixed <0  #单位为 mg [N]/kg 土壤
    SNH4_0 = [2.2, 2.2, 1.5, 1.2]   #单位为 mg [N]/kg 土壤
    SN_0 = [SNO3_0[L]+SNH4_0[L] for L in range(NLAYR)]    #单位为 mg [N]/kg 土壤
    SW = [0.28,0.29,0.30,0.30]

    # SW = [0.49, 0.53, 0.3, 0.2]  #各层土壤含水率
    CNI = [1,1,1,1]  # CNI(L)为第 L 土层前 1 天的相对硝化潜力
    Nd = 0  #有机质矿化标准天数Nd

    # Nfertilizer = [0.2,0,0,0]
    Nfertilizer = {'kind':'SNH4','amount':200,'depth':3,'date':'20230315'}  ## 分别表示施肥种类，施肥量,施肥深度和施肥日期，施氮量的单位为kg/ha，如200kg N/ha

    # 秸秆分解
    doy = 1
    FW2 = [1]  #水分效应因子
    Nstrawm = [0] #氮素累积净释放
    # NCstraw = 16 #(g/kg)  紫云英秸秆（含氮 27.5g/kg）、标准秸秆（C︰N 为 25︰1 的秸秆，含氮 16g/kg）、水稻秸秆（含氮 5g/kg）
    # STRAW = 3000 #(kg/ha)
    straw_N_content = 16/1000  # (16 g/kg = 16/1000 g/g)  紫云英秸秆（含氮 27.5g/kg）、标准秸秆（C︰N 为 25︰1 的秸秆，含氮 16g/kg）、水稻秸秆（含氮 5g/kg）
    straw_amonut = 3000*1000/10000/10000 #(3000 kg/ha = 3000*1000/10000/10000 g/cm2)
    straw = {'straw_N_content':straw_N_content,'straw_amount':straw_amonut}

    # 植株
    DM = 0.225 # (15 t/ha = 15*1000 kg/ha)
    # DM = 225 # (0.225 t/ha = 225 kg/ha)  播种量
    # Naccu = 21.67 # (g/kg)
    Naccu = 225*0.02  # (kg/ha)  ##植株的含氮量
    aerfa_Nc = 3.53
    beta_Nc = -0.28
    aerfa_Nmax = 3.64
    beta_Nmax = -0.25
    aerfa_Nmin = 1.96
    beta_Nmin = -0.33

    # 叶片
    DM_LV = 0.225/4  # (t/ha)
    # DM_LV = 225/4  # (kg/ha)
    # Naccu_LV = 20 # (g/kg)15
    Naccu_LV = 225*0.02/4 # (kg/ha) 叶片的含氮量
    aerfa_LV_Nc = 3.76
    beta_LV_Nc = -0.22
    aerfa_LV_Nmax = 3.93
    beta_LV_Nmax = -0.20
    aerfa_LV_Nmin = 2.22
    beta_LV_Nmin = -0.24

    # 穗部  # N_curve 采用叶片的
    DM_SO = 0.001  # (t/ha)
    # DM_SO = 225/10  # (kg/ha)  #刚播种时，假设穗部没有形成
    # Naccu_SO = 25 # (g/kg)15
    Naccu_SO = 1*0.02    # (kg/ha) 穗部的含氮量
    aerfa_SO_Nc = 3.76
    beta_SO_Nc = -0.22
    aerfa_SO_Nmax = 3.93
    beta_SO_Nmax = -0.20
    aerfa_SO_Nmin = 2.22
    beta_SO_Nmin = -0.24

    # 茎部
    DM_ST = 0.225/2  # (t/ha)
    # DM_ST = 225/2  # (kg/ha)
    # Naccu_ST = 15 # (g/kg)15
    Naccu_ST = 225/2*0.02  # (kg/ha) 茎部的含氮量
    aerfa_ST_Nc = 3.76
    beta_ST_Nc = -0.22
    aerfa_ST_Nmax = 3.93
    beta_ST_Nmax = -0.20
    aerfa_ST_Nmin = 2.22
    beta_ST_Nmin = -0.24

    # 根部 # N_curve 采用叶片的
    DM_RT = 0.225/4  # (t/ha)
    # DM_RT = 225/4  # (kg/ha)
    # Naccu_RT = 25 # (g/kg)15
    Naccu_RT = 225/4*0.02   # (kg/ha) 根部的含氮量
    aerfa_RT_Nc = 3.76
    beta_RT_Nc = -0.22
    aerfa_RT_Nmax = 3.93
    beta_RT_Nmax = -0.20
    aerfa_RT_Nmin = 2.22
    beta_RT_Nmin = -0.24

    N_organ = {'DM': DM, 'Naccu': Naccu, 'aerfa_Nc': aerfa_Nc, 'beta_Nc': beta_Nc, 'aerfa_Nmax': aerfa_Nmax, 'beta_Nmax': beta_Nmax, 'aerfa_Nmin': aerfa_Nmin, 'beta_Nmin': beta_Nmin,
               'DM_LV': DM_LV, 'Naccu_LV': Naccu_LV, 'aerfa_LV_Nc': aerfa_LV_Nc, 'beta_LV_Nc': beta_LV_Nc, 'aerfa_LV_Nmax': aerfa_LV_Nmax, 'beta_LV_Nmax': beta_LV_Nmax, 'aerfa_LV_Nmin': aerfa_LV_Nmin, 'beta_LV_Nmin': beta_LV_Nmin,
               'DM_SO': DM_SO, 'Naccu_SO': Naccu_SO, 'aerfa_SO_Nc': aerfa_SO_Nc, 'beta_SO_Nc': beta_SO_Nc, 'aerfa_SO_Nmax': aerfa_SO_Nmax, 'beta_RO_Nmax': beta_SO_Nmax, 'aerfa_RO_Nmin': aerfa_SO_Nmin, 'beta_SO_Nmin': beta_SO_Nmin,
               'DM_ST': DM_ST, 'Naccu_ST': Naccu_ST, 'aerfa_ST_Nc': aerfa_ST_Nc, 'beta_ST_Nc': beta_ST_Nc, 'aerfa_ST_Nmax': aerfa_ST_Nmax, 'beta_ST_Nmax': beta_ST_Nmax, 'aerfa_ST_Nmin': aerfa_ST_Nmin, 'beta_ST_Nmin': beta_ST_Nmin,
               'DM_RT': DM_RT, 'Naccu_RT': Naccu_RT, 'aerfa_RT_Nc': aerfa_RT_Nc, 'beta_RT_Nc': beta_RT_Nc, 'aerfa_RT_Nmax': aerfa_RT_Nmax, 'beta_RT_Nmax': beta_RT_Nmax, 'aerfa_RT_Nmin': aerfa_RT_Nmin, 'beta_RT_Nmin': beta_RT_Nmin,
               }

    # PDT = 10
    PDT = 15

    ####需要模拟全氮，硝态氮，和铵态氮三类

    ccc = Soil_layer_daily_N(WEATHER,SOILPROP,PDT,doy,SW,FLOW,straw,Nfertilizer,SNH4_0,SNO3_0,CNI,Nstrawm,FW2,Nd,N_organ,FLDhight = 0,Flood = False)
    print(ccc)

