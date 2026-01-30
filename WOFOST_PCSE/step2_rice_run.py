###  Y/M/D 2023/11/27_Mia_lzy
###  run WOFOST model

from pcse.base import parameter_providers
from pcse.fileinput import CABOFileReader
from pcse.models import Wofost71_WLP_FD
# from pcse.util import WOFOST71SiteDataProvider
import pcse
import pandas as pd
import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt
from pcse.models import Wofost72_WLP_FD, Wofost72_PP
from pcse.base import ParameterProvider
from pcse.input import YAMLCropDataProvider
from pcse.input import WOFOST72SiteDataProvider, WOFOST73SiteDataProvider
from pcse.input import NASAPowerWeatherDataProvider
import json
from datetime import date, timedelta
from pcse.input import CSVWeatherDataProvider
from pcse.fileinput import YAMLCropDataProvider

# setting font
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

##  create_agromanagement
# def create_agromanagement(start_date):
# """create agromanagement, such as sowing event"""
#     # start_date_str = start_date.strftime('%Y-%m-%d')
#     # date = start_date - timedelta(days=1)
#     # date_str = date.strftime('%Y-%m-%d')
#     agromanagement = {
#         'Version': 1,
#         'AgroManagement': [{
#             'name': 'Initial conditions',  # 这里应该是'Initial conditions'
#             'date': start_date - timedelta(days=1),
#             'CropCalendar': {
#                 'crop_name': 'rice',
#                 'variety_name': 'Rice_IR64616H_WS',
#                 'crop_start_date': start_date,
#                 'crop_start_type': 'sowing',
#                 'crop_end_date': None,
#                 'crop_end_type': 'harvest'
#             },
#             'TimedEvents': None,
#             'StateEvents': None
#         }]
#     }
#
#     return agromanagement


### create agromanagement without irrigation
def create_agromanagement(start_date):
    '''
    :param start_date: sowing_date or emergence_date
    :return:
    '''
    """create agromanagement, such as sowing event"""
    # start_date_str = start_date.strftime('%Y-%m-%d')
    # date = start_date - timedelta(days=1)
    # date_str = date.strftime('%Y-%m-%d')
    agromanagement = {
        'Version': 1,
        'AgroManagement': [{
            start_date:

            {'date': start_date - timedelta(days=1),
            'CropCalendar': {
                'crop_name': 'rice',
                # 'variety_name': 'Rice_IR64616H_WS', ####rice_irri
                # 'variety_name': 'Rice_501',  #### rice_eu
                'variety_name': 'Rice_IR72',  #### rice_eu
                'crop_start_date': start_date,
                # 'crop_start_type': 'sowing',
                'crop_start_type': 'emergence',
                # 'crop_end_date': start_date + timedelta(days=365),
                'crop_end_date': start_date + timedelta(days=180),
                'crop_end_type': 'harvest'
            },
            'TimedEvents': None,
            'StateEvents': None
        }}]
    }

    return agromanagement

# ### create agromanagement with irrigation
# def create_agromanagement_with_irrigation(start_date, irrigation_schedule=None):
#     """创建包含详细灌溉计划的农业管理数据"""
#
#     # 默认灌溉计划（如果未提供）
#     if irrigation_schedule is None:
#         # 基于水稻生长阶段的典型灌溉计划
#         irrigation_schedule = [
#             {'days_after_sowing': 0, 'amount': 30, 'name': '泡田'},  # 泡田
#             {'days_after_sowing': 10, 'amount': 20, 'name': '返青期灌溉'},
#             {'days_after_sowing': 25, 'amount': 20, 'name': '分蘖期灌溉'},
#             {'days_after_sowing': 50, 'amount': 20, 'name': '拔节期灌溉'},
#             {'days_after_sowing': 70, 'amount': 20, 'name': '抽穗期灌溉'},
#             {'days_after_sowing': 90, 'amount': 15, 'name': '灌浆期灌溉'},
#         ]
#
#     # 创建灌溉事件
#     timed_events = []
#     for irrigation in irrigation_schedule:
#         event_date = start_date + timedelta(days=irrigation['days_after_sowing'])
#         timed_events.append({
#             'event_signal': 'apply_irrigation',
#             'name': irrigation['name'],
#             'date': event_date,
#             'amount': irrigation['amount'],
#             'efficiency': 0.7
#         })
#
#     start_date_str = str(start_date)
#
#     agromanagement = {
#         'Version': 1,
#         'AgroManagement': [{
#             start_date_str: {
#                 'CropCalendar': {
#                     'crop_name': 'rice',
#                     'variety_name': 'Rice_IR64616H_DS',
#                     'crop_start_date': start_date,
#                     'crop_start_type': 'sowing',
#                     'crop_end_date': start_date + timedelta(days=365),
#                     'crop_end_type': 'harvest'
#                 },
#                 'TimedEvents': timed_events,
#                 'StateEvents': [
#                     {
#                         'event_signal': 'irrigate',
#                         'name': 'Automatic irrigation',
#                         'condition': 'below',
#                         'condition_value': 0.5,  # 当土壤水分低于田间持水量的50%时灌溉
#                         'amount': 30,  # 每次灌溉30mm
#                         'efficiency': 0.7
#                     }
#                 ]
#             }
#         }]
#     }
#
#     return agromanagement




def setup_base_model(location, start_date, crop_parameters=None):
    """设置基础WOFOST模型"""

    # NASA weather data
    lat, lon = location
    # weatherdata = NASAPowerWeatherDataProvider(latitude=lat, longitude=lon)
    ## local weather data
    weatherdata = CSVWeatherDataProvider(
        'hangzhou_final.csv'   ### ### the PCSE model automatically converts sunshine duration into solar radiation, using the Angstrom formula with default parameters: AngstromA = 0.18; AngstromB = 0.55
    )

    ### check weather data
    # specific_date = date(2022, 6, 15)
    # try:
    #     weather_for_date = weatherdata(specific_date)
    #     print(f"{specific_date} 的气象数据:")
    #     print(f"  最高温度: {weather_for_date.TMAX}°C")
    #     print(f"  最低温度: {weather_for_date.TMIN}°C")
    #     print(f"  辐射: {weather_for_date.IRRAD} J/m²/day")
    #     print(f"  降雨: {weather_for_date.RAIN} mm")
    # except Exception as e:
    #     print(f"无法获取 {specific_date} 的数据: {e}")


    ### print weather data, setting date range
    # start_date = date(2022, 6, 15)
    # end_date = date(2023, 6, 14)
    #

    # weather_list = []
    # current_date = start_date
    #
    # while current_date <= end_date:
    #     try:
    #         weather_for_date = weatherdata(current_date)
    #         day_data = {
    #             'DATE': current_date,
    #             'TMAX': weather_for_date.TMAX,
    #             'TMIN': weather_for_date.TMIN,
    #             'IRRAD': weather_for_date.IRRAD,
    #             'RAIN': weather_for_date.RAIN,
    #             'WIND': weather_for_date.WIND,
    #             'VAP': weather_for_date.VAP
    #         }
    #         weather_list.append(day_data)
    #     except Exception as e:
    #         print(f"获取 {current_date} 数据失败: {e}")
    #
    #     current_date += timedelta(days=1)
    #
    # # 保存为CSV
    # weather_df = pd.DataFrame(weather_list)
    # weather_df.to_csv("weather_nj.csv", index=False, encoding='utf-8-sig')
    # print(f"气象数据已保存到 weather_nj.csv，共 {len(weather_df)} 天数据")



    ### cropdata
    cropdata = YAMLCropDataProvider()

    ### rice parameters
    # cropdata.set_active_crop('rice', 'Rice_IR64616H_WS')    #### irri
    # cropdata.set_active_crop('rice', 'Rice_501')    ####eu
    cropdata.set_active_crop('rice', 'Rice_IR72')    ####irri

    ### site parameters
    # sitedata = WOFOST72SiteDataProvider(WAV=100)
    sitedata = WOFOST73SiteDataProvider(WAV=100, CO2=360)


    # soil data, Typical example of soil parameters for rice
    soildata = {
        'SMW': 0.10,  # 萎蔫点土壤含水量 (cm³/cm³)
        'SMFCF': 0.30,  # 田间持水量 (cm³/cm³)
        'SM0': 0.45,  # 饱和土壤含水量 (cm³/cm³)
        'CRAIRC': 0.06,  # 临界空气含量
        'SOPE': 1.0,  # 最大渗漏率 (cm/day)
        'KSUB': 1.0,  # 最大地下水补给率 (cm/day)
        'SPADS': 0.0,  # 吸附系数
        'SPODS': 0.0,  # 解吸系数
        'SPASS': 0.0,  # 最大吸附率
        'SPOSS': 0.0,  # 最大解吸率
        'RDMSOL': 100.0  # 最大根系深度 (cm)
    }

    # create a parameter provider
    # parameters = ParameterProvider(cropdata=cropdata, sitedata=sitedata)
    parameters = ParameterProvider(cropdata=cropdata, sitedata=sitedata, soildata=soildata)

    ### set your own crop parameters
    parameters.set_override('TSUM1', 1410)
    parameters.set_override('TSUM2', 1060)
    parameters.set_override('SPAN', 35)
    parameters.set_override('Q10', 2)
    parameters.set_override('CVL', 0.754)
    parameters.set_override('CVO', 0.904)


    # # 如果提供了自定义作物参数，则更新
    # if crop_parameters:
    #     for key, value in crop_parameters.items():
    #         parameters.set(key, value)

    # create agromanagement
    agromanagement = create_agromanagement(start_date)

    # Initialize the model
    # wofost = Wofost72_PP(parameters, weatherdata, agromanagement)
    wofost = Wofost72_WLP_FD(parameters, weatherdata, agromanagement)

    return wofost, parameters


def run_simulation_and_extract(location, start_date, crop_parameters=None):
    """Run the simulation and extract key growth stages and yield."""

    try:
        wofost, _ = setup_base_model(location, start_date, crop_parameters)

        # run model
        wofost.run_till_terminate()
        output = wofost.get_output()
        output2 = pd.DataFrame(output)
        output2.to_csv("results.csv")

        if not output:
            return None

        # Print the output for the last 5 days.
        print("Print the output for the last 5 days:")
        for day_data in output[-5:]:
            print(f"date: {day_data['day']}, DVS: {day_data['DVS']:.2f}, TAGP: {day_data['TAGP']:.2f}, TWSO: {day_data['TWSO']:.2f}")

        # get flowering_date, maturity_date, final_yield
        flowering_date = None
        maturity_date = None
        final_yield = 0

        for day_data in output:
            # heading stage (DVS=1.0)
            if day_data['DVS'] >= 1.0 and flowering_date is None:
                flowering_date = day_data['day']

            # maturity stage (DVS=2.0)
            if day_data['DVS'] >= 2.0 and maturity_date is None:
                maturity_date = day_data['day']
                # final_yield = day_data['TWS0'] if hasattr(day_data, 'TWSO') else 0
                final_yield = day_data.get('TWSO', 0)

        # calculate days
        if flowering_date and maturity_date:
            flowering_das = (flowering_date - start_date).days
            maturity_das = (maturity_date - start_date).days
        else:
            flowering_das = None
            maturity_das = None

        return {
            'flowering_das': flowering_das,
            'maturity_das': maturity_das,
            'yield': final_yield,
            'output': output
        }

    except Exception as e:
        print(f"模拟失败: {e}")
        return None


def validate_and_plot(observed_data):
    """Validate the optimization results and generate plots."""

    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    site_results = {}

    for idx, (site, data) in enumerate(observed_data.items()):
        # 使用优化参数运行模拟
        # crop_params = {
        #     'TSUM1': optimized_params[0],
        #     'TSUM2': optimized_params[1],
        #     'SPAN': optimized_params[2],
        #     'CVL': optimized_params[3],
        #     'CVO': optimized_params[4],
        #     'Q10': optimized_params[5]
        # }

        result = run_simulation_and_extract(
            data['location'], data['emergence_date'], crop_parameters=None
        )

        if result:
            site_results[site] = result

            # 提取生长曲线数据
            days = [(day['day'] - data['emergence_date']).days for day in result['output']]
            lai = [day['LAI'] for day in result['output']]
            tagp = [day['TAGP'] for day in result['output']]
            # twso = [day['TWSO'] if hasattr(day, 'TWSO') else 0 for day in result['output']]
            twso = [day['TWSO'] for day in result['output']]
            dvs = [day['DVS'] for day in result['output']]

            # 绘制生长曲线
            axes[0, 0].plot(days, lai, label=f'{site} LAI', linestyle='-', linewidth=2)
            axes[0, 1].plot(days, tagp, label=f'{site} biomass', linestyle='-', linewidth=2)
            axes[1, 0].plot(days, twso, label=f'{site} tswo', linestyle='-', linewidth=2)
            axes[1, 1].plot(days, dvs, label=f'{site} DVS', linestyle='-', linewidth=2)

            # 标记关键生育期
            if result['flowering_das']:
                axes[1, 1].axvline(x=result['flowering_das'], color='red', linestyle='--', alpha=0.7)
            if result['maturity_das']:
                axes[1, 1].axvline(x=result['maturity_das'], color='green', linestyle='--', alpha=0.7)

    # 设置图表属性
    axes[0, 0].set_title('Leaf Area Index (LAI) dynamics')
    axes[0, 0].set_ylabel('LAI')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)

    axes[0, 1].set_title('biomass dynamics')
    axes[0, 1].set_ylabel('biomass (kg/ha)')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)

    axes[1, 0].set_title('twso dynamics')
    axes[1, 0].set_ylabel('twso (kg/ha)')
    axes[1, 0].set_xlabel('days after sowing')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)


    axes[1, 1].set_title('DVS dynamics')
    axes[1, 1].set_ylabel('growing stages (DVS)')
    axes[1, 1].set_xlabel('days after sowing')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.show()
    # plt.save('results.png')
    plt.savefig('results.png', dpi=300, bbox_inches='tight')
    # 打印验证结果
    print("\nresults:")
    print("site | observations of heading date | simulations of heading date | observations of maturity date | simulations of maturity date | yield observations | yield simulations")
    print("-" * 80)

    for site, data in observed_data.items():
        if site in site_results:
            result = site_results[site]
            print(f"{site} | {data['flowering_das']:>11} | {result['flowering_das']:>10} | "
                  f"{data['maturity_das']:>10} | {result['maturity_das']:>9} | "
                  f"{data['observed_yield']:>8} | {result['yield']:>8.0f}")

    return site_results

def main(observed_data):
    """main"""

    # print("水稻WOFOST模型参数调试")
    print("=" * 50)

    # 步骤1: 参数校准
    # optimized_params = validate_and_plot(observed_data)


    validation_results = validate_and_plot(observed_data)

    return validation_results

if __name__ == '__main__':

    # observations
    emergence_date1 = date(2021, 6, 25)
    flowering_date1 = date(2021, 8, 20)
    maturity_date1 = date(2021, 10, 10)
    emergence_date2 = date(2021, 6, 20)
    flowering_date2 = date(2021, 8, 25)
    maturity_date2 = date(2021, 10, 15)

    observed_data = {
        'site1': {
            'location': (30.0, 120.0),  # 纬度, 经度
            'year': 2021,
            'sowing_date': date(2021, 5, 25),
            'emergence_date': emergence_date1,
            'flowering_date': flowering_date1,  # 抽穗期观测
            'maturity_date': maturity_date1,  # 成熟期观测
            'observed_yield': 7500,  # kg/ha 实测产量
            'flowering_das': (flowering_date1 - emergence_date1).days,  # 播种到抽穗天数
            'maturity_das': (maturity_date1 - emergence_date1).days  # 播种到成熟天数
        },
        'site2': {
            'location': (28.5, 121.5),
            'year': 2021,
            'sowing_date': date(2021, 5, 20),
            'emergence_date': emergence_date2,
            'flowering_date': flowering_date2,
            'maturity_date': maturity_date2,
            'observed_yield': 8200,
            'flowering_das': (flowering_date2 - emergence_date2).days,
            'maturity_das': (maturity_date2 - emergence_date2).days
        }
    }

    main(observed_data)
