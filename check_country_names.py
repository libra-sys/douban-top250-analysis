import pandas as pd

# 读取清洗后的数据
df = pd.read_csv('g:/pac/douban_top250_clean.csv')

# 计算包含不同名称的记录数
mainland_china_count = df['country'].str.contains('中国大陆').sum()
mainland_count = df['country'].str.contains('中国内地').sum()

print(f"包含\"中国大陆\"的记录数: {mainland_china_count}")
print(f"包含\"中国内地\"的记录数: {mainland_count}")

# 显示一些包含"中国内地"的电影
mainland_movies = df[df['country'].str.contains('中国内地')][['title', 'country']].head(10)
print("\n包含\"中国内地\"的电影样本:")
print(mainland_movies)