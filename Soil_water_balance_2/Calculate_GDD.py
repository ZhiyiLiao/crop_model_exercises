###  Y/M/D 2023/10/7_Mia_lzy
###  This function is to calculate transplanting of rice phenology.


def GDD(Tmax, Tmin, Tb, Tm, GDDmethod = 1):
    '''
    :param Tmax: 每日最高温，从气象文件中获取，单位为 ℃
    :param Tmin: 每日最低温，从气象文件中获取，单位为 ℃
    :param Tb: 作物生长最低温，作物特性，单位为 ℃
    :param Tm: 作物生长最适温，作物特性，单位为 ℃ (作物生长最高温度)
    :return:
        GDD: Growing degree days, 有效积温/生长度日，单位为 ℃·d
    '''
    if GDDmethod == 1:
        Tmean = (Tmax + Tmin)/2
        Tmean = min(Tmean, Tm)
        Tmean = max(Tmean, Tb)
        if Tmean < Tb:
            Tmean = Tb
        if Tmean > Tm:
            Tmean = Tm
        GDD = Tmean - Tb
        GDD = max(0, GDD)
    elif GDDmethod == 2:
        Tmax = min(Tmax, Tm)
        Tmax = max(Tmax, Tb)
        Tmin = min(Tmin, Tm)
        Tmin = max(Tmin, Tb)
        Tmean = (Tmax + Tmin) / 2
        GDD = Tmean - Tb
        GDD = max(GDD, 0)
    elif GDDmethod == 3:
        Tmax = min(Tmax, Tm)
        Tmax = max(Tmax, Tb)
        Tmin = min(Tmin, Tm)
        Tmean = (Tmax + Tmin) / 2
        Tmean = max(Tmean, Tb)
        GDD = Tmean - Tb
        GDD = max(GDD, 0)
    return GDD




if __name__ == '__main__':
    # GDD = GDD(40, 20, 5, 25)
    GDD = GDD(24, 19.4, 10, 40)
    # GDD = GDD(30,10,5,25)
    print(GDD)

    TSTR = 100 # seedling age
    SHCKD = 0.3769  # coefficents of seedling age and transplanting shock.
    transplanting_shock = SHCKD * TSTR
