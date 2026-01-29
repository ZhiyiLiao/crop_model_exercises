###  Y/M/D 2023/07/25_Mia_lzy
###  This function is to calculate daily temperature in the way of 8 hours.

import numpy as np
import math
def Temperature_3_hours(min_temperature, max_temperature):
    '''
    This function is to calculate daily temperature in the way of 3 hours.
    :param min_temperature: 从气象文件获取，每日最低温，℃
    :param max_temperature: 从气象文件获取，每日最高温，℃
    :return:
        T8 (narray), 一天中8个时段的温度
    '''
    # print("max_temperature = ", max_temperature)
    # print("min_temperature = ", min_temperature)
    if min_temperature > max_temperature:
        print("’min_temperature‘ and 'max_temperature' need to change. ")
    if min_temperature <= max_temperature:
        T8 = []
        for i in range(1,9):
            # print(i)
            Tfac = 0.9310 + 0.1140 * i - 0.0703 * i ** 2 + 0.0053 * i ** 3
            # print(format(min_temperature + Tfac * (max_temperature - min_temperature), '.4f'))
            T8.append(format(min_temperature + Tfac * (max_temperature - min_temperature), '.4f'))
            T8 = [float(x) for x in T8]
        # print("T8 = ", T8)
        # print(type(T8))
        # print("Ti_mean = ", sum(T8)/int(len(T8)))

        # lst = [max_temperature, min_temperature]
        # # print(lst)
        # temperature_average = sum(lst)/len(lst)
        # print("Tmean = ", temperature_average)
    return T8

def Temperature_daytime(min_temperature, max_temperature):
    '''

    :param min_temperature: 从气象文件获取，每日最低温，℃
    :param max_temperature: 从气象文件获取，每日最高温，℃
    :return:
        average_Tday（float），白天的平均温度，℃
    '''
    # print("max_temperature = ", max_temperature)
    # print("min_temperature = ", min_temperature)
    if min_temperature > max_temperature:
        print("’min_temperature‘ and 'max_temperature' need to change. ")
    if min_temperature <= max_temperature:
        T5 = []
        for i in range(1,9):
            # print(i)
            if i == 4 or i == 5 or i == 6:
                continue
            else:
                Tfac = 0.9310 + 0.1140 * i - 0.0703 * i ** 2 + 0.0053 * i ** 3
                # print(format(min_temperature + Tfac * (max_temperature - min_temperature), '.4f'))
                T5.append(format(min_temperature + Tfac * (max_temperature - min_temperature), '.4f'))
                T5 = [float(x) for x in T5]
        # print("T8 = ", T8)
        # print(type(T8))
        # print("Ti_mean = ", sum(T8)/int(len(T8)))

        # lst = [max_temperature, min_temperature]
        # # print(lst)
        # temperature_average = sum(lst)/len(lst)
        # print("Tmean = ", temperature_average)
        average_Tday = np.mean(T5)
        # print(T5)
    return average_Tday



def Temperature_1_hours(min_temperature, max_temperature):
    '''
    This function is to calculate daily temperature in the way of 1 hours.
    :param min_temperature: 从气象文件获取，每日最低温，℃
    :param max_temperature: 从气象文件获取，每日最高温，℃
    :return:
        T24 (narray), 一天中24个时段的温度
    '''
    # print("max_temperature = ", max_temperature)
    # print("min_temperature = ", min_temperature)
    if min_temperature > max_temperature:
        print("’min_temperature‘ and 'max_temperature' need to change. ")
    if min_temperature <= max_temperature:
        T24 = []
        for i in range(1,25):
            # print(i)
            Td = (max_temperature + min_temperature)/2 + (max_temperature - min_temperature)* math.cos(0.2618*(i-14))/2   # i = 1, ..., 24.
            # print(Td)
            T24.append(format(Td, '.4f'))
            T24 = [float(x) for x in T24]
        # print("T8 = ", T8)
        # print(type(T8))
        # print("Ti_mean = ", sum(T8)/int(len(T8)))

        # lst = [max_temperature, min_temperature]
        # # print(lst)
        # temperature_average = sum(lst)/len(lst)
        # print("Tmean = ", temperature_average)
    return T24


if __name__ == "__main__":
    Temperature_3_hours(20, 30)
    print(Temperature_3_hours(20, 30))
    # print(Temperature_3_hours(10, 20))

    print(Temperature_daytime(20, 30))

    print(Temperature_1_hours(20, 30))