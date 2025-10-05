#逻辑处理
import os
from bilibili_ip.b_ip import IpDownload
from bilibili_simu.b_simu import video_download


def download(url_link,way, end=6):
    try:
        data_dict = IpDownload().get_data(url_link)
        new_episodes_list = IpDownload().get_url(data_dict)

        # 判断是否存在该文件和创建
        if not os.path.exists(f'D:/b站番剧/{data_dict.get("name")}'):
            os.makedirs(f'D:/b站番剧/{data_dict.get("name")}')

        #判断end是否超出最大集数
        if end > len(new_episodes_list):
            print(f"您的意思是全部下载吗，后面将下载{len(new_episodes_list)}集")
            end = len(new_episodes_list)
        else:
            print(f"将下载{end}集")

        if way == '0':
            IpDownload().download_merge(new_episodes_list, data_dict, end=end)
        elif way == '1':
            video_download(data_dict, end)

    except Exception as e:
        print(e)


if __name__ == '__main__':
    url = input("请输入您要下载的b站番剧连接：")
    end_episodes = int(input("请输入您要下载的集数："))
    download_way = input("请输入你要用的方法（0：通过ip；1：通过自动化）：")
    download(url, download_way, end_episodes)
