#!/usr/bin/env python3
import json

print("✅ JSON文件内容验证:")
with open('web/douban_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
print(f'📊 总电影数: {data["total_movies"]}')
print(f'📈 平均评分: {data["avg_rating"]}')
print(f'🌍 主要地区: {data["main_region"]}')