import requests
from lxml import etree
import time
import re
import json
import os
import csv

from DrissionPage import ChromiumPage
page = ChromiumPage()

# 全局集合，记录已处理文章 id
processed_ids = set()
csv_file = "rumor_data.csv"

def spider():
    page.listen.start('vp.fact.qq.com/api/')  # 只启动一次
    page.get('https://vp.fact.qq.com/home')
    result = page.listen.wait(timeout=5)  # 等待5秒
    # print(result.response.body)
    save_api_data_to_csv(result.response.body)
    for i in range(800):
        # 监听所有请求
        # 滚动到底部，触发加载
        # 定位滚动容器元素
        scroll_div = page.ele('#scrollableDiv')
        page.run_js('arguments[0].scrollTop = arguments[0].scrollHeight', scroll_div)
        page.scroll.to_bottom()
        page.wait(1)
        result = page.listen.wait(timeout=5)  # 等待5秒

        # print(result.response.body)   # 查看返回的 JSON 数据
        # html = result.html
        # extract_and_save(html)
        save_api_data_to_csv(result.response.body)
    
    

def save_api_data_to_csv(api_data, csv_file="rumor_data.csv", processed_ids=None):
    """从 API 返回的 dict 中提取文章列表，保存到 CSV"""
    if api_data.get('code') != 0:
        print(f"API 错误: {api_data.get('msg')}")
        return
    articles = api_data.get('data', {}).get('list', [])
    if not articles:
        print("没有文章数据")
        return

    new_rows = []
    for art in articles:
        aid = art.get("id")
        if processed_ids is not None and aid in processed_ids:
            continue
        if processed_ids is not None:
            processed_ids.add(aid)
        row = {
            "id": aid,
            "title": art.get("title", "").strip(),
            "date": art.get("date", ""),
            "result": art.get("result", ""),
            "explain": art.get("explain", ""),
            "tag": ",".join(art.get("tag", [])),
            "author": art.get("author", ""),
            "abstract": art.get("abstract", "").strip()
        }
        new_rows.append(row)

    if not new_rows:
        print("没有新数据")
        return

    import os, csv
    file_exists = os.path.isfile(csv_file)
    with open(csv_file, "a", newline='', encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "title", "date", "result", "explain", "tag", "author", "abstract"])
        if not file_exists:
            writer.writeheader()
        writer.writerows(new_rows)
    print(f"新增 {len(new_rows)} 条")
    
if __name__ == "__main__":
    spider()
