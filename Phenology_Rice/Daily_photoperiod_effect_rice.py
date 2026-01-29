###  Y/M/D 2023/09/18_Mia_lzy
###  This function is to calculate photoperiod_effect.

### 短日植物的光周期效应计算（不同于长日植物，如小麦）
def DPE(P, DL, PS):
    '''

    :param P: 临界日长，小麦为长日照作物，默认为20h；水稻为短日照作物，默认为10.5h
    :param DL: 每日的日长，单位为h，通过DayLength函数计算得到
    :param PS: 光周期敏感性，一般认为值在0.0001-0.1000之间
    :return:
        DPE, 每日相对光周期效应，取值范围为0-1
    '''
    # DL is defined as day length.
    # PS is defined as photoperiod sensitivity.
    # P = 20  # P is defined as critical photoperiod.
    if DL > P:
        PE = 1 - PS * (DL - P)**2
    if DL <= P:
        PE = 1

    #### 可能存在PE计算出来小于0的情况，可能是PS敏感性的原因例如de = DPE(20, 9.89, 0.0100)，de的结果<0.
    if PE < 0:
        PE = 0

    return PE

if __name__ == "__main__":
    # de = DPE(20, 13.9, 0.0100)
    # de = DPE(20, 9.89, 0.0100)
    # de = DPE(20, 9.89, 0.0090)
    # de = DPE(10, 14, 0.009)
    de = DPE(10, 14, 0.05)
    # de = DPE(20, 9.89, 0.0090)
    print(de)

