import datetime
import time
import requests
import json

### 用于获取湖北省荆门市植物工厂室外气象站的数据

year = int(input("请输入年："))
month = int(input("请输入月："))
# 组合日期
d1 = str(datetime.date(year, month, 1)) + " 00:00:00"
d2 = (
    str(
        datetime.date(year + int(month / 12), (month % 12) + 1, 1)
        - datetime.timedelta(days=1)
    )
    + " 23:59:59"
)
print("查询的时间范围:[", d1, "] ~ [", d2, "]")
# 日期 -> 时间对象 -> 时间戳(毫秒)
t1 = time.strptime(d1, "%Y-%m-%d %H:%M:%S")
t2 = time.strptime(d2, "%Y-%m-%d %H:%M:%S")
payload = {
    "start": int(time.mktime(t1) * 1000),
    "end": int(time.mktime(t2) * 1000),
}
print("发送json：", payload)
res = requests.post(
    url="https://tb.dev.maimaiag.com/api/dbquery/api/sqlFunction/653f7933fbf3f0b3a5b5308b/exec",
    json=payload,
)
print("http响应码为：", res.status_code)
if res.status_code == 200:
    print("开始写入文件")
    # filename = "D:/Mia/res_" + str(year)+str(month) +".json"

    # ### 新增代码，设置文件位置
    import os
    import pandas as pd
    current_folder = os.path.dirname(os.path.abspath(__file__))
    filename = os.path.join(current_folder, "res_" +str(year)+str(month) +".json")

    # file = open("D:/Mia/res_202311.json", "w")
    file = open(filename, "w")
    file.write(res.text)
    file.close()
    print("写入完成，请在目录下打开res.json文件")
