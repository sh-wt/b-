#根据连接和自动化操作下载番剧
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import json
from jsonpath import jsonpath
from fake_useragent import FakeUserAgent


def video_download(data_dict, end=6):
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')

    for i in range(end):
        headers = {
            "user-agent": FakeUserAgent().random,
            "referer": f"https://www.bilibili.com/bangumi/play/{data_dict.get('num')[0]}{int(data_dict.get('num')[1])+i}?"  #?后为你网页的对应的信息
        }

        url = f"https://api.bilibili.com/pgc/view/web/ep/list?ep_id={int(data_dict.get('num')[1])+i}"
        response_title = requests.get(url, headers=headers)
        response_json = json.loads(response_title.text)
        title = jsonpath(response_json, '$..episodes[*].show_title')[i+3]

        driver = webdriver.Chrome(options=options)
        driver.get(f"https://www.bilibili.com/bangumi/play/{data_dict.get('num')[0]}{int(data_dict.get('num')[1])+i}")

        time.sleep(8)
        video_url = driver.find_element(By.XPATH, "//div[@class='bpx-player-video-wrap']/video").get_attribute('src')

        response_video = requests.get(video_url, headers=headers)

        if response_video.status_code == 200:
            with open(f"D:/b站番剧/{data_dict.get('name')}/{title}.mp4", 'wb') as file:
                file.write(response_video.content)
        else:
            print(f"{title}请求失败")

        driver.close()