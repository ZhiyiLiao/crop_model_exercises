import numpy as np


def groundwater_inflow(SOILPROP, Init_water, z_gw, wt_in_soil):
    '''
    :param SOILPROP: 土壤文件，DUL/SAT/LL/CN分别表示田间持水量，饱和含水量，凋萎点含水量，土壤某方程中的系数。
    :param init_water: 初始含水量
    :param z_gw: 地下水深度
    :param wt_in_soil: 土壤中是否含水
    :return: init_water更新后的含水量，GwIn地下水流入耕作层水量
    '''
    SAT = SOILPROP['SAT']
    DUL = SOILPROP['DUL']
    LL = SOILPROP['LL']
    NLAYR = SOILPROP['NLAYR']  # 土壤层数 4
    DLAYR = SOILPROP['DLAYR']  # 各土层厚度 []
    CN = SOILPROP['CN']

    zMid_1 = np.cumsum(DLAYR)
    zMid_2 = [item / 2 for item in DLAYR]
    zMid = np.subtract(zMid_1, zMid_2)

    ## Store initial conditions for updating ##
    GwIn = 0

    ## Perform calculations ##
    if wt_in_soil == True:
        # Water table in soil profile. Calculate horizontal inflow.
        # Get groundwater table elevation on current day  土壤剖面的地下水位。计算水平流入。得到当天的地下水位高度
        z_gw = z_gw

        # Find compartment mid-points
        zMid = zMid
        # For compartments below water table, set to saturation #
        idx = np.argwhere(zMid >= z_gw).flatten()[0]
        for ii in range(idx, NLAYR):
            # Get soil layer
            if Init_water[ii] < SAT[ii]:
                # Update water content
                dth = SAT[ii] - Init_water[ii]
                Init_water[ii] = SAT[ii]
                # Update groundwater inflow
                GwIn = GwIn + (dth * 10 * DLAYR[ii])

    return Init_water, GwIn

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
    z_gw = 25  # cm
    Init_water = [0.4, 0.42, 0.44, 0.45]
    wt_in_soil = 1
    a = groundwater_inflow(SOILPROP, Init_water, z_gw, wt_in_soil)
    print(a)

