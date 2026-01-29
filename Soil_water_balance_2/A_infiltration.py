import numpy as np


def infiltration(
        SOILPROP,
        NewCond_SurfaceStorage,
        Init_water_Adj,
        Init_water,
        Infl,
        z_Bunds,
        FluxOut,
        DeepPerc0,
        Runoff0,
):
    '''
    :param z_Bunds: 是田埂高度（cm）
    :param SOILPROP: 土壤文件，DUL/SAT/LL/CN分别表示田间持水量，饱和含水量，凋萎点含水量，土壤某方程中的系数。
    :param NewCond_SurfaceStorage: 地表滞留含水量
    :param Init_water_Adj: 调正之后的含水量
    :param Init_water: 土壤初始含水量
    :param Infl: 入渗量
    :param FluxOut: 每层流出量
    :param DeepPerc0: 初始深层渗漏
    :param Runoff0: 初始表层径流
    :return: NewCond_th初始含水量、NewCond_SurfaceStorage调整之后的滞留含水量、
        DeepPerc调正之后的深层渗漏、RunoffTot调整之后的表层径流、Infl当天入渗、FluxOut每层流出量调整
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

    tau = []
    for jj in range(NLAYR):
        init_tau = round(0.0866 * (Ksat[jj] ** 0.35), 2)
        if init_tau > 1:
            init_tau = 1
        elif init_tau < 0:
            init_tau = 0
        tau.append(init_tau)

    dzsum = np.cumsum(DLAYR).round(2)  # 每层底部的深度

    InitCond_SurfaceStorage = NewCond_SurfaceStorage * 1
    InitCond_th_fc_Adj = Init_water_Adj * 1
    InitCond_th = Init_water * 1

    thnew = Init_water * 1

    Soil_nComp = NLAYR

    Infl = max(Infl, 0.)

    if z_Bunds:
        # bunds on field
        if z_Bunds > 0.001:
            # Bund height too small to be considered
            InflTot = Infl + NewCond_SurfaceStorage
            if InflTot > 0:
                # Update surface storage and infiltration storage
                if InflTot > Ksat[0]:
                    # Infiltration limited by saturated hydraulic conductivity
                    # of surface soil layer
                    ToStore = Ksat[0]
                    # Additional water ponds on surface
                    NewCond_SurfaceStorage = InflTot - Ksat[0]
                else:
                    # All water infiltrates
                    ToStore = InflTot
                    # Reset surface storage depth to zero
                    NewCond_SurfaceStorage = 0

                # Calculate additional runoff
                if NewCond_SurfaceStorage > (z_Bunds * 10):
                    # Water overtops bunds and runs off
                    RunoffIni = NewCond_SurfaceStorage - (z_Bunds * 10)
                    # Surface storage equal to bund height
                    NewCond_SurfaceStorage = z_Bunds * 10
                else:
                    # No overtopping of bunds
                    RunoffIni = 0

            else:
                # No storage or runoff
                ToStore = 0
                RunoffIni = 0

    elif z_Bunds == False:
        # No bunds on field
        if Infl > Ksat[0]:
            # Infiltration limited by saturated hydraulic conductivity of top
            # soil layer  入渗受表层饱和导水率限制
            ToStore = Ksat[0]
            # Additional water runs off
            RunoffIni = Infl - Ksat[0]
        else:
            # All water infiltrates
            ToStore = Infl
            RunoffIni = 0

        # Update surface storage
        NewCond_SurfaceStorage = 0
        # Add any water remaining behind bunds to surface runoff (needed for
        # days when bunds are removed to maintain water balance)
        RunoffIni = RunoffIni + InitCond_SurfaceStorage

    ## Initialise counters
    ii = -1
    Runoff = 0
    ## Infiltrate incoming water ## 入渗情况下
    if ToStore > 0:
        while (ToStore > 0) and (ii < Soil_nComp - 1):
            # Update compartment counter
            ii = ii + 1
            # Get soil layer

            # Calculate saturated drainage ability  最大可能排水量
            dthdtS = tau[ii] * (SAT[ii] - DUL[ii])
            # Calculate drainage factor
            factor = Ksat[ii] / (dthdtS * 10 * DLAYR[ii])

            # Calculate drainage ability required 可排水量
            dthdt0 = ToStore / (10 * DLAYR[ii])

            # Check drainage ability  排水能力
            if dthdt0 < dthdtS:
                # Calculate water content, thX, needed to meet drainage dthdt0
                if dthdt0 <= 0:
                    theta0 = InitCond_th_fc_Adj[ii]
                else:
                    A = 1 + (
                            (dthdt0 * (np.exp(SAT[ii] - DUL[ii]) - 1))
                            / (tau[ii] * (SAT[ii] - DUL[ii]))
                    )

                    theta0 = DUL[ii] + np.log(A)

                # Limit thX to between saturation and field capacity 将初始含水量限制在现场容量之间
                if theta0 > SAT[ii]:
                    theta0 = SAT[ii]
                elif theta0 <= InitCond_th_fc_Adj[ii]:
                    theta0 = InitCond_th_fc_Adj[ii]
                    dthdt0 = 0

            else:
                # Limit water content and drainage to saturation
                theta0 = SAT[ii]
                dthdt0 = dthdtS

            # Calculate maximum water flow through compartment ii    每个隔层之间水流通量 最大水通量
            drainmax = factor * dthdt0 * 10 * DLAYR[ii]
            # Calculate total drainage from compartment ii  计算所有隔层排水总量 该隔层所有排水
            drainage = drainmax + FluxOut[ii]
            # Limit drainage to saturated hydraulic conductivity 将排水限制在饱和水力传导率（因为上层加上了fluxout的速率，如果已经饱和就会大于饱和导水率。所以要减去fluxout）
            if drainage > Ksat[ii]:
                drainmax = Ksat[ii] - FluxOut[ii]

            # Calculate difference between threshold and current water contents 计算阈值和当前含水量之间的差值
            diff = theta0 - InitCond_th[ii]

            if diff > 0:
                # Increase water content of compartment ii   tostore:当天储存水量  增加ii隔室含水量
                thnew[ii] = thnew[ii] + (ToStore / (10 * DLAYR[ii]))
                if thnew[ii] > theta0:  # 当前土层水量大于田持
                    # Water remaining that can infiltrate to compartments below 剩余的水可以渗透到下面的隔间
                    ToStore = (thnew[ii] - theta0) * 10 * DLAYR[ii]
                    thnew[ii] = theta0
                else:
                    # All infiltrating water has been stored  所有渗水都已储存
                    ToStore = 0

            # Update outflow from current compartment (drainage + infiltration flows)
            FluxOut[ii] = FluxOut[ii] + ToStore

            # Calculate back-up of water into compartments above
            excess = ToStore - drainmax
            if excess < 0:
                excess = 0

            # Update water to store
            ToStore = ToStore - excess

            # Redistribute excess to compartments above  将多余的部分重新分配到上面的隔间 precomp:上层隔层的含水量
            if excess > 0:
                precomp = ii + 1
                while (excess > 0) and (precomp != 0):
                    # 保持储存在上面的隔间，直到达到土壤表面更新隔间计数器
                    # Keep storing in compartments above until soil surface is reached Update compartment counter
                    precomp = precomp - 1
                    # Update layer number

                    # Update outflow from compartment  减去多余往上分配的水量
                    FluxOut[precomp] = FluxOut[precomp] - excess
                    # Update water content
                    thnew[precomp] = thnew[precomp] + (excess / (DLAYR[precomp] * 10))
                    # Limit water content to saturation
                    if thnew[precomp] > SAT[precomp]:  # 如果当前隔层饱和，超出的水量往上分配。否则为0
                        # Update excess to store
                        excess = (thnew[precomp] - SAT[precomp]) * 10 * DLAYR[precomp]
                        # Set water content to saturation
                        thnew[precomp] = SAT[precomp]
                    else:
                        # All excess stored
                        excess = 0

                if excess > 0:  # 表层超出部分，算成径流
                    # Any leftover water not stored becomes runoff  任何没有储存的剩余水都成为径流
                    Runoff = Runoff + excess

        # Infiltration left to store after bottom compartment becomes deep 底部隔层变深后，剩余的渗透用于储存。多余水量渗漏
        # percolation (mm)
        DeepPerc = ToStore
    else:
        # No infiltration
        DeepPerc = 0
        Runoff = 0

    ## Update total runoff ##
    Runoff = Runoff + RunoffIni

    ## Update surface storage (if bunds are present) ## 如果田埂当前存在，更新表层含水量
    if Runoff > RunoffIni:
        if z_Bunds:
            if z_Bunds > 0.001:
                # Increase surface storage
                NewCond_SurfaceStorage = NewCond_SurfaceStorage + (Runoff - RunoffIni)
                # Limit surface storage to bund height
                if NewCond_SurfaceStorage > (z_Bunds * 10):
                    # Additonal water above top of bunds becomes runoff
                    Runoff = RunoffIni + (NewCond_SurfaceStorage - (z_Bunds * 10))
                    # Set surface storage to bund height
                    NewCond_SurfaceStorage = z_Bunds * 10
                else:
                    # No additional overtopping of bunds
                    Runoff = RunoffIni

    ## Store updated water contents ##
    NewCond_th = thnew

    ## Update deep percolation, surface runoff, and infiltration values ##
    DeepPerc = DeepPerc + DeepPerc0
    Infl = Infl - Runoff
    RunoffTot = Runoff + Runoff0

    return NewCond_th, NewCond_SurfaceStorage, DeepPerc, RunoffTot, Infl, FluxOut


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
    z_Bunds = 25  # cm 地下水位深度
    NewCond_SurfaceStorage = 0
    water_table_presence = 1
    Init_water = [0.4, 0.4, 0.4, 0.4]
    Init_water_Adj = [0., 0., 0., 0.]
    Infl = 20
    FluxOut = [0.04, 0.03, 0.02, 0.01]
    DeepPerc0 = 5
    Runoff0 = 20
    a = infiltration(SOILPROP, NewCond_SurfaceStorage, Init_water_Adj, Init_water, Infl, z_Bunds, FluxOut, DeepPerc0, Runoff0)
    print(a)










