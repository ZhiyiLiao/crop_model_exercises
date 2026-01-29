import numpy as np


def capillary_rise(
    SOILPROP,
    Soil_fshape_cr: float,
    Init_water: "ndarray",
    Init_water_Adj: "ndarray",
    FluxOut: "ndarray",
    z_gw: int,
    water_table_presence: bool,
    ):
    '''
    :param z_gw: 地下水位高度 cm
    :param SOILPROP: 土壤文件，DUL/SAT/LL/CN分别表示田间持水量，饱和含水量，凋萎点含水量，土壤某方程中的系数。
    :param Soil_fshape_cr: 毛细管上升形状系数
    :param Init_water: 土层含水量
    :param FluxOut: 从每层流出量
    :param water_table_presence:  是否存在地下水（0，1）
    :return: 地下水位对毛细管的补给量
    '''

    SAT = SOILPROP['SAT']  # 饱和含水量
    DUL = SOILPROP['DUL']  # 田间持水量
    LL = SOILPROP['LL']  # 凋萎含水量
    NLAYR = SOILPROP['NLAYR']  # 土壤层数 4
    DLAYR = SOILPROP['DLAYR']  # 各土层厚度 []

    zMid_1 = np.cumsum(DLAYR)
    zMid_2 = [item / 2 for item in DLAYR]
    zMid = np.subtract(zMid_1, zMid_2)

    # 计算每一层的饱和导水率 (mm/day) 饱和导水率
    Ksat = []
    for ii in range(len(SAT)):
        lmbda = 1 / ((np.log(1500) - np.log(33)) / (np.log(DUL[ii]) - np.log(LL[ii])))
        K1 = (1930 * (SAT[ii] - DUL[ii]) ** (3 - lmbda)) * 24
        Ksat.append(K1)
    # print(Ksat)

    # 模块输入系数总体上bCR、aCR,需要的系数
    bCR = np.zeros(NLAYR)
    aCR = np.zeros(NLAYR)
    for jj in range(0, NLAYR):
        if (
                (LL[jj] >= 0.04)
                and (LL[jj] <= 0.15)
                and (DUL[jj] >= 0.09)
                and (DUL[jj] <= 0.28)
                and (SAT[jj] >= 0.32)
                and (SAT[jj] <= 0.51)
        ):
            # Sandy soil class
            if (Ksat[jj] >= 200) and (Ksat[jj] <= 2000):
                aCR[jj] = -0.3112 - (Ksat[jj] * (1e-5))
                bCR[jj] = -1.4936 + (0.2416 * np.log(Ksat[jj]))
            elif Ksat[jj] < 200:
                aCR[jj] = -0.3112 - (200 * (1e-5))
                bCR[jj] = -1.4936 + (0.2416 * np.log(200))
            elif Ksat[jj] > 2000:
                aCR[jj] = -0.3112 - (2000 * (1e-5))
                bCR[jj] = -1.4936 + (0.2416 * np.log(2000))

        elif (
                (LL[jj] >= 0.06)
                and (LL[jj] <= 0.20)
                and (DUL[jj] >= 0.23)
                and (DUL[jj] <= 0.42)
                and (SAT[jj] >= 0.42)
                and (SAT[jj] <= 0.55)
        ):
            # Loamy soil class
            if (Ksat[jj] >= 100) and (Ksat[jj] <= 750):
                aCR[jj] = -0.4986 + (9 * (1e-5) * Ksat[jj])
                bCR[jj] = -2.132 + (0.4778 * np.log(Ksat[jj]))
            elif Ksat[jj] < 100:
                aCR[jj] = -0.4986 + (9 * (1e-5) * 100)
                bCR[jj] = -2.132 + (0.4778 * np.log(100))
            elif Ksat[jj] > 750:
                aCR[jj] = -0.4986 + (9 * (1e-5) * 750)
                bCR[jj] = -2.132 + (0.4778 * np.log(750))

        elif (
                (LL[jj] >= 0.16)
                and (LL[jj] <= 0.34)
                and (DUL[jj] >= 0.25)
                and (DUL[jj] <= 0.45)
                and (SAT[jj] >= 0.40)
                and (SAT[jj] <= 0.53)
        ):
            # Sandy clayey soil class
            if (Ksat[jj] >= 5) and (Ksat[jj] <= 150):
                aCR[jj] = -0.5677 - (4 * (1e-5) * Ksat[jj])
                bCR[jj] = -3.7189 + (0.5922 * np.log(Ksat[jj]))
            elif Ksat[jj] < 5:
                aCR[jj] = -0.5677 - (4 * (1e-5) * 5)
                bCR[jj] = -3.7189 + (0.5922 * np.log(5))
            elif Ksat[jj] > 150:
                aCR[jj] = -0.5677 - (4 * (1e-5) * 150)
                bCR[jj] = -3.7189 + (0.5922 * np.log(150))

        elif (
                (LL[jj] >= 0.20)
                and (LL[jj] <= 0.42)
                and (DUL[jj] >= 0.40)
                and (DUL[jj] <= 0.58)
                and (SAT[jj] >= 0.49)
                and (SAT[jj] <= 0.58)
        ):

            # Silty clayey soil class
            if (Ksat[jj] >= 1) and (Ksat[jj] <= 150):
                print(aCR)
                aCR[jj] = -0.6366 + (8 * (1e-4) * Ksat[jj])
                bCR[jj] = -1.9165 + (0.7063 * np.log(Ksat[jj]))
            elif Ksat[jj] < 1:
                aCR[jj] = -0.6366 + (8 * (1e-4) * 1)
                bCR[jj] = -1.9165 + (0.7063 * np.log(1))
            elif Ksat[jj] > 150:
                aCR[jj] = -0.6366 + (8 * (1e-4) * 150)
                bCR[jj] = -1.9165 + (0.7063 * np.log(150))

        for i in range(len(aCR)):
            aCR[i] = max(aCR[i], 0)
            bCR[i] = max(bCR[i], 0)

    # print(aCR, bCR)

    ## Get groundwater table elevation on current day ##
    z_gw = z_gw

    ## Calculate capillary rise ##
    if water_table_presence == 0:  # No water table present
        # Capillary rise is zero
        CrTot = 0
    elif water_table_presence == 1:  # Water table present
        # Get maximum capillary rise for bottom compartment
        zBot = zMid_1[-1]
        zBotMid = zMid[-1]
        if (Ksat[-1] > 0) and (z_gw > 0) and ((z_gw - zBotMid) < 4):
            if zBotMid >= z_gw:
                MaxCR = 99
            else:
                MaxCR = np.exp((np.log(z_gw - zBotMid) - bCR[-1]) / aCR[-1])
                if MaxCR > 99:
                    MaxCR = 99

        else:
            MaxCR = 0


        compi = NLAYR - 1  # 从土层最底部开始
        WCr = 0  # 毛细管上升计数器
        while (round(MaxCR * 1000) > 0) and (compi > -1) and (round(FluxOut[compi] * 1000) == 0):
            #  向上运动，达到土壤表面，或遇到当天已经发生向下排水渗透的隔室，找到当前土层，计算驱动力
            if (Init_water[compi] >= LL[compi]) and (Soil_fshape_cr > 0):
                Df = 1 - (
                    (
                        (Init_water[compi] - LL[compi])
                        / (Init_water_Adj[compi] - LL[compi])
                    )
                    ** Soil_fshape_cr
                )
                if Df > 1:
                    Df = 1
                elif Df < 0:
                    Df = 0

            else:
                Df = 1

            #  计算相对水力传导系数
            thThr = (LL[compi] + DUL[compi]) / 2
            if Init_water[compi] < thThr:
                if (Init_water[compi] <= LL[compi]) or (thThr <= LL[compi]):
                    Krel = 0
                else:
                    Krel = (Init_water[compi] - LL[compi]) / (thThr - LL[compi])

            else:
                Krel = 1

            #   检查是否有空间储存毛细管上升的水
            dth = round(Init_water_Adj[compi] - Init_water[compi],4)

            # Store water if room is available  如果空间有效的话，存储水量
            if (dth > 0) and ((zBot - DLAYR[compi] / 2) < z_gw):
                dthMax = Krel * Df * MaxCR / (10 * DLAYR[compi])
                if dth >= dthMax:
                    Init_water[compi] = Init_water[compi] + dthMax
                    CRcomp = dthMax * 10 * DLAYR[compi]
                    MaxCR = 0
                else:
                    Init_water[compi] = Init_water_Adj[compi]
                    CRcomp = dth * 10 * DLAYR[compi]
                    MaxCR = (Krel * MaxCR) - CRcomp

                WCr = WCr + CRcomp

            #  更新各层底部高度
            zBot = zBot - DLAYR[compi]
            #  更新隔间和层计数器
            compi = compi - 1
            #   更新毛细管最大上升限制
            if compi > -1:

                zBotMid = zBot - (DLAYR[compi] / 2)
                if (Ksat[compi] > 0) and (z_gw > 0) and ((z_gw - zBotMid) < 4):
                    if zBotMid >= z_gw:
                        LimCR = 99
                    else:
                        LimCR = np.exp((np.log(z_gw - zBotMid) - bCR[compi]) / aCR[compi])
                        if LimCR > 99:
                            LimCR = 99

                else:
                    LimCR = 0

                if MaxCR > LimCR:
                    MaxCR = LimCR

        # Store total depth of capillary rise  毛细管上升总深度
        CrTot = WCr

    # Init_water: 初始含水量
    return Init_water, Init_water_Adj, CrTot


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
    water_table_presence = 1
    Init_water = [0.4, 0.4, 0.4, 0.4]
    Init_water_Adj = [0, 0, 0, 0]
    Soil_fshape_cr = 16.0    # 多的变量，用于控制毛细管上升水量的比例
    FluxOut = [0.04, 0.03, 0.02, 0.01]
    a = capillary_rise(SOILPROP, Soil_fshape_cr, Init_water, Init_water_Adj, FluxOut, z_gw, water_table_presence)
    print(a)
