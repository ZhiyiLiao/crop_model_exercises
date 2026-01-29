import numpy as np


def Dragin(SOILPROP, th_init, Init_water_Adj):
    '''
    :param SOILPROP: 土壤文件，DUL/SAT/LL/CN分别表示田间持水量，饱和含水量，凋萎点含水量，土壤某方程中的系数。
    :param th_init: 初始含水量
    :param Init_water_Adj: 根据地下水调整后的含水量
    :return:
            thnew更新后的土层含水量、 DeepPerc总的深层渗漏、 FluxOut每个土层流出的水量
    '''
    SAT = SOILPROP['SAT']
    DUL = SOILPROP['DUL']
    LL = SOILPROP['LL']
    NLAYR = SOILPROP['NLAYR']  # 土壤层数 4
    DLAYR = SOILPROP['DLAYR']  # 各土层厚度 []
    CN = SOILPROP['CN']

    # 计算每一层的饱和导水率 (mm/day) 饱和导水率
    Ksat = []
    for ii in range(len(SAT)):
        lmbda = 1 / ((np.log(1500) - np.log(33)) / (np.log(DUL[ii]) - np.log(LL[ii])))
        K1 = (1930 * (SAT[ii] - DUL[ii]) ** (3 - lmbda)) * 24
        Ksat.append(K1)

    # print(Ksat)
    tau = []
    for jj in range(NLAYR):
        init_tau = round(0.0866 * (Ksat[jj] ** 0.35), 2)
        if init_tau > 1:
            init_tau = 1
        elif init_tau < 0:
            init_tau = 0
        tau.append(init_tau)

    dzsum = np.cumsum(DLAYR).round(2)  # 每层底部的深度

    thnew = np.zeros(NLAYR)
    FluxOut = np.zeros(NLAYR)

    # 初始化时间计数器和阶段 #
    drainsum = 0

    for ii in range(NLAYR):
        # Specify layer for compartment
        cth_fc = DUL[ii]
        cth_s = SAT[ii]
        ctau = tau[ii]
        cdz = DLAYR[ii]
        cdzsum = dzsum[ii]
        cKsat = Ksat[ii]

        # Calculate drainage ability of compartment ii  计算室ii的排水能力
        if th_init[ii] <= Init_water_Adj[ii]:
            dthdt = 0

        elif th_init[ii] >= cth_s:
            dthdt = ctau * (cth_s - cth_fc)

            if (th_init[ii] - dthdt) < Init_water_Adj[ii]:
                dthdt = th_init[ii] - Init_water_Adj[ii]

        else:
            dthdt = (
                    ctau
                    * (cth_s - cth_fc)
                    * ((np.exp(th_init[ii] - cth_fc) - 1) / (np.exp(cth_s - cth_fc) - 1))
            )

            if (th_init[ii] - dthdt) < Init_water_Adj[ii]:
                dthdt = th_init[ii] - Init_water_Adj[ii]

        # Drainage from compartment ii (mm)
        draincomp = dthdt * cdz * 10

        # Check drainage ability of compartment ii against cumulative drainage
        # from compartments above  对照以上土层的累积排水，检查隔室ii的排水能力
        excess = 0
        prethick = cdzsum - cdz
        drainmax = dthdt * 10 * prethick
        if drainsum <= drainmax:
            drainability = True
        else:
            drainability = False

        # Drain compartment ii
        if drainability == True:
            # No storage needed. Update water content in compartment ii
            thnew[ii] = th_init[ii] - dthdt

            # Update cumulative drainage (mm)
            drainsum = drainsum + draincomp

            # Restrict cumulative drainage to saturated hydraulic
            # conductivity and adjust excess drainage flow  限制累积排水至饱和水力导电性，并调节过量排水流量
            if drainsum > cKsat:
                excess = excess + drainsum - cKsat
                drainsum = cKsat

        elif drainability == False:
            # Storage is needed
            dthdt = drainsum / (10 * prethick)

            # Calculate value of theta (thX) needed to provide a
            # drainage ability equal to cumulative drainage  计算提供等于累积排水能力所需的theta (thX)值
            if dthdt <= 0:
                thX = Init_water_Adj[ii]
            elif ctau > 0:
                A = 1 + (
                        (dthdt * (np.exp(cth_s - cth_fc) - 1)) / (ctau * (cth_s - cth_fc))
                )
                thX = cth_fc + np.log(A)
                if thX < Init_water_Adj[ii]:
                    thX = Init_water_Adj[ii]

            else:
                thX = cth_s + 0.01

            # Check thX against hydraulic properties of current soil layer  根据当前土层的水力特性检查thX
            if thX <= cth_s:
                # Increase compartment ii water content with cumulative
                # drainage
                thnew[ii] = th_init[ii] + (drainsum / (10 * cdz))
                # Check updated water content against thX
                if thnew[ii] > thX:
                    # Cumulative drainage is the drainage difference
                    # between theta_x and new theta plus drainage ability
                    # at theta_x.  累积排水量是ta_x和新之间的排水差加上ta_x处的排水能力
                    drainsum = (thnew[ii] - thX) * 10 * cdz
                    # Calculate drainage ability for thX  计算thX的排水能力
                    if thX <= Init_water_Adj[ii]:
                        dthdt = 0
                    elif thX >= cth_s:
                        dthdt = ctau * (cth_s - cth_fc)
                        if (thX - dthdt) < Init_water_Adj[ii]:
                            dthdt = thX - Init_water_Adj[ii]

                    else:
                        dthdt = (
                                ctau
                                * (cth_s - cth_fc)
                                * (
                                        (np.exp(thX - cth_fc) - 1)
                                        / (np.exp(cth_s - cth_fc) - 1)
                                )
                        )

                        if (thX - dthdt) < Init_water_Adj[ii]:
                            dthdt = thX - Init_water_Adj[ii]

                    # Update drainage total
                    drainsum = drainsum + (dthdt * 10 * cdz)
                    # Restrict cumulative drainage to saturated hydraulic
                    # conductivity and adjust excess drainage flow （限制累积排水至饱和水力导电性，并调节过量排水流量）
                    if drainsum > cKsat:
                        excess = excess + drainsum - cKsat
                        drainsum = cKsat

                    # Update water content
                    thnew[ii] = thX - dthdt

                elif thnew[ii] > Init_water_Adj[ii]:
                    # Calculate drainage ability for updated water content
                    if thnew[ii] <= Init_water_Adj[ii]:
                        dthdt = 0
                    elif thnew[ii] >= cth_s:
                        dthdt = ctau * (cth_s - cth_fc)
                        if (thnew[ii] - dthdt) < Init_water_Adj[ii]:
                            dthdt = thnew[ii] - Init_water_Adj[ii]

                    else:
                        dthdt = (
                                ctau
                                * (cth_s - cth_fc)
                                * (
                                        (np.exp(thnew[ii] - cth_fc) - 1)
                                        / (np.exp(cth_s - cth_fc) - 1)
                                )
                        )
                        if (thnew[ii] - dthdt) < Init_water_Adj[ii]:
                            dthdt = thnew[ii] - Init_water_Adj[ii]

                    # Update water content in compartment ii
                    thnew[ii] = thnew[ii] - dthdt
                    # Update cumulative drainage
                    drainsum = dthdt * 10 * cdz
                    # Restrict cumulative drainage to saturated hydraulic
                    # conductivity and adjust excess drainage flow
                    if drainsum > cKsat:
                        excess = excess + drainsum - cKsat
                        drainsum = cKsat

                else:
                    # Drainage and cumulative drainage are zero as water
                    # content has not risen above field capacity in
                    # compartment ii.
                    drainsum = 0

            elif thX > cth_s:
                # Increase water content in compartment ii with cumulative
                # drainage from above
                thnew[ii] = th_init[ii] + (drainsum / (10 * cdz))
                # Check new water content against hydraulic properties of soil
                # layer
                if thnew[ii] <= cth_s:
                    if thnew[ii] > Init_water_Adj[ii]:
                        # Calculate new drainage ability
                        if thnew[ii] <= Init_water_Adj[ii]:
                            dthdt = 0
                        elif thnew[ii] >= cth_s:
                            dthdt = ctau * (cth_s - cth_fc)
                            if (thnew[ii] - dthdt) < Init_water_Adj[ii]:
                                dthdt = thnew[ii] - Init_water_Adj[ii]

                        else:
                            dthdt = (
                                    ctau
                                    * (cth_s - cth_fc)
                                    * (
                                            (np.exp(thnew[ii] - cth_fc) - 1)
                                            / (np.exp(cth_s - cth_fc) - 1)
                                    )
                            )
                            if (thnew[ii] - dthdt) < Init_water_Adj[ii]:
                                dthdt = thnew[ii] - Init_water_Adj[ii]

                        # Update water content in compartment ii
                        thnew[ii] = thnew[ii] - dthdt
                        # Update cumulative drainage
                        drainsum = dthdt * 10 * cdz
                        # Restrict cumulative drainage to saturated hydraulic
                        # conductivity and adjust excess drainage flow
                        if drainsum > cKsat:
                            excess = excess + drainsum - cKsat
                            drainsum = cKsat

                    else:
                        drainsum = 0

                elif thnew[ii] > cth_s:
                    # Calculate excess drainage above saturation
                    excess = (thnew[ii] - cth_s) * 10 * cdz
                    # Calculate drainage ability for updated water content
                    if thnew[ii] <= Init_water_Adj[ii]:
                        dthdt = 0
                    elif thnew[ii] >= cth_s:
                        dthdt = ctau * (cth_s - cth_fc)
                        if (thnew[ii] - dthdt) < Init_water_Adj[ii]:
                            dthdt = thnew[ii] - Init_water_Adj[ii]

                    else:
                        dthdt = (
                                ctau
                                * (cth_s - cth_fc)
                                * (
                                        (np.exp(thnew[ii] - cth_fc) - 1)
                                        / (np.exp(cth_s - cth_fc) - 1)
                                )
                        )
                        if (thnew[ii] - dthdt) < Init_water_Adj[ii]:
                            dthdt = thnew[ii] - Init_water_Adj[ii]

                    # Update water content in compartment ii
                    thnew[ii] = cth_s - dthdt

                    # Update drainage from compartment ii
                    draincomp = dthdt * 10 * cdz
                    # Update maximum drainage
                    drainmax = dthdt * 10 * prethick

                    # Update excess drainage
                    if drainmax > excess:
                        drainmax = excess

                    excess = excess - drainmax
                    # Update drainsum and restrict to saturated hydraulic
                    # conductivity of soil layer
                    drainsum = draincomp + drainmax
                    if drainsum > cKsat:
                        excess = excess + drainsum - cKsat
                        drainsum = cKsat

        # Store output flux from compartment ii
        # print(drainsum)
        # drainsum = max(0, drainsum)
        FluxOut[ii] = drainsum

        # Redistribute excess in compartment above
        if excess > 0:
            precomp = ii + 1
            while (excess > 0) and (precomp != 0):
                # Update compartment counter
                precomp = precomp - 1
                # Update layer counter
                # precompdf = Soil.Profile.Comp[precomp]

                # Update flux from compartment
                if precomp < ii:
                    FluxOut[precomp] = FluxOut[precomp] - excess

                # Increase water content to store excess
                thnew[precomp] = thnew[precomp] + (excess / (10 * DLAYR[precomp]))

                # Limit water content to saturation and adjust excess counter
                if thnew[precomp] > SAT[precomp]:
                    excess = (
                            (thnew[precomp] - SAT[precomp]) * 10 * DLAYR[precomp]
                    )
                    thnew[precomp] = SAT[precomp]
                else:
                    excess = 0

        ## Update conditions and outputs ##
        # Total deep percolation (mm)
    DeepPerc = drainsum
    DeepPerc = max(0, DeepPerc)
    # Water contents
    # NewCond.th = thnew

    return thnew, DeepPerc, FluxOut


if __name__ == '__main__':
    # import drainage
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
    Soil_fshape_cr = 16.0  # 多的变量，用于控制毛细管上升水量的比例
    FluxOut = [0.04, 0.03, 0.02, 0.01]
    a = Dragin(SOILPROP, Init_water, Init_water_Adj)
    print(a)

