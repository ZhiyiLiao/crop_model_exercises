# -*- coding: utf-8 -*-
# ###  Y/M/D 2023/11/27_Mia_lzy
### LAI assimilation (Enkf)

from pcse.base import parameter_providers
from pcse.fileinput import CABOFileReader
from pcse.models import Wofost71_WLP_FD
# from pcse.util import WOFOST71SiteDataProvider
import pcse
import pandas as pd
import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt
from pcse.models import Wofost72_WLP_FD, Wofost81_NWLP_MLWB_CNB, Wofost72_PP, Wofost81_NWLP_CWB_CNB
from pcse.base import ParameterProvider
from pcse.input import YAMLCropDataProvider
from pcse.input import WOFOST72SiteDataProvider, WOFOST73SiteDataProvider
from pcse.input import NASAPowerWeatherDataProvider
import json
from datetime import date, timedelta
from pcse.input import CSVWeatherDataProvider
from pcse.fileinput import YAMLCropDataProvider
import os
import sys
import copy
import datetime as dt
import matplotlib
from pcse.models import Wofost72_WLP_CWB

# setting font
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

## create_agromanagement
def create_agromanagement(start_date):
    '''
    :param start_date: sowing_date or emergence_date
    :return:
    '''
    """创建农业管理数据，包含播种事件"""
    # start_date_str = start_date.strftime('%Y-%m-%d')
    # date = start_date - timedelta(days=1)
    # date_str = date.strftime('%Y-%m-%d')
    agromanagement = {
        'Version': 1,
        'AgroManagement': [{
            start_date: {
                # 'date': start_date - timedelta(days=1),
                'CropCalendar': {
                    'crop_name': 'rice',
                    # 'variety_name': 'Rice_IR64616H_WS', ####rice_irri生态型
                    # 'variety_name': 'Rice_501',  #### rice_eu生态型
                    'variety_name': 'Rice_IR72',  #### rice_eu生态型
                    'crop_start_date': start_date,
                    # 'crop_start_type': 'sowing',
                    'crop_start_type': 'emergence',
                    # 'crop_end_date': start_date + timedelta(days=365),
                    'crop_end_date': start_date + timedelta(days=180),
                    # 'crop_end_type': 'harvest',
                    'crop_end_type': 'maturity',
                    'max_duration': 180
                },
                'TimedEvents': None,
                'StateEvents': None
            }}]
    }

    return agromanagement


def create_agromanagement_with_irrigation(start_date, irrigation_schedule=None, fertilization_schedule=None):
    """create_agromanagement_with_irrigation"""

    # rice irrigation
    if irrigation_schedule is None:
        irrigation_schedule = [
            {'days_after_sowing': 0, 'amount': 0.45, 'efficiency': 0.7, 'name': '泡田'},  # 泡田
            {'days_after_sowing': 10, 'amount': 0.3, 'efficiency': 0.7, 'name': '返青期灌溉'},
            {'days_after_sowing': 25, 'amount': 0.3, 'efficiency': 0.7, 'name': '分蘖期灌溉'},
            {'days_after_sowing': 50, 'amount': 0.3, 'efficiency': 0.7, 'name': '拔节期灌溉'},
            {'days_after_sowing': 70, 'amount': 0.3, 'efficiency': 0.7, 'name': '抽穗期灌溉'},
            {'days_after_sowing': 90, 'amount': 0.2, 'efficiency': 0.7, 'name': '灌浆期灌溉'},
        ]

        # irrigation_schedule = [
        #     {'days_after_sowing': 0, 'amount': 0, 'efficiency': 0.7, 'name': '泡田'},  # 泡田
        #     {'days_after_sowing': 10, 'amount': 0, 'efficiency': 0.7, 'name': '返青期灌溉'},
        #     {'days_after_sowing': 25, 'amount': 0, 'efficiency': 0.7, 'name': '分蘖期灌溉'},
        #     {'days_after_sowing': 50, 'amount': 0, 'efficiency': 0.7, 'name': '拔节期灌溉'},
        #     {'days_after_sowing': 70, 'amount': 0, 'efficiency': 0.7, 'name': '抽穗期灌溉'},
        #     {'days_after_sowing': 90, 'amount': 0, 'efficiency': 0.7, 'name': '灌浆期灌溉'},
        # ]


    # fertilization_schedule
    if fertilization_schedule is None:
        # 基于水稻生长阶段的典型灌溉计划
        fertilization_schedule = [
            {'days_after_sowing': 25, 'N_amount': 60, 'N_recovery': 0.7},
            {'days_after_sowing': 50, 'N_amount': 45, 'N_recovery': 0.7},
            {'days_after_sowing': 70, 'N_amount': 75, 'N_recovery': 0.7},
            {'days_after_sowing': 90, 'N_amount': 15, 'N_recovery': 0.7},
        ]

    # irrigation
    timed_events = []
    for irrigation in irrigation_schedule:
        event_date = start_date + timedelta(days=irrigation['days_after_sowing'])
        amount = irrigation['amount']
        efficiency = irrigation['efficiency']
        timed_events.append({
            event_date: {'amount': amount, 'efficiency': efficiency},
        })

    # fertilization
    timed_events_fer = []
    for fertilization in fertilization_schedule:
        event_date = start_date + timedelta(days=fertilization['days_after_sowing'])
        N_amount = fertilization['N_amount']
        N_recovery = fertilization['N_recovery']
        timed_events_fer.append({
            event_date: {'N_amount': N_amount, 'N_recovery': N_recovery},
        })

    start_date_str = str(start_date)
    end_date = start_date + timedelta(days=180)

    agromanagement = {
        'Version': 1,
        'AgroManagement': [{
            start_date: {
                # 'date': start_date - timedelta(days=1),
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
                    # 'crop_end_type': 'harvest',
                    'crop_end_type': 'maturity',
                    'max_duration': 180
                },
                # 'TimedEvents': None,
                'StateEvents': None,
                # 'TimedEvents': timed_events,
                'TimedEvents': [{
                    'event_signal': 'irrigate',
                    'name': 'Timed irrigation events',
                    'comment': 'All irrigation amounts in cm',
                    'events_table': timed_events,
                },

                    {'event_signal': 'apply_n',
                     'name': 'Timed N application table',
                     'comment': 'All fertilizer amounts in kg / ha',
                     'events_table': timed_events_fer,
                }],
                # 'StateEvents': [{
                #     'event_signal': 'apply_n',
                #     'event_state': 'DVS',
                #     'zero_condition': 'rising',
                #     'name': 'DVS - based N application table',
                #     'comment': 'all fertilizer amounts in kg / ha',
                #     'events_table':
                #         [{
                #          '0.0': {'N_amount': 60, 'N_recovery': 0.7},
                #          '0.3': {'N_amount': 45, 'N_recovery': 0.7},
                #          '0.65': {'N_amount': 75, 'N_recovery': 0.7},
                #          '1.0': {'N_amount': 15, 'N_recovery': 0.7},
                #         }],
                #     }],
            },
        },
            # {
            #     end_date: {},
            # }
        ]
    }
    return agromanagement




def setup_base_model(location, start_date, obs_lai, crop_parameters=None):
    """setup_base_model"""

    # NASA weather data
    lat, lon = location
    weatherdata = NASAPowerWeatherDataProvider(latitude=lat, longitude=lon)

    # weatherdata = CSVWeatherDataProvider(
    #     'hangzhou_final.csv'   ### 有日照时数数据，pcse模型自动将日照时数换算成太阳辐射，其中 AngstromA = 0.18; AngstromB = 0.55两个参数可以自己设置修改。
    # )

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
    # # 提取气象数据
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

    ### setting your own crop parameters
    # parameters.set_override('TSUM1', 1410)
    # parameters.set_override('TSUM2', 1060)
    # parameters.set_override('SPAN', 35)
    # parameters.set_override('Q10', 2)
    # parameters.set_override('CVL', 0.754)
    # parameters.set_override('CVO', 0.904)

    parameters.set_override('TSUM1', 1357.580090802163)
    parameters.set_override('TSUM2', 728.4043529063147)
    parameters.set_override('SPAN', 46.69536500409154)
    parameters.set_override('Q10', 2.019994983163601)
    parameters.set_override('CVL', 0.8193700315892974)
    parameters.set_override('CVO', 0.7337498258560774)

    # parameters.set_override('TSUM1', 1357)
    # parameters.set_override('TSUM2', 728)
    # parameters.set_override('SPAN', 46.7)
    # parameters.set_override('Q10', 2)
    # parameters.set_override('CVL', 0.819)
    # parameters.set_override('CVO', 0.734)


    # # 如果提供了自定义作物参数，则更新
    # if crop_parameters:
    #     for key, value in crop_parameters.items():
    #         parameters.set(key, value)

    # create agromanagement
    agromanagement = create_agromanagement(start_date)
    # agromanagement = create_agromanagement_with_irrigation(start_date)

    # Initialize the model
    wofost = Wofost72_PP(parameters, weatherdata, agromanagement)
    # wofost = Wofost72_WLP_FD(parameters, weatherdata, agromanagement)
    # wofost = Wofost81_NWLP_CWB_CNB(parameters, weatherdata, agromanagement)
    # 注册覆写函数
    # wofost.set_variable_override("LAI", lai_override)

    wofost.run_till_terminate()
    output = wofost.get_output()
    output2 = pd.DataFrame(output)
    output2.to_csv("results.csv")
    # df = pd.DataFrame(wofost.get_output()).set_index("day")
    output3 = pd.DataFrame(output).set_index("day")

    fig, axes = plt.subplots(nrows=1, ncols=1, figsize=(16, 6), sharex=True)
    output3["LAI"].plot(ax=axes, label="leaf area index")
    axes.errorbar(obs_lai['date2'], obs_lai['lai'], yerr=obs_lai["std_lai"], fmt="o")
    axes.set_title("Leaf area index")
    fig.autofmt_xdate()

    ensemble_size = 50
    np.random.seed(10000)

    override_parameters = {}
    # Initial conditions
    override_parameters["TDWI"] = np.random.normal(150., 50., (ensemble_size))
    # parameters
    override_parameters["SPAN"] = np.random.normal(31, 3, (ensemble_size))
    fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(12, 8), sharey=True)
    # Show the sample that was drawn
    for ax, (par, distr) in zip(axes.flatten(), override_parameters.items()):
        ax.hist(distr)
        ax.set_title(par)

    ensemble = []
    for i in range(ensemble_size):
        p = copy.deepcopy(parameters)
        for par, distr in override_parameters.items():
            p.set_override(par, distr[i])
        member = Wofost72_WLP_CWB(p, weatherdata, agromanagement)
        ensemble.append(member)

    # ##################
    # ### results before assimilation ###
    # ##################
    # for member in ensemble:
    #     member.run_till_terminate()
    # # pd.DataFrame(member.get_output()).to_csv('output_LAI2.csv')
    # pd.DataFrame(ensemble[-1].get_output()).to_csv('output_LAI000.csv')



    show_output = True

    observations_for_DA = [(d, {"LAI": (lai, errlai)}) for d, lai, errlai, in
                           zip(obs_lai["date2"], obs_lai["lai"], obs_lai['std_lai'])]
    day, obs = observations_for_DA.pop(0)
    for member in ensemble:
        member.run_till(day)
    print("Ensemble now at day %s" % member.day)
    print("%s observations left!" % len(observations_for_DA))

    variables_for_DA = ["LAI"]
    collected_states = []
    for member in ensemble:
        t = {}
        for state in variables_for_DA:
            t[state] = member.get_variable(state)
        collected_states.append(t)
    df_A = pd.DataFrame(collected_states)
    A = np.matrix(df_A).T

    # Show first 5 rows if output
    df_A.head(5) if show_output else None

    P_e = np.matrix(df_A.cov())
    df_A.cov() if show_output else None

    perturbed_obs = []
    for state in variables_for_DA:
        (value, std) = obs[state]
        d = np.random.normal(value, std, (ensemble_size))
        perturbed_obs.append(d)
    df_perturbed_obs = pd.DataFrame(perturbed_obs).T
    df_perturbed_obs.columns = variables_for_DA
    D = np.matrix(df_perturbed_obs).T
    R_e = np.matrix(df_perturbed_obs.cov())

    # Show first 5 rows of perturbed observations if output
    df_perturbed_obs.head(5) if show_output else None

    # Here we compute the Kalman gain
    H = np.identity(len(obs))
    K1 = P_e * (H.T)
    K2 = (H * P_e) * H.T
    K = K1 * ((K2 + R_e).I)
    K if show_output else None

    # Here we compute the analysed states
    Aa = A + K * (D - (H * A))
    df_Aa = pd.DataFrame(Aa.T, columns=variables_for_DA)
    df_Aa.head(5) if show_output else None



    ##################
    ### results after assimilation ###
    ##################
    for member, new_states in zip(ensemble, df_Aa.itertuples()):
        r1 = member.set_variable("LAI", new_states.LAI)
        # r2 = member.set_variable("SM", new_states.SM)

    for member in ensemble:
        member.run_till_terminate()

    results = [pd.DataFrame(member.get_output()).set_index("day") for member in ensemble]

    # pd.DataFrame(member.get_output()).to_csv('output_LAI2.csv')
    pd.DataFrame(ensemble[-1].get_output()).to_csv('output_LAI3.csv')

    fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(16, 16), sharex=True)
    for member_df in results:
        member_df["LAI"].plot(style="k:", ax=axes[0])
        member_df["SM"].plot(style="k:", ax=axes[1])
    axes[0].errorbar(obs_lai['date2'], obs_lai['lai'], yerr=obs_lai['std_lai'], fmt="o")
    # axes[1].errorbar(dates_of_observation, observed_sm, yerr=std_sm, fmt="o")
    axes[0].set_title("Leaf area index")
    # axes[1].set_title("Volumetric soil moisture")
    fig.autofmt_xdate()
    if observations_for_DA:
        msg = f"Note: {len(observations_for_DA)} observations left, the graphs will not show all EnKF updates."
        plt.text(0.02, 0.9, msg, horizontalalignment='left', transform=axes[0].transAxes)
        msg = "You need to rerun the notebook. See section 2.4.7"
        plt.text(0.02, 0.85, msg, horizontalalignment='left', transform=axes[0].transAxes)



    return wofost, parameters


def run_simulation_and_extract(location, start_date, obs_lai, crop_parameters=None):
    """Run the simulation and extract key growth stages and yield."""

    try:
        wofost, _ = setup_base_model(location, start_date, obs_lai, crop_parameters)

        # 运行到成熟
        wofost.run_till_terminate()
        output = wofost.get_output()
        output2 = pd.DataFrame(output)
        output2.to_csv("results.csv")
        # df = pd.DataFrame(wofost.get_output()).set_index("day")
        # output3 = pd.DataFrame(output).set_index("day")


        #
        # fig, axes = plt.subplots(nrows=1, ncols=1, figsize=(16, 6), sharex=True)
        # output3["LAI"].plot(ax=axes, label="leaf area index")
        # axes.errorbar(obs_lai['date2'], obs_lai['lai'], yerr=obs_lai["std_lai"], fmt="o")
        # axes.set_title("Leaf area index")
        # fig.autofmt_xdate()






        if not output:
            return None


        # for day_data in output[-5:]:
        #     print(f"日期: {day_data['day']}, DVS: {day_data['DVS']:.2f}, TAGP: {day_data['TAGP']:.2f}, TWSO: {day_data['TWSO']:.2f}")

        # get flowering_date, maturity_date, final_yield
        flowering_date = None
        maturity_date = None
        final_yield = 0

        for day_data in output:
            # heading stage (DVS=1.0)
            if pd.isna(day_data['DVS']):
                # print("空")
                pass
            else:
                if day_data['DVS'] >= 1.0 and flowering_date is None:
                    flowering_date = day_data['day']

                # maturity stage (DVS=2.0)
                if day_data['DVS'] >= 2.0 and maturity_date is None:
                    maturity_date = day_data['day']
                    # final_yield = day_data['TWS0'] if hasattr(day_data, 'TWSO') else 0
                    # final_yield = day_data.get('TWSO', 0)
                    final_yield = day_data.get('TWSO', 0)/(1-0.14)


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


def validate_and_plot(observed_data, obs_lai):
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
            data['location'], data['emergence_date'], obs_lai, crop_parameters=None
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
            axes[0, 1].plot(days, tagp, label=f'{site} 生物量', linestyle='-', linewidth=2)
            axes[1, 0].plot(days, twso, label=f'{site} 籽粒重', linestyle='-', linewidth=2)
            axes[1, 1].plot(days, dvs, label=f'{site} 发育阶段', linestyle='-', linewidth=2)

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

    # plt.save('results.png')
    plt.savefig('results.png', dpi=300, bbox_inches='tight')
    plt.show()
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


    validation_results = validate_and_plot(observed_data, obs_lai)

    return validation_results






if __name__ == '__main__':
    current_folder = os.path.dirname(os.path.abspath(__file__))
    csv_file_path_para = os.path.join(current_folder, 'ee-chart_LAI.csv')
    data = pd.read_csv(csv_file_path_para, encoding='ANSI')

    # data = {
    #     "date": ["2002/7/4", "2002/7/8", "2002/7/12", "2002/7/16", "2002/7/20",
    #              "2002/7/24", "2002/7/28", "2002/8/5"],
    #     "x": [11, 16, 14, 16, 21, 7, 27, 67]  # LAI*10
    # }

    df = pd.DataFrame(data)

    # data format
    df["date"] = pd.to_datetime(df["date"])
    df["lai"] = df["x"] / 10
    df["date2"] = df["date"].dt.date
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["std_lai"] = df["x"] / 100
    df = df[df['year']==2021]
    df = df[(df['month']>=7)&(df['month']<=10)]

    # 设置为时间索引，方便按天查
    # obs_lai = df.set_index("date")["lai"]
    obs_lai = df





    ########################
    ############ observations ####
    ########################

    emergence_date1 = date(2021, 6, 25)
    flowering_date1 = date(2021, 8, 20)
    maturity_date1 = date(2021, 10, 10)
    emergence_date2 = date(2021, 6, 20)
    flowering_date2 = date(2021, 8, 25)
    maturity_date2 = date(2021, 10, 15)

    observed_data = {
        'site1': {
            # 'location': (38, 80),  ### 塔克拉玛干沙漠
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
            # 'location': (38, 80),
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
