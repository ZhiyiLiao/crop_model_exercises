import numpy as np


def groundwater(
        NLAYR: int,
        DLAYR: "ndarray",
        SOILPROP,
        z_gw: int,
        water_table_presence: int,
        Init_water: "ndarray",
        Init_water_Adj: "ndarray"):
    '''
    :param Init_water_Adj: 由于地下水影响给土层产生影响的水分
    :param Init_water: 土壤初始含水量，也是下一天的输入条件(narray)
    :param SOILPROP: 土壤文件，DUL/SAT/LL/CN分别表示田间持水量，饱和含水量，凋萎点含水量，土壤某方程中的系数。
    :param DLAYR: 土壤层数，为土壤文件参数，可从SOILPROP字典中获取，单位为层 5
    :param NLAYR: 各土层厚度，为土壤文件参数，单位为 cm []
    :param z_gw: 地下水位深度  cm
    :param water_table_presence: 如果存在地下水位 （0，1）
    :return: 经过地下水位调整后的各层的含水量
    '''
    if water_table_presence == 1:  # 该点是否存在地下水位，如果存在为1，不存在为0

        SAT = SOILPROP['SAT']
        DUL = SOILPROP['DUL']
        LL = SOILPROP['LL']
        NLAYR = SOILPROP['NLAYR']  # 土壤层数 4
        DLAYR = SOILPROP['DLAYR']  # 各土层厚度 []
        CN = SOILPROP['CN']

        zMid_1 = np.cumsum(DLAYR)
        zMid_2 = [item/2 for item in DLAYR]
        zMid = np.subtract(zMid_1, zMid_2)
        print(zMid)

        if z_gw >= 0: # 存在地下水位
            if len(zMid[zMid >= z_gw]) == 0:
                Judge = False
            else:
                Judge = True

        if Judge == True:
            idx = np.argwhere(zMid >= z_gw).flatten()[0]
            for ii in range(idx, NLAYR):
                Init_water[ii] = SAT[ii]

        comp_i = NLAYR - 1  # 3
        Init_water_Adj = np.zeros(comp_i + 1)
        # print(comp_i)
        while comp_i >= 0:
            if DUL[comp_i] <= 0.1:
                Xmax = 1
            else:
                if DUL[comp_i] >= 0.3:
                    Xmax = 2
                else:
                    pF = 2 + 0.3 * (DUL[comp_i] - 0.1) / 0.2
                    Xmax = (np.exp(pF * np.log(10))) / 100

            if (z_gw < 0) or ((z_gw - zMid[comp_i]) >= Xmax):
                for ii in range(comp_i + 1):

                    Init_water_Adj[ii] = DUL[ii]

                comp_i = -1
            else:
                if DUL[comp_i] >= SAT[comp_i]:
                    Init_water_Adj[comp_i] = DUL[comp_i]
                else:
                    if zMid[comp_i] >= z_gw:
                        Init_water_Adj[comp_i] = SAT[comp_i]
                    else:
                        dV = SAT[comp_i] - DUL[comp_i]
                        dFC = (dV / (Xmax * Xmax)) * ((zMid[comp_i] - (z_gw - Xmax)) ** 2)
                        Init_water_Adj[comp_i] = SAT[comp_i] + dFC

                comp_i = comp_i - 1
            # print(Init_new_water)

    return Init_water_Adj


if __name__ == '__main__':
    NLAYR = 4
    DLAYR = [10, 10, 10, 10]  # depth of each layer of soil(cm)  每层土壤的深度
    DS = [10, 20, 30, 40]  # Cumulative depth in soil layer L (cm)  L土层累积深度
    DUL = [0.52, 0.53, 0.55, 0.56]
    # DUL1 = 0.096  # DUL means field water capacity,the same as SWFC.
    # Ksw1 = 21  #Its unit is cm/h, Ksw means Soil Saturated Hydraulic Conductivity. the same as KSAT.
    SAT = [0.63, 0.59, 0.58, 0.57]
    LL = [0.28, 0.29, 0.30, 0.30]
    # LL1 = 0.025
    BD = [1.31, 1.27, 1.27, 1.30]  # soil bulk density(cm3/cm3), a soil physical parameter
    CN = 75  ### 具体见肖浏俊师兄的PPT，Williams-SCS curve number (CN)????????????????????????????????????????
    SOILPROP = {'NLAYR': NLAYR, 'DLAYR': DLAYR, 'DS': DS, 'DUL': DUL, 'SAT': SAT, 'LL': LL, 'BD': BD, 'CN': CN}
    z_gw = 25 # cm
    water_table_presence = 1
    Init_water = [0.4, 0.4, 0.4, 0.4]
    Init_water_Adj = [0, 0, 0, 0]
    a = groundwater(NLAYR, DLAYR, SOILPROP, z_gw, water_table_presence, Init_water, Init_water_Adj)
    print(a)
    # zMid:[ 5. 15. 25. 35.]
    # [0.52 0.53 0.58 0.57]

