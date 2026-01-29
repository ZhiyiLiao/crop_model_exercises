###  Y/M/D 2023/11/30_Mia_lzy
###  This function is to calculate the inorganic N of nitrification and denitrification.

def N_curve(aerfa,beta,DM):
    '''

    :param aerfa: coefficient aerfa
    :param beta: coefficient beta
    :param DM: 干物质量，单位为t/ha
    :return:
        Nc, 临界氮浓度（%DM，干物质中的氮浓度）
    '''
    Nc = aerfa * DM **beta
    return Nc

def N_uptake(N_organ,SNH4_0,SNO3_0,PDT):
    '''

    :param N_organ: 字典，各个器官的临界氮浓度曲线总的参数和干物质
    :param SNH4_0: 前一过程各层的铵态氮含量，单位为 mg NH4/kg 土壤
    :param SNO3_0: 前一过程各层的硝态氮含量，单位为 mg NO3/kg 土壤
    :param PDT: Physiological Development Time, 生理发育时间，单位为d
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

    DM = N_organ['DM']
    aerfa_Nc = N_organ['aerfa_Nc']
    beta_Nc = N_organ['beta_Nc']
    Naccu = N_organ['Naccu']
    aerfa_Nmax = N_organ['aerfa_Nmax']
    beta_Nmax = N_organ['beta_Nmax']

    DM_LV = N_organ['DM_LV']
    aerfa_LV_Nc = N_organ['aerfa_LV_Nc']
    beta_LV_Nc = N_organ['beta_LV_Nc']
    aerfa_LV_Nmax = N_organ['aerfa_LV_Nmax']
    beta_LV_Nmax = N_organ['beta_LV_Nmax']
    aerfa_LV_Nmin = N_organ['aerfa_LV_Nmin']
    beta_LV_Nmin = N_organ['beta_LV_Nmin']
    Naccu_LV = N_organ['Naccu_LV']

    DM_SO = N_organ['DM_SO']
    aerfa_SO_Nc = N_organ['aerfa_SO_Nc']
    beta_SO_Nc = N_organ['beta_SO_Nc']
    Naccu_SO = N_organ['Naccu_SO']

    DM_ST = N_organ['DM_ST']
    aerfa_ST_Nc = N_organ['aerfa_ST_Nc']
    beta_ST_Nc = N_organ['beta_ST_Nc']
    aerfa_ST_Nmax = N_organ['aerfa_ST_Nmax']
    beta_ST_Nmax = N_organ['beta_ST_Nmax']
    aerfa_ST_Nmin = N_organ['aerfa_ST_Nmin']
    beta_ST_Nmin = N_organ['beta_ST_Nmin']
    Naccu_ST = N_organ['Naccu_ST']

    DM_RT = N_organ['DM_RT']
    aerfa_RT_Nc = N_organ['aerfa_RT_Nc']
    beta_RT_Nc = N_organ['beta_RT_Nc']
    aerfa_RT_Nmax = N_organ['aerfa_RT_Nmax']
    beta_RT_Nmax = N_organ['beta_RT_Nmax']
    aerfa_RT_Nmin = N_organ['aerfa_RT_Nmin']
    beta_RT_Nmin = N_organ['beta_RT_Nmin']
    Naccu_RT = N_organ['Naccu_RT']

    Nc = N_curve(aerfa_Nc,beta_Nc,DM)/100  ###Nc直接计算的结果单位为（%），所以需要除以100
    Nmax = N_curve(aerfa_Nmax,beta_Nmax,DM)/100

    Nc_LV = N_curve(aerfa_LV_Nc,beta_LV_Nc,DM_LV)/100
    Nmin_LV = N_curve(aerfa_LV_Nmin,beta_LV_Nmin,DM_LV)/100
    Nmax_LV = N_curve(aerfa_LV_Nmax,beta_LV_Nmax,DM_LV)/100

    Nc_SO = N_curve(aerfa_SO_Nc,beta_SO_Nc,DM_SO)/100
    # Nmin_SO = N_curve(aerfa_SO_Nmin,beta_SO_Nmin,DM_SO)/100

    Nc_ST = N_curve(aerfa_ST_Nc,beta_ST_Nc,DM_ST)/100
    Nmin_ST = N_curve(aerfa_ST_Nmin,beta_ST_Nmin,DM_ST)/100

    Nc_RT = N_curve(aerfa_RT_Nc,beta_RT_Nc,DM_RT)/100
    Nmin_RT = N_curve(aerfa_RT_Nmin,beta_RT_Nmin,DM_RT)/100


    # N uptake   叶片
    # PND = DM*Nc-Naccu
    # MND = DM*Nmax-Naccu
    # PND_LV = DM_LV*Nc_LV-Naccu_LV
    # # MND_LV = DM_LV*Nmax_LV-Naccu_LV
    # PND_SO = DM_SO*Nc_SO-Naccu_SO
    # PND_ST = DM_ST*Nc_ST-Naccu_ST
    # PND_RT = DM_RT*Nc_RT-Naccu_RT


    PND = DM*1000*Nc-Naccu
    MND = DM*1000*Nmax-Naccu
    PND_LV = DM_LV*1000*Nc_LV-Naccu_LV
    # MND_LV = DM_LV*Nmax_LV-Naccu_LV
    PND_SO = DM_SO*1000*Nc_SO-Naccu_SO
    PND_ST = DM_ST*1000*Nc_ST-Naccu_ST
    PND_RT = DM_RT*1000*Nc_RT-Naccu_RT

    SoilSup = sum(SNO3_0)+sum(SNH4_0)
    if SoilSup > MND:
        ANup = MND
        NR = 1
    if SoilSup <= MND:
        ANup = SoilSup
        NR = ANup/PND


    # N allocation
    # 生育期的判断
    # 穗分化之前
    PDT_spike = 14.5  #拔节期开始穗分化
    if PDT <= PDT_spike:
        ANup = PND * NR
        ANup_LV = PND_LV * NR
        ANup_ST = PND_ST * NR
        ANup_RT = PND_RT * NR
        ANup_SO = 0

        ATRANLV = 0  # 叶片无需转运氮
        ATRANST = 0
        ATRANRT = 0
        pass

    # 穗分化之后
    if PDT > PDT_spike:
        if PND_SO <= ANup:
            ATRANLV = 0  #吸收的氮已经满足穗部的需求，叶片无需转运氮
            ATRANST = 0
            ATRANRT = 0
            NR = (ANup-PND_SO)/(PND_LV+PND_ST+PND_RT)
            ANup_LV = PND_LV *NR   #叶片吸收的氮
            ANup_RT = PND_RT *NR   #根部吸收的氮
            ANup_ST = PND_ST *NR   #茎秆吸收的氮
            ANup_SO = PND_SO # 穗部吸收的氮
        if PND_SO > ANup:
            #吸收的氮全部运往穗部，同时从各器官向穗部转运
            ANup_LV = 0  #叶片吸收的未满足穗部的需求，叶片无法吸收氮，只能转运氮
            ANup_ST = 0
            ANup_RT = 0
            PTRANLV = Naccu_LV - DM_LV * Nmin_LV  # ????Naccu
            PTRANST = Naccu_ST - DM_ST * Nmin_ST  # ????Naccu
            PTRANRT = Naccu_RT - DM_RT * Nmin_RT  # ????Naccu
            if PTRANLV < 0:
                PTRANRT = 0
            if PTRANST < 0:
                PTRANST = 0
            if PTRANRT < 0:
                PTRANRT = 0
            TR = (PND_SO-ANup) / (PTRANLV + PTRANST + PTRANRT)
            ATRANLV = PTRANLV*TR  #叶片实际吸收的氮
            ATRANST = PTRANST*TR  #茎秆实际吸收的氮
            ATRANRT = PTRANRT*TR  #根部实际吸收的氮


    # N factor
    LNCL = Nmin_LV
    # ANCL = Naccu_LV + ANup_LV - ATRANLV   #????叶片实际氮含量
    ANCL = (Naccu_LV + ANup_LV - ATRANLV)/(DM_LV*1000)   #????????叶片实际氮含量
    MNCL = Nc_LV ###???????
    FN = (ANCL-LNCL)/(MNCL-LNCL)  #叶片自由氮含量  FN:[0,1]
    FN1 = FN**2
    FN2 = FN**2
    FN4 = FN**2
    FN3 = FN


    # SNO3 = [SNO3[L] - DNRATE[L] for L in range(len(SNO3))]
    # 初始土壤各层氮素
    SN_0 = [SNH4_0[L] + SNO3_0[L] for L in range(len(SNH4_0))]
    ANup_array = []
    SN_t = []

    # 土壤各层氮素按原始比例变化,假设作物按比例吸收硝态氮和铵态氮
    for L in range(len(SNH4_0)):
        ANup_array.append(SN_0[L] / sum(SN_0) * ANup)
        SN_t.append(max(0,SN_0[L]-ANup_array[L]))
        SNH4_t[L] = max(0,SN_t[L]*SNH4_0[L]/(SNH4_0[L]+SNO3_0[L]))
        SNO3_t[L] = max(0,SN_t[L]*SNO3_0[L]/(SNH4_0[L]+SNO3_0[L]))

    return FN1,FN2,FN4,FN3,ANup,ANup_array,NR,SNH4_t,SNO3_t,SN_t



if __name__ == '__main__':

    # # 植株干物重
    # DM = 4 # (t/ha)
    # # 植株氮含量
    # Nc = 3.53 * DM**(-0.28)
    # Nmax = 3.64 * DM**(-0.25)
    # Nmin = 1.96 * DM**(-0.30)

    # # 叶片干物重
    # DM_LV = 4  # (t/ha)
    # # 叶片氮含量
    # Nc_LV = 3.76 * DM_LV ** (-0.22)
    # Nmax_LV = 3.93 * DM_LV ** (-0.20)
    # Nmin_LV = 2.22 * DM_LV ** (-0.24)
    # PNDLV = Nc_LV
    # # PTRANLV = Nmin
    # SoilSup = 1.3 #(g/kg)
    # Naccu_LV = 20 # (g/kg)
    #
    # # 穗部干物重
    # DM_SO = 1
    # Nc_SO = 3.76 * DM_SO ** (-0.22)
    # Nmin_SO = 2.22 * DM_SO ** (-0.24)
    # PNDSO = Nc_SO
    # # PTRANSO = Nmin_SO
    # Naccu_SO = 25
    #
    # # 根部干物重
    # DM_RT = 5  # (t/ha)
    # Nc_RT = 3.76 * DM_RT ** (-0.22)
    # Nmin_RT = 2.22 * DM_RT ** (-0.24)
    # PNDRT = Nc_RT
    # # PTRANRT = Nmin_RT
    # Naccu_RT = 25
    #
    # # 茎部干物重
    # DM_ST = 1
    # Nc_ST = 3.76 * DM_ST ** (-0.22)
    # Nmin_ST = 2.22 * DM_ST ** (-0.24)
    # PNDST = Nc_ST
    # # PTRANST = Nmin_ST
    # Naccu_ST = 15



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
    # SoilSup = 1.3 #(mg/kg)  #土壤的供氮量

    SNO3_0 = [9.8,7.3,5.3,4.1]
    SNH4_0 = [3.4,3.2,2.5,2.2]

    # PDT = 10
    PDT = 15
    aaa = N_uptake(N_organ, SNH4_0, SNO3_0,PDT)
    #### FN 的值不对，叶片含氮率和叶片含氮量不同，记得注意单位换算！！！
    print(aaa)
