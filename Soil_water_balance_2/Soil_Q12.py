###  Y/M/D 2023/11/20_Mia_lzy
###  This function is to calculate Q12 module of soil water balance.   # 农田蒸散，仅需模拟第一层。

from scipy import integrate

# ???????SW does not change, because the value of last layer of Q(Q[3]) is incorrect.

def Q(SOILPROP,SW4,WTD):
    '''

    :param SOILPROP:SOILPROP为土壤参数的字典, 需用到NLAYR 土壤层数, DUL田间持水量（cm3/cm3）,LL萎蔫系数（cm3/cm3）, BD 土壤容重,单位为cm3/cm3,soil bulk density
    :param SW4: 前一过程各层的土壤含水量，单位为 cm3/cm3
    :param WTD: 地下水位，watertable，单位为cm
    :return:
        Q, 层间水分运移
        SW5, 经过这一过程后各层的土壤含水量，单位为 cm3/cm3
        SW4, 前一过程各层的土壤含水量，单位为 cm3/cm3
    '''

    NLAYR = SOILPROP['NLAYR']
    DLAYR = SOILPROP['DLAYR']
    DUL = SOILPROP['DUL']
    BD = SOILPROP['BD']
    LL = SOILPROP['LL']

    h2 = []
    h1 = []
    Q = []
    SWSAT =[]
    # SW5 = [0,0,0,0]
    SW5 = [0 for i in range(NLAYR)]
    # SWFC = DUL  # SWFC means field water capacity,the same as DUL.
    Ksw = []
    Clay = 20  # Clay means clay content(%), resumed it is 20%.
    beta = -3.3816 - 8.8694 * (Clay)
    for L in range(NLAYR):
        SWSAT.append(1 - BD[L] / 2.65)  # SWSAT == SAT
        # SWSAT = SAT
        Ksw.append(75 * ((SWSAT[L] - DUL[L]) / DUL[
            L]) ** 2)  # Its unit is cm/h, KSAT means Soil Saturated Hydraulic Conductivity. the same as Ksw.饱和导水率

        he = 1020 * (-0.108 + 0.341 * SWSAT[L])
        # h = he * (SW / SWSAT) ** beta
        def Kh(h):
            Kh = Ksw[L] * (h / he) ** (-2 + 3 / beta)
            return Kh
        # 使用quad函数计算积分

        if L == 0:
            h2.append(WTD - 1 / 2 * DLAYR[L + 1] - DS[L])  # the distance between underground water and the middle of second soil layer
            h1.append(WTD - 1 / 2 * DLAYR[L])  # the distance between underground water and the middle of first soil layer
        if L > 0 and L < NLAYR - 1:
            h2.append(WTD - 1 / 2 * DLAYR[L + 1] - DS[L])  # the distance between underground water and the middle of second soil layer
            h1.append(WTD - 1 / 2 * DLAYR[L] - DS[L-1])  # the distance between underground water and the middle of first soil layer
        if L == NLAYR - 1:
            h2.append(WTD - 1 / 2 * (WTD-DS[L]) - DS[L])  # the distance between underground water and the middle of second soil layer
            h1.append(WTD - 1 / 2 * DLAYR[L] - DS[L-1])  # the distance between underground water and the middle of first soil laye

        if L < NLAYR-1:   #非最底层
            result_ddd, error = integrate.quad(Kh, h1[L], h2[L])  # 在0到1之间计算函数f(x)的积分
            print("积分结果:", result_ddd)
            print("误差估计:", error)
            Q.append( (1/(h2[L]-h1[L])-1/(0.5*(DLAYR[L+1]+DLAYR[L]))) * result_ddd )
        if L == NLAYR - 1:  #最底层
            result_ddd, error = integrate.quad(Kh, h1[L], h2[L])  # 在0到1之间计算函数f(x)的积分
            print("积分结果:", result_ddd)
            print("误差估计:", error)
            Q.append((1 / (h2[L] - h1[L]) - 1 / (0.5 * DLAYR[L])) * result_ddd)

    return Q, SW5, SW4  # SW does not change, because the value of last layer of Q is incorrect.

if __name__ == '__main__':
    NLAYR = 4
    DLAYR = [10,10,10,10]  # depth of each layer of soil(cm)
    DS = [10,20,30,40]  # Cumulative depth in soil layer L (cm)
    DUL = [0.52,0.53,0.55,0.56]
    # DUL1 = 0.096  # DUL means field water capacity,the same as SWFC.
    # Ksw1 = 21  #Its unit is cm/h, Ksw means Soil Saturated Hydraulic Conductivity. the same as KSAT.
    SAT = [0.63,0.59,0.58,0.57]
    LL = [0.28, 0.29, 0.30, 0.30]
    # LL1 = 0.025
    BD = [1.31,1.27,1.27,1.30]   #soil bulk density(cm3/cm3), a soil physical parameter
    SOILPROP = {'NLAYR':NLAYR,'DLAYR':DLAYR,'DS':DS,'DUL':DUL,'SAT':SAT,'LL':LL,'BD':BD}

    # SW0 = [0.28,0.29,0.30,0.30]
    SW4 = [0.06520441556687773, 0.25766585605588677, 0.2776658560558868, 0.4238329280279434]

    WTD = 500
    aaa = Q(SOILPROP,SW4,WTD)
    print(aaa)
