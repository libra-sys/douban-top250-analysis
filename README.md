# 豆瓣电影Top250数据分析系统

## 项目简介

这是一个功能强大的豆瓣电影Top250数据分析系统，能够自动爬取豆瓣电影Top250数据，进行数据清洗和预处理，并通过多种可视化图表展示分析结果。

## 核心功能

- 🤖 **自动数据爬取**：定时爬取豆瓣电影Top250数据，无需人工干预
- 📊 **丰富的可视化图表**：包括评分分布、年代分布、国家/地区分布、类型词云等多种图表
- 🎨 **交互式数据大屏**：美观的Web界面，实时展示数据分析结果
- 🔄 **定时任务调度**：支持设置定时爬取任务，保持数据的实时性
- 📈 **数据统计分析**：提供详细的数据统计报告，洞察电影趋势

## 技术栈

- **后端**：Python、PHP
- **前端**：HTML、CSS、JavaScript、ECharts
- **数据处理**：Pandas、Matplotlib、WordCloud
- **任务调度**：Schedule库
- **Web框架**：原生Web技术

## 项目结构

```
douban-top250-analysis/
├── web/                 # Web界面
│   ├── api/             # API接口
│   ├── dashboard.html   # 数据大屏
│   ├── dashboard.js     # 图表渲染
│   └── index.html       # 主页面
├── 1.py                 # 核心爬虫和分析脚本
├── scheduler.py         # 定时任务调度
├── convert_to_word.py   # Markdown转Word工具
└── README.md            # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install requests beautifulsoup4 pandas matplotlib seaborn wordcloud schedule
```

### 2. 启动系统

运行 `start_system.bat` 启动完整系统，或执行以下步骤：

1. 运行爬虫脚本获取数据：
   ```bash
   python 1.py
   ```

2. 启动定时任务调度：
   ```bash
   python scheduler.py
   ```

3. 启动本地Web服务器：
   ```bash
   python -m http.server 8000
   ```

4. 打开浏览器访问：`http://localhost:8000/web/index.html`

## 主要功能模块

### 数据爬取模块
- 自动爬取豆瓣电影Top250数据
- 支持异常处理和重试机制
- 数据清洗和标准化

### 可视化模块
- 评分分布直方图
- 电影年代分布
- 国家/地区分布饼图
- 评分与年份关系散点图
- 电影类型词云图

### 定时任务模块
- 每天凌晨2点自动爬取
- 每周日上午10点自动爬取
- 支持手动触发立即爬取

## 数据说明

系统生成的主要文件：
- `douban_top250_raw.csv` - 原始爬取数据
- `douban_top250_clean.csv` - 清洗后数据
- `douban_movie_analysis.png` - 综合分析图表
- `douban_movie_genre_analysis.png` - 类型分析图表
- `douban_genre_wordcloud.png` - 类型词云图

## 示例图表

### 评分分布
![评分分布](https://github.com/libra-sys/douban-top250-analysis/blob/master/douban_movie_analysis.png?raw=true)

### 电影类型词云
![类型词云](https://github.com/libra-sys/douban-top250-analysis/blob/master/douban_genre_wordcloud.png?raw=true)

## 贡献指南

欢迎贡献代码、提交问题或提出建议！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 致谢

- [豆瓣电影](https://movie.douban.com/) - 提供电影数据
- [ECharts](https://echarts.apache.org/) - 提供可视化图表
- [Python](https://www.python.org/) - 核心编程语言

---

**开始探索豆瓣电影Top250的精彩世界吧！** 🎬