###  Y/M/D 2023/10/7_Mia_lzy
###  This function is to calculate GDD for transplanting of rice phenology.

def GDD(Tmax, Tmin, Tb, Tm):
    '''

    :param Tmax: 气象数据，每日最高温，单位为℃
    :param Tmin: 气象数据，每日最低温，单位为℃
    :param Tb: 作物生长最低温，作物特性，单位为 ℃
    :param Tm: 作物生长最适温，作物特性，单位为 ℃
    :return:
        GDD, 每日的生长度日，单位为℃·d
    '''
    Tmean = (Tmax + Tmin)/2
    if Tmean < Tb:
        Tmean = Tb
    if Tmean > Tm:
        Tmean = Tm
    GDD = Tmean - Tb
    return GDD



if __name__ == '__main__':
    # GDD = GDD(40, 20, 5, 25)
    GDD = GDD(24, 19.4, 10, 40)
    # GDD = GDD(30,10,5,25)
    print(GDD)

    TSTR = 100 # seedling age
    SHCKD = 0.3769  # coefficents of seedling age and transplanting shock.
    transplanting_shock = SHCKD * TSTR
