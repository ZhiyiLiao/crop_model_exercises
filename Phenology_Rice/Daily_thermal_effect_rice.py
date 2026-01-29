###  Y/M/D 2023/09/18_Mia_lzy
###  This function is to calculate thermal_effect.

from Phenology_Wheat import Temperature_3_hours as T24
def DTE (Tb, To, Tm, T24, TS):
    '''

    :param Tb: 作物生长最低温，作物特性，单位为 ℃
    :param To: 作物生长最适温，作物特性，单位为 ℃
    :param Tm: 作物生长最高温，作物特性，单位为 ℃
    :param T24: 每日二十四个时段的温度，单位为℃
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
    for Ti in T24:
        if Ti < Tb or Ti > Tm:
            TE = 0
        if Ti >= Tb and Ti <= Tm:
            TE = ((Ti-Tb)/(To-Tb)*((Tm-Ti)/(Tm-To))**((Tm-To)/(To-Tb)))**TS
        sum = sum + TE
        # print('Ti= ', Ti)
        # print('TE= ', TE)
    DTE = sum/24
    # print('DTE = ', DTE)
    return DTE

if __name__ == "__main__":

    # T = T24.Temperature_1_hours(20, 30)
    T = T24.Temperature_1_hours(15, 20)
    print(DTE(10, 30, 40, T, 1))