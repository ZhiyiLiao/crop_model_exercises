###  Y/M/D 2023/11/27_Mia_lzy
###  optimiazing parameters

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
from skopt import gp_minimize
from skopt.space import Real
from skopt.utils import use_named_args
from tqdm import tqdm
from pcse.base import WeatherDataContainer
from datetime import date
from pcse.input import CSVWeatherDataProvider

# setting font
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def create_agromanagement(start_date):
    '''
    :param start_date: sowing_date or emergence_date
    :return:
    '''
    """creat agromanagement, such as sowing events"""
    # sowing_date_str = sowing_date.strftime('%Y-%m-%d')
    # date = sowing_date - timedelta(days=1)
    # date_str = date.strftime('%Y-%m-%d')
    agromanagement = {
        'Version': 1,
        'AgroManagement': [{
            start_date:

            {'date': start_date - timedelta(days=1),
            'CropCalendar': {
                'crop_name': 'rice',
                # 'variety_name': 'Rice_IR64', #### rice_irri
                # 'variety_name': 'Rice_501',  #### rice_eu
                'variety_name': 'Rice_IR72',  #### rice_eu
                'crop_start_date': start_date,
                # 'crop_start_type': 'sowing',
                'crop_start_type': 'emergence',
                'crop_end_date': start_date + timedelta(days=150),
                'crop_end_type': 'harvest'
            },
            'TimedEvents': None,
            'StateEvents': None
        }}]
    }

    return agromanagement

### create agromanagement with irrigation
def create_agromanagement_with_irrigation(start_date, irrigation_schedule=None):
    """create agromanagement with irrigation"""

    # setting irrigation
    if irrigation_schedule is None:
        # Typical Irrigation Schedule Based on Rice Growth Stages
        irrigation_schedule = [
            {'days_after_sowing': 0, 'amount': 30, 'name': '泡田'},  # name, phenology
            {'days_after_sowing': 10, 'amount': 20, 'name': '返青期灌溉'},
            {'days_after_sowing': 25, 'amount': 20, 'name': '分蘖期灌溉'},
            {'days_after_sowing': 50, 'amount': 20, 'name': '拔节期灌溉'},
            {'days_after_sowing': 70, 'amount': 20, 'name': '抽穗期灌溉'},
            {'days_after_sowing': 90, 'amount': 15, 'name': '灌浆期灌溉'},
        ]

    # creat irrigation events
    timed_events = []
    for irrigation in irrigation_schedule:
        event_date = start_date + timedelta(days=irrigation['days_after_sowing'])
        timed_events.append({
            'event_signal': 'apply_irrigation',
            'name': irrigation['name'],
            'date': event_date,
            'amount': irrigation['amount'],
            'efficiency': 0.7
        })

    start_date_str = str(start_date)

    agromanagement = {
        'Version': 1,
        'AgroManagement': [{
            start_date_str: {
                'CropCalendar': {
                    'crop_name': 'rice',
                    # 'variety_name': 'Rice_IR64',
                    # 'variety_name': 'Rice_501',
                    'variety_name': 'Rice_IR72',

                    'crop_start_date': start_date,
                    # 'crop_start_type': 'sowing',
                    'crop_start_type': 'emergence',
                    'crop_end_date': start_date + timedelta(days=120),
                    'crop_end_type': 'harvest'
                },
                'TimedEvents': timed_events,
                'StateEvents': [
                    {
                        'event_signal': 'irrigate',
                        'name': 'Automatic irrigation',
                        'condition': 'below',
                        'condition_value': 0.5,  # Irrigate when soil moisture falls below 50% of field capacity.
                        'amount': 30,  # 30mm
                        'efficiency': 0.7
                    }
                ]
            }
        }]
    }

    return agromanagement

def setup_base_model(location, start_date, crop_parameters=None):
    """设置基础WOFOST模型"""

    ### NASA weather data
    lat, lon = location
    # weatherdata = NASAPowerWeatherDataProvider(latitude=lat, longitude=lon)

    ## local weather data
    # weatherdata = CSVWeatherDataProvider(
    #     'MJ_2021_2.csv'  ### with solar radiation data, without sunlight hour
    # )
    # weatherdata = CSVWeatherDataProvider(
    #     'MJ_2021_3.csv'   ### the PCSE model automatically converts sunshine duration into solar radiation, using the Angstrom formula with default parameters: AngstromA = 0.18; AngstromB = 0.55
    # )
    weatherdata = CSVWeatherDataProvider(
        'hangzhou_final.csv'   ### ### the PCSE model automatically converts sunshine duration into solar radiation, using the Angstrom formula with default parameters: AngstromA = 0.18; AngstromB = 0.55
    )

   ### check weather data
   #  specific_date = date(2021, 6, 15)
   #  try:
   #      weather_for_date = weatherdata(specific_date)
   #      print(f"{specific_date} 的气象数据:")
   #      print(f"  maximum temperature: {weather_for_date.TMAX}°C")
   #      print(f"  minimum temperature: {weather_for_date.TMIN}°C")
   #      print(f"  radiation: {weather_for_date.IRRAD} J/m²/day")
   #      print(f"  rainfall: {weather_for_date.RAIN} mm")
   #  except Exception as e:
   #      print(f"can not get {specific_date}: {e}")


    ### print weather data, setting date range
    # start_date = date(2021, 7, 1)
    # end_date = date(2021, 7, 31)
    #
    # # get weather data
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
    # cropdata.set_active_crop('rice', 'Rice_IR64')
    # cropdata.set_active_crop('rice', 'Rice_501')
    cropdata.set_active_crop('rice', 'Rice_IR72')    ####irri
    # cropdata.set_active_crop('rice', 'Rice_IR72', crop_parameters)    ####irri
    # cropdata.read_local_repository("rice.yaml")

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
    # 在调用setup_base_model之前，确保TSUMEM不为0
    # if cropdata.get('TSUMEM', 0) == 0:
    #     print("修复TSUMEM参数：从0改为85")
    #     cropdata['TSUMEM'] = 85.0  # 典型的水稻出苗积温值

    parameters = ParameterProvider(cropdata=cropdata, sitedata=sitedata, soildata=soildata)
    # # 如果提供了自定义作物参数，则更新
    # if crop_parameters:
    #     for key, value in crop_parameters.items():
    #         parameters.set(key, value)
    parameters.set_override('TSUM1',crop_parameters['TSUM1'])
    parameters.set_override('TSUM2',crop_parameters['TSUM2'])
    parameters.set_override('SPAN',crop_parameters['SPAN'])
    parameters.set_override('Q10',crop_parameters['Q10'])
    parameters.set_override('CVL',crop_parameters['CVL'])
    parameters.set_override('CVO',crop_parameters['CVO'])

    # create agromanagement
    agromanagement = create_agromanagement(start_date)
    # agromanagement = create_agromanagement_with_irrigation(start_date)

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
        # output = pd.DataFrame(output)
        # output.to_csv("output.csv")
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
                # final_yield = day_data['TWSO'] if hasattr(day_data, 'TWSO') else 0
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

# def objective_function_bayesian(**params):
#     """
#     贝叶斯优化的目标函数
#     """
#     # 将参数映射到作物参数，添加边界检查
#     crop_parameters = {
#         'TSUM1': max(400, min(2000, params['TSUM1'])),
#         'TSUM2': max(400, min(2500, params['TSUM2'])),
#         'SPAN': max(25, min(55, params['SPAN'])),
#         'CVL': max(0.4, min(0.85, params['CVL'])),
#         'CVO': max(0.4, min(0.85, params['CVO'])),
#         'Q10': max(1.7, min(2.3, params['Q10']))
#     }
#
#     # 检查参数是否合理
#     for key, value in crop_parameters.items():
#         if value <= 0:
#             print(f"警告: {key} 参数为 {value}，可能导致除以零错误")
#             return 1e6
#
#     total_error = 0
#     successful_runs = 0
#
#     for site, data in observed_data.items():
#         result = run_simulation_and_extract(
#             data['location'],
#             data['sowing_date'],
#             crop_parameters
#         )
#
#         if result and result['flowering_das'] and result['maturity_das']:
#             # 计算生育期误差 (天数差异)
#             flowering_error = (result['flowering_das'] - data['flowering_das']) ** 2
#             maturity_error = (result['maturity_das'] - data['maturity_das']) ** 2
#
#             # 计算产量误差 (相对误差)
#             yield_error = ((result['yield'] - data['observed_yield']) / data['observed_yield']) ** 2
#
#             # 加权总和
#             site_error = 0.4 * flowering_error + 0.4 * maturity_error + 0.2 * yield_error
#             total_error += site_error
#             successful_runs += 1
#
#     # 如果没有成功的运行，返回一个大误差
#     if successful_runs == 0:
#         return 1e6
#
#     # 平均误差
#     return total_error / successful_runs
#
#
# def calibrate_parameters_bayesian(observed_data, n_calls=100):
#     """使用贝叶斯优化校准作物参数"""
#
#     # 定义参数空间
#     param_space = [
#         Real(600, 1200, name='TSUM1'),  # 播种到开花的积温
#         Real(800, 1500, name='TSUM2'),  # 开花到成熟的积温
#         Real(20, 50, name='SPAN'),  # 生命跨度
#         Real(0.5, 0.8, name='CVL'),  # 叶片转化效率
#         Real(0.6, 0.9, name='CVO'),  # 储藏器官转化效率
#         Real(1.5, 2.5, name='Q10')  # 温度反应系数
#     ]
#
#     print("开始贝叶斯优化参数校准...")
#
#     # 创建进度条
#     pbar = tqdm(total=n_calls)
#
#     @use_named_args(param_space)
#     def objective_with_progress(**params):
#         error = objective_function_bayesian(**params)
#         pbar.update(1)
#         pbar.set_description(f"当前误差: {error:.6f}")
#         return error
#
#     # 执行贝叶斯优化
#     result = gp_minimize(
#         func=objective_with_progress,
#         dimensions=param_space,
#         n_calls=n_calls,
#         random_state=42,
#         verbose=True
#     )
#
#     # 关闭进度条
#     pbar.close()
#
#     # if result.success:
#     #     print("贝叶斯优化参数校准成功!")
#     # else:
#     #     print("贝叶斯优化完成!")
#
#     # 提取优化结果
#     optimized_params = result.x
#     final_error = result.fun
#
#     # 显示优化结果
#     param_names = ['TSUM1', 'TSUM2', 'SPAN', 'CVL', 'CVO', 'Q10']
#     print("\n优化后的参数:")
#     for name, value in zip(param_names, optimized_params):
#         print(f"{name}: {value:.3f}")
#     print(f"最终误差: {final_error:.6f}")
#
#     # 创建参数字典
#     params_dict = dict(zip(param_names, optimized_params))
#
#     return params_dict


def objective_function_bayesian(**params):
    """
    Objective function for Bayesian optimization
    """
    # 将参数映射到作物参数，添加边界检查
    # crop_parameters = {
    #     'TSUM1': max(400, min(1000, params['TSUM1'])),
    #     'TSUM2': max(400, min(1000, params['TSUM2'])),
    #     'SPAN': max(50, min(55, params['SPAN'])),
    #     'CVL': max(0.7, min(0.8, params['CVL'])),
    #     'CVO': max(0.6, min(0.7, params['CVO'])),
    #     'Q10': max(2.0, min(2.2, params['Q10']))
    # }

    crop_parameters = {
        'TSUM1': int(max(800, min(1500, params['TSUM1']))),
        'TSUM2': int(max(600, min(1300, params['TSUM2']))),

        # 保留 1 位小数
        'SPAN': round(max(35, min(50, params['SPAN'])), 1),
        'Q10': round(max(2.0, min(2.2, params['Q10'])), 1),

        # 保留 3 位小数
        'CVL': round(max(0.7, min(0.9, params['CVL'])), 3),
        'CVO': round(max(0.6, min(0.9, params['CVO'])), 3),
    }

    # 检查参数是否合理
    for key, value in crop_parameters.items():
        if value <= 0:
            print(f"警告: {key} 参数为 {value}，可能导致除以零错误")
            return 1e6


    # # 设置合理的出苗积温（典型值范围）
    # if crop_parameters.get('TSUMEM', 0) == 0:
    #     print("警告: TSUMEM为0，设置为默认值85度日")
    #     crop_parameters['TSUMEM'] = 85.0  # 典型水稻出苗积温

    total_error = 0
    successful_runs = 0

    # 存储每个站点的详细结果
    site_results = []

    print(f"\n当前参数: {crop_parameters}")
    print("站点对比结果:")
    print("-" * 80)
    print(f"{'站点':<10} {'开花期(模拟/实测)':<20} {'成熟期(模拟/实测)':<20} {'产量(模拟/实测)':<20} {'站点误差':<10}")
    print("-" * 80)

    for site, data in observed_data.items():
        result = run_simulation_and_extract(
            data['location'],
            # data['sowing_date'],
            data['emergence_date'],
            crop_parameters
        )

        if result and result['flowering_das'] and result['maturity_das']:
            # 计算生育期误差 (天数差异)
            # flowering_error = (result['flowering_das'] - data['flowering_das']) ** 2
            # maturity_error = (result['maturity_das'] - data['maturity_das']) ** 2
            flowering_error = abs((result['flowering_das'] - data['flowering_das'])/data['flowering_das'])
            maturity_error = abs((result['maturity_das'] - data['maturity_das'])/data['maturity_das'])
            # 计算产量误差 (相对误差)
            # yield_error = ((result['yield'] - data['observed_yield']) / data['observed_yield']) ** 2
            yield_error = abs((result['yield'] - data['observed_yield']) / data['observed_yield'])

            # 加权总和
            site_error = 0.3 * flowering_error + 0.3 * maturity_error + 0.4 * yield_error
            total_error += site_error
            successful_runs += 1

            # 记录站点结果
            site_result = {
                'site': site,
                'flowering_sim': result['flowering_das'],
                'flowering_obs': data['flowering_das'],
                'maturity_sim': result['maturity_das'],
                'maturity_obs': data['maturity_das'],
                'yield_sim': result['yield'],
                'yield_obs': data['observed_yield'],
                'site_error': site_error
            }
            site_results.append(site_result)

            # 打印当前站点结果
            print(f"{site:<10} {result['flowering_das']}/{data['flowering_das']:<18} "
                  f"{result['maturity_das']}/{data['maturity_das']:<18} "
                  f"{result['yield']:.0f}/{data['observed_yield']:.0f}<18 "
                  f"{site_error:.4f}")
        else:
            print(f"{site:<10} {'模拟失败':<20} {'模拟失败':<20} {'模拟失败':<20} {'N/A':<10}")

    # 如果没有成功的运行，返回一个大误差
    if successful_runs == 0:
        print("所有站点模拟失败!")
        return 1e6

    # 平均误差
    avg_error = total_error / successful_runs
    print(f"\n平均误差: {avg_error:.6f}")
    print("=" * 80)

    return avg_error, site_results


def calibrate_parameters_bayesian(observed_data, n_calls=100):
    """parameter space for Bayesian optimization"""

    # 定义参数空间
    param_space = [
        Real(800, 1500, name='TSUM1'),  # 播种到开花的积温
        Real(600, 1300, name='TSUM2'),  # 开花到成熟的积温
        Real(35, 50, name='SPAN'),  # 生命跨度
        Real(0.7, 0.9, name='CVL'),  # 叶片转化效率
        Real(0.6, 0.9, name='CVO'),  # 储藏器官转化效率
        Real(2, 2.2, name='Q10')  # 温度反应系数
    ]

    print("开始贝叶斯优化参数校准...")
    print(f"观测数据包含 {len(observed_data)} 个站点")

    # 创建进度条
    pbar = tqdm(total=n_calls)

    # 存储所有迭代的历史记录
    history = []

    @use_named_args(param_space)
    def objective_with_progress(**params):
        error, site_result = objective_function_bayesian(**params)

        # 记录历史
        history.append({
            'params': params.copy(),
            'error': error,
            'site_result': site_result.copy(),
        })

        pbar.update(1)
        pbar.set_description(f"当前误差: {error:.6f}")
        return error

    # 执行贝叶斯优化
    result = gp_minimize(
        func=objective_with_progress,
        dimensions=param_space,
        n_calls=n_calls,
        random_state=42,
        verbose=True
    )

    # 关闭进度条
    pbar.close()

    # 保存历史记录到文件
    history_df = pd.DataFrame(history)
    history_df.to_csv('bayesian_optimization_history.csv', index=False)
    print("优化历史已保存到 bayesian_optimization_history.csv")

    # if result.success:
    #     print("贝叶斯优化参数校准成功!")
    # else:
    #     print("贝叶斯优化完成!")

    # 提取优化结果
    optimized_params = result.x
    final_error = result.fun

    # 显示优化结果
    param_names = ['TSUM1', 'TSUM2', 'SPAN', 'CVL', 'CVO', 'Q10']
    print("\n优化后的参数:")
    for name, value in zip(param_names, optimized_params):
        print(f"{name}: {value:.3f}")
    print(f"最终误差: {final_error:.6f}")

    # 创建参数字典
    params_dict = dict(zip(param_names, optimized_params))

    # 使用最优参数运行一次，显示最终对比
    print("\n" + "=" * 80)
    print("最终参数验证:")
    print("=" * 80)
    objective_function_bayesian(**params_dict)

    return params_dict




def validate_and_plot(optimized_params, observed_data):
    """Validate the optimization results and generate plots."""

    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    site_results = {}

    for idx, (site, data) in enumerate(observed_data.items()):
        # 使用优化参数运行模拟
        crop_params = {
            'TSUM1': optimized_params['TSUM1'],
            'TSUM2': optimized_params['TSUM2'],
            'SPAN': optimized_params['SPAN'],
            'CVL': optimized_params['CVL'],
            'CVO': optimized_params['CVO'],
            'Q10': optimized_params['Q10']
        }

        result = run_simulation_and_extract(
            data['location'], data['emergence_date'], crop_params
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
            axes[1, 0].plot(days, twso, label=f'{site}  the Total Weight Storage Organs', linestyle='-', linewidth=2)
            axes[1, 1].plot(days, dvs, label=f'{site} growing stages', linestyle='-', linewidth=2)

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

    print(" WOFOST parameters for rice")
    print("=" * 50)

    # 步骤1: 参数校准
    # optimized_params = calibrate_parameters(observed_data)
    optimized_params = calibrate_parameters_bayesian(observed_data, n_calls=100)

    if optimized_params is not None:
        # 步骤2: 验证结果
        validation_results = validate_and_plot(optimized_params, observed_data)

        # 步骤3: 保存优化后的参数
        param_dict = {
            'TSUM1': float(optimized_params['TSUM1']),
            'TSUM2': float(optimized_params['TSUM2']),
            'SPAN': float(optimized_params['SPAN']),
            'CVL': float(optimized_params['CVL']),
            'CVO': float(optimized_params['CVO']),
            'Q10': float(optimized_params['Q10'])
        }

        with open('optimized_rice_parameters.json', 'w') as f:
            json.dump(param_dict, f, indent=2)

        print(f"\n优化后的参数已保存到: optimized_rice_parameters.json")

    else:
        print("参数校准失败，请检查输入数据")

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
