###  Y/M/D 2023/07/25_Mia_lzy
###  This function is to calculate daily vernalization_effect.

import math
# from sklearn import datasets
# import matplotlib.pyplot as plt


def DVE(PVT, T8, VD):
    '''

    :param PVT: 生理春化时间，单位为d
    :param T8: 每日八个时段的温度，单位为℃
    :param VD: 累积春化天数，单位为d
    :return:
        Daily_VD，每日春化效应
    '''
    global Daily_VD  ### local variable
    # PVT is defined as physiological vernalization time.   PVT = [0,60]
    Tbv = -1                      #Tbv means the bottom temperature for vernalization.
    Tol = 1                       #Tol means the optimum and lower temperature for vernalization.
    Tou = 10 - PVT/20             #Tou means the optimum and upper temperature for vernalization.
    Tmv = 18 - PVT/8              #Tou means the maximum temperature for vernalization.
    vef = 1/(2 - 0.0167 * PVT)    #Tou means the vernalization effect factor.

   # calculate vernalization
    sum_VE = 0
    VEi = 0
    sum_DVE = 0
    DVEi = 0
    for Ti in T8:
        if Ti <= Tbv or Ti >= Tmv:
            VEi = 0
        elif Ti > Tbv and Ti < Tol:
            VEi = (math.sin((Ti-Tbv)/(Tol-Tbv)*math.pi/2))**0.5
        elif Ti >=Tol and Ti <= Tou:
            VEi = 1
        elif Ti > Tou and Ti < Tmv:
            VEi = (math.cos((Ti-Tou)/(Tmv-Tou)*math.pi/2))**vef
        sum_VE = sum_VE + VEi

        if Ti > 27 and VD < 0.3 * PVT:       # calculate devernalization
            DVEi = (Ti - 27)*0.5
        sum_DVE = sum_DVE + DVEi

    VE = sum_VE/8
    DVE = sum_DVE/8

    if VD < 0.3 * PVT:
        Daily_VD = VE - DVE
    if VD >= 0.3 * PVT and VD <= PVT:
        Daily_VD = VE
    return Daily_VD

if __name__ == "__main__":
    import Temperature_3_hours

    # Vernalization
    # T = Temperature_3_hours.Temperature_3_hours(-1, 6)
    # print(DVE(60, T, 0))

    # Devernalization
    T = Temperature_3_hours.Temperature_3_hours(6.1, 17.7)
    print(DVE(20, T, 0))


    #### just calculate daily vernalization, not calculate sum vernalization and VP
    # if PVT == 0:
    #     VP = 1
    # if PVT >= 0:
    #     VP = (VD)/PVT