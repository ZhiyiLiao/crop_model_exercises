###  Y/M/D 2023/07/25_Mia_lzy
###  This function is to calculate thermal_effect.

import math

def DTE (Tb, To, Tm, T8, TS):
    '''

    :param Tb: 作物生长最低温，作物特性，单位为 ℃
    :param To: 作物生长最适温，作物特性，单位为 ℃
    :param Tm: 作物生长最高温，作物特性，单位为 ℃
    :param T8: 每日八个时段的温度，单位为℃
    :param TS: 温度敏感性，一般认为值的范围在0.8-8之间
    :return:
        DTE, 每日的相对热效应，范围为0-1之间
    '''
    # Tb is defined as the bottom temperature for wheat growth.
    # To is defined as the optimum temperature for wheat growth.
    # Tm is defined as the maximum temperature for wheat growth.
    # T8 means temperature calculated by 3_hours method.
    # TS is defined as temperature sensitivity.
    # TE means thermal effect.

    sum = 0
    TE = 0
    for Ti in T8:
        if Ti < Tb or Ti > Tm:
            TE = 0
        if Ti >= Tb and Ti <= To:
            TE = (math.sin((Ti-Tb)/(To-Tb)*math.pi/2))**TS
        if Ti > To and Ti <=Tm:
            TE = ((math.sin((Tm-Ti)/(Tm-To)*math.pi/2))**((Tm-To)/(To-Tb)))**TS
        sum = sum + TE
    DTE = sum/8
    # print('DTE = ', DTE)
    return DTE

if __name__ == "__main__":
    import Temperature_3_hours as T8
    T = T8.Temperature_3_hours(20, 30)
    print(DTE(0, 30, 40, T, 1))
    T = T8.Temperature_3_hours(1.9, 11)
    print(T)
    print(DTE(0, 20, 32, T, 3))