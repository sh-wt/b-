#通过B站ip连接下载番剧
import re
import json
import time
import requests
from moviepy import *
from jsonpath import jsonpath
from fake_useragent import FakeUserAgent

class IpDownload:
    def __init__(self):
        #下面均填入你网址下的信息
        self.headers = {
            'user-agent': FakeUserAgent().random,
            'Accept': "",
            'accept-encoding': "",
            'Cookie': "",
            'Referer': ""
        }

    # 获取数据的函数：
    def get_data(self, url_link):
        response = requests.get(url_link, headers=self.headers)
        goal_re = r'"@type":"VideoObject","position":.*?,"name":"(.*?)","url"'
        video_name = re.findall(goal_re, response.text)[0]
        goal_re = r'(ep|ss)(\d+)?'
        num = re.findall(goal_re, url_link)[0]

        data_dict = {
            'name': video_name,
            'num': num
        }

        return data_dict


    # 获取视频、音频连接并下载
    def get_url(self, data_dict):
        url_1 = f"https://api.bilibili.com/pgc/view/web/season?ep_id={data_dict.get('num')[1]}"
        response_1 = requests.get(url_1, headers=self.headers)
        response_1_json = json.loads(response_1.text)
        episodes_list = jsonpath(response_1_json, '$..episodes[*]')
        new_episodes_list = []
        for episodes in episodes_list:
            episodes_dict = {
                'aid': episodes.get('aid'),
                'cid': episodes.get('cid'),
                'ep_id': episodes.get('ep_id'),
                'show_title': episodes.get('show_title')
            }
            new_episodes_list.append(episodes_dict)

        return new_episodes_list

    # 下载并合并视频
    def download_merge(self, new_episodes_list, data_dict, end=6):
        for datas in new_episodes_list[0:end:1]:
            url_2 = 'https://api.bilibili.com/pgc/player/web/v2/playurl'
            params = {
                "support_multi_audio": "true",
                'avid': datas.get('aid'),
                'cid': datas.get('cid'),
                "qn": "0",
                "fnver": "0",
                "fnval": "4048",
                "fourk": "1",
                "gaia_source": "",
                "from_client": "BROWSER",
                'ep_id': datas.get('ep_id'),
            }
            response_2 = requests.get(url_2, headers=self.headers, params=params)
            response_2_json = json.loads(response_2.text)
            if response_2.status_code == 200:
                video_url = jsonpath(response_2_json, '$.result.video_info.dash.video[0].baseUrl')
                if video_url is False:
                    print(f'找不到视频链接:{datas.get("show_title")}')
                    continue
                else:
                    print('==========开始下载视频文件==========')
                    video = requests.get(video_url, headers=self.headers, stream=True)
                    with open('video.mp4', mode='wb') as file:
                        file.write(video.content)

                time.sleep(3)

                audio_url = jsonpath(response_2_json, '$.result.video_info.dash.audio[0].baseUrl')
                if audio_url is False:
                    print(f'找不到音频链接:{datas.get("show_title")}')
                    continue
                else:
                    print('==========开始下载音频文件==========')
                    audio = requests.get(audio_url, headers=self.headers, stream=True)
                    with open('audio.mp3', mode='wb') as file:
                        file.write(audio.content)

            # 读取视频文件和音频文件
            video_clip = VideoFileClip('video.mp4')
            audio_clip = AudioFileClip("audio.mp3")

            # 给视频添加音频文件
            video_clip = video_clip.with_audio(audio_clip)

            # 导出合并后的结果
            video_clip.write_videofile(f"D:/b站番剧/{data_dict.get('name')}/{datas.get('show_title')}.mp4")

            print(f"视频和音频已成功合并为 {datas.get('show_title')}")

            time.sleep(3)


