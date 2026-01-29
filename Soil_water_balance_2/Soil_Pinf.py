###  Y/M/D 2023/11/17_Mia_lzy
###  This function is to calculate Pinf module of soil water balance.  #降雨或灌溉的入渗量，每一层都需要模拟。

# import Soil_Interception

##### Ksw 的计算方法待定 ######


def Pinf(Interception,SOILPROP,WEATHER,I,SW1):
    '''
    :param Interception: 作物叶片截留, 单位为cm3/cm3
    :param SOILPROP: SOILPROP为土壤参数的字典, 需用到NLAYR 土壤层数, DUL田间持水量（cm3/cm3）,LL萎蔫系数（cm3/cm3）, BD 土壤容重,单位为cm3/cm3,soil bulk density
    :param WEATHER: 气象文件, 用到了 P 降雨量, 单位为cm
    :param I: 灌溉量，单位为cm
    :param SW1: 前一过程各层的土壤含水量，单位为 cm3/cm3
    :return:
        sum_Pinf, 水分向各个土层的运移量
        Pinf, 表示每一层土壤经过入渗后，增加或减少的含水量, 如2cm的水向下入渗， 其中0cm的水留在第一层，2cm的水继续啊向下入渗，则sum_Pinf = [2,], Pinf = [0,]
        SW2, 经过这一过程后各层的土壤含水量，单位为 cm3/cm3
        SW1, 前一过程各层的土壤含水量，单位为 cm3/cm3
    '''
    NLAYR = SOILPROP['NLAYR']
    DLAYR = SOILPROP['DLAYR']
    DUL = SOILPROP['DUL']
    BD = SOILPROP['BD']
    LL = SOILPROP['LL']

    # Srad = WEATHER['Srad']
    # Tmax = WEATHER['Tmax']
    # Tmin = WEATHER['Tmin']
    P = WEATHER['RAIN']

    SWSAT =[]
    # SWFC = DUL  # SWFC means field water capacity,the same as DUL.
    Ksw = []
    Pinf = [0 for i in range(NLAYR)]
    SW2 = [0 for i in range(NLAYR)]

    # Interception = Soil_Interception.Interception(WEATHER, t, PDT, HI, TBiomass, SLA)
    sum_Pinf = [0 for i in range(NLAYR)]
    sum_Pinf[0] = P + I - Interception
    # print('sum_Pinf = ',sum_Pinf)

    for L in range(NLAYR):
        SWSAT.append(1 - BD[L] / 2.65)  #SWSAT == SAT
        # SWSAT = SAT
        Ksw.append(75 * ((SWSAT[L] - DUL[L]) / DUL[L]) ** 2)  #Its unit is cm/h, KSAT means Soil Saturated Hydraulic Conductivity. the same as Ksw.饱和导水率
        SW2[L] = (sum_Pinf[L]/DLAYR[L]+ SW1[L])
        if SW2[L] < DUL[L]:
            Pinf[L] = sum_Pinf[L]
            sum_Pinf[L] = 0
            # print('sum_Pinf = ',sum_Pinf)
            # print('Pinf = ',Pinf[L],'Ksw = ',Ksw[L])

            # break
            continue
        if SW2[L] == DUL[L]:
            if L == 0:
                Pinf[L] = sum_Pinf[L]
            if L > 0:
                sum_Pinf[L] = sum_Pinf[L - 1]
            # sum_Pinf = 0
            # print('sum_Pinf = ',sum_Pinf)
            # print('Pinf = ',Pinf[L],'Ksw = ',Ksw[L])
            continue
        if SW2[L] > DUL[L]:
            # Pinf[L] = (min(Ksw[L], Pinf[L - 1] - (DUL[L] - SW[L]) * DLAYR[L]))  # Ksw means Soil Saturated Hydraulic Conductivity 土壤饱和导水率
            Pinf[L] = (DUL[L]-SW1[L])*DLAYR[L]
            SW2[L] = DUL[L]
            # sum_Pinf[L] = min(Ksw[L],sum_Pinf[L] - Pinf[L])  #sum_Pinf 表示到下一层的入渗量
            sum_Pinf[L] = sum_Pinf[L] - Pinf[L] #sum_Pinf 表示到下一层的入渗量
            # print('sum_Pinf = ',sum_Pinf)
            # print('Pinf = ',Pinf[L],'Ksw = ',Ksw[L])

        if SW2[L] <= LL[L]:   ###补充代码，农田的含水量始终高于萎蔫含水量，避免出现含水量为0的情况
            SW2[L] == LL[L]
            print('SW2 < 0, please check')

        # if L == 0: #仅第一层
        #
        #     if Pinf-(DUL[L]-SW[L])*DLAYR >= 0:
        #         SW[L] = DUL[L]
        #         Pinf = Pinf- (DUL[L]-SW[L])*DLAYR
        #     if  Pinf-(DUL[L]-SW[L])*DLAYR < 0:
        #         print(2)
        # if L > 0: #第i层,且有下渗量
        #
        #     if SW[L] > DUL[L]:  #SW[L] ？？？？？？？？？？入渗后的容积含水量
        #         ### SW[L] 是入渗前的容积含水量，还是入渗后的容积含水量。
        #         Pinf.append(min(Ksw[L], Pinf[L-1]-(DUL[L] - SW[L])*DLAYR[L]))  # Ksw means Soil Saturated Hydraulic Conductivity 土壤饱和导水率
        #         Pinf[L]
        #     if SW[L] <= DUL[L]:  #SW[L] ？？？？？？？？？？入渗后的容积含水量
        #         Pinf.append(0)
        #         break
    return sum_Pinf,Pinf,SW2,SW1
    # print(1)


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


    t = 1  # means time(d), t represents one day.
    I = 1  # irrigation(cm)

    LAI = 5
    # Fw = 8000
    PDT = 27
    HI = 0.40
    TBiomass = 8000
    SLA = 0.0023


    Tmax = 30
    Tmin = 20
    Srad = 12
    RAIN = 2      # P = 2   #precipitation(cm)
    WEATHER = {'Srad':Srad,'Tmin':Tmin,'Tmax':Tmax,'RAIN':RAIN}

    # I = 1   #irrigation(cm)
    SW0 = [0.28,0.29,0.30,0.30]
    # SW1 = [0.28,0.29,0.30,0.30]
    # SW1 = [0.52, 0.53, 0.55, 0.56]
    SW1 = [0.52, 0.53, 0.30, 0.30]

    Interception = 0.05
    bbb = Pinf(Interception,SOILPROP,WEATHER,I,SW1)
    print(bbb)