import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

def visualize_data(df):
    plt.rcParams["font.sans-serif"] = ["SimHei"]  # 中文显示
    plt.rcParams["axes.unicode_minus"] = False

    # 1. 评分分布
    plt.figure(figsize=(10, 6))
    sns.histplot(df["rating"], bins=10, kde=True)
    plt.title("豆瓣Top250电影评分分布")
    plt.show()

    # 2. 评价人数 vs 评分
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x="rating_num", y="rating", data=df)
    plt.title("评价人数与评分关系")
    plt.show()

    # 3. 国家/地区分布
    plt.figure(figsize=(12, 6))
    top_countries = df["country"].value_counts().head(10)
    sns.barplot(x=top_countries.values, y=top_countries.index)
    plt.title("电影数量Top10国家/地区")
    plt.show()

    # 4. 类型词云
    wordcloud = WordCloud(width=800, height=400, background_color="white").generate(" ".join(df["genre"]))
    plt.figure(figsize=(12, 6))
    plt.imshow(wordcloud, interpolation="bilinear")
    plt.axis("off")
    plt.title("电影类型词云")
    plt.show()