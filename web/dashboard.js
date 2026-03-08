/*
 * 豆瓣电影Top250数据管理系统 - 数据获取和更新相关功能
 * 负责处理数据的获取、缓存和更新功能，包括：
 * - 从API获取数据
 * - 本地数据备用机制
 * - 自动刷新数据
 * - 错误处理
 */
class DataManager {
    constructor() {
        this.apiUrl = 'douban_data.json'; // 静态JSON API地址
        this.refreshInterval = null;
        this.lastUpdateTime = null;
    }

    /*
     * 从API获取豆瓣电影数据
     * 尝试从静态JSON API获取数据，失败则使用本地备用数据
     */
    async fetchData() {
        try {
            console.log('正在请求数据...', this.apiUrl);
            const response = await fetch(this.apiUrl);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const contentType = response.headers.get('content-type');
            if (!contentType || !contentType.includes('application/json')) {
                // 如果返回的不是JSON，可能是PHP源代码，需要提示用户安装PHP服务器
                const text = await response.text();
                if (text.includes('<?php')) {
                    throw new Error('检测到PHP源代码，请安装PHP服务器环境');
                }
                throw new Error(`意外的响应格式: ${contentType}`);
            }
            
            const data = await response.json();
            console.log('数据获取成功:', data);
            return data;
        } catch (error) {
            console.error('获取数据失败:', error);
            
            // 如果是网络错误，尝试使用本地数据
            if (error.message.includes('fetch')) {
                console.log('尝试使用本地数据...');
                return this.loadLocalData();
            }
            
            return null;
        }
    }

    /*
     * 启动定时自动刷新数据功能
     * 在指定间隔后自动刷新所有数据
     */
    startAutoRefresh(intervalMinutes = 30) {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
        }
        
        this.refreshInterval = setInterval(() => {
            this.refreshAllData();
        }, intervalMinutes * 60 * 1000);
    }

    /**
     * 停止定时自动刷新数据功能
     */
    stopAutoRefresh() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
            this.refreshInterval = null;
        }
    }

    /*
     * 刷新所有数据并更新页面显示
     * 获取最新数据并更新页面上的所有组件
     */
    async refreshAllData() {
        console.log('开始刷新数据...');
        updateDataStatus('加载中...', 'loading');
        
        const data = await this.fetchData();
        
        if (data) {
            this.lastUpdateTime = new Date();
            updateOverviewCards(data);
            renderCharts(data);
            updateLastUpdateTime();
            updateDataStatus('已更新', 'success');
        } else {
            updateDataStatus('加载失败', 'error');
        }
    }

    /*
     * 加载本地备用数据
     * 当无法从API获取数据时，使用本地硬编码的数据作为备用方案
     */
    loadLocalData() {
        try {
            // 这里可以硬编码一些示例数据，或者从本地JSON文件加载
            const localData = {
                "total_movies": 248,
                "avg_rating": 8.94,
                "last_update": "2026-01-03 23:53:12",
                "main_region": "美国",
                "rating_distribution": {
                    "labels": ["8.0-8.5", "8.5-9.0", "9.0-9.5", "9.5-10.0"],
                    "values": [1, 142, 96, 9]
                },
                "decade_distribution": {
                    "labels": ["1920年代", "1930年代", "1940年代", "1950年代", "1960年代", "1970年代", "1980年代", "1990年代", "2000年代", "2010年代"],
                    "values": [1, 2, 3, 8, 15, 25, 35, 58, 65, 36]
                },
                "rating_trend": {
                    "points": [[1994, 9.7], [1993, 9.6], [1997, 9.5], [1994, 9.5], [2001, 9.4]],
                    "trend_line": [[1990, 8.5], [2000, 8.7], [2010, 8.9], [2020, 9.1]]
                },
                "genre_distribution": {
                    "labels": ["剧情", "动作", "喜剧", "爱情", "科幻", "犯罪", "惊悚", "动画"],
                    "values": [180, 85, 65, 60, 45, 40, 35, 25]
                },
                "country_distribution": [
                    {"name": "美国", "value": 120},
                    {"name": "中国内地", "value": 35},
                    {"name": "日本", "value": 25},
                    {"name": "英国", "value": 20},
                    {"name": "法国", "value": 15}
                ],
                "rating_interval": [
                    {"name": "7分以下", "value": 0},
                    {"name": "7-8分", "value": 0},
                    {"name": "8-9分", "value": 143},
                    {"name": "9分以上", "value": 105}
                ]
            };
            
            console.log('使用本地备用数据');
            return localData;
        } catch (error) {
            console.error('加载本地数据失败:', error);
            return null;
        }
    }
}

/*
 * 图表渲染类
 * 负责处理各种数据可视化图表的渲染
 */
class ChartRenderer {
    constructor() {
        this.charts = {};
    }

    /*
     * 渲染评分分布图
     * 使用ECharts库创建柱状图，显示电影的评分分布情况
     */
    renderRatingDistribution(data) {
        const chartDom = document.getElementById('rating-distribution-chart');
        const myChart = echarts.init(chartDom);
        
        const option = {
            backgroundColor: 'transparent',
            tooltip: {
                trigger: 'axis',
                axisPointer: {
                    type: 'shadow'
                },
                formatter: function(params) {
                    return `${params[0].axisValue}分: ${params[0].value}部`;
                }
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '3%',
                containLabel: true
            },
            xAxis: {
                type: 'category',
                data: data.rating_distribution.labels,
                axisLabel: {
                    color: '#95a5a6'
                },
                axisLine: {
                    lineStyle: {
                        color: '#34495e'
                    }
                }
            },
            yAxis: {
                type: 'value',
                axisLabel: {
                    color: '#95a5a6'
                },
                axisLine: {
                    lineStyle: {
                        color: '#34495e'
                    }
                },
                splitLine: {
                    lineStyle: {
                        color: '#34495e',
                        type: 'dashed'
                    }
                }
            },
            series: [
                {
                    name: '电影数量',
                    type: 'bar',
                    data: data.rating_distribution.values,
                    itemStyle: {
                        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                            { offset: 0, color: '#00d4ff' },
                            { offset: 1, color: '#0078d4' }
                        ])
                    },
                    emphasis: {
                        itemStyle: {
                            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                                { offset: 0, color: '#33e1ff' },
                                { offset: 1, color: '#0096ff' }
                            ])
                        }
                    }
                }
            ]
        };
        
        myChart.setOption(option);
        this.charts.ratingDistribution = myChart;
    }

    /**
     * 渲染年代分布图
     * 
     * 该方法使用ECharts库创建柱状图，显示电影的年代分布情况。
     * 
     * @param {Object} data - 包含电影数据的对象，需要包含decade_distribution属性
     */
    renderDecadeDistribution(data) {
        const chartDom = document.getElementById('decade-distribution-chart');
        const myChart = echarts.init(chartDom);
        
        const option = {
            backgroundColor: 'transparent',
            tooltip: {
                trigger: 'axis',
                axisPointer: {
                    type: 'shadow'
                },
                formatter: function(params) {
                    return `${params[0].axisValue}年代: ${params[0].value}部`;
                }
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '3%',
                containLabel: true
            },
            xAxis: {
                type: 'category',
                data: data.decade_distribution.labels,
                axisLabel: {
                    color: '#95a5a6'
                },
                axisLine: {
                    lineStyle: {
                        color: '#34495e'
                    }
                }
            },
            yAxis: {
                type: 'value',
                axisLabel: {
                    color: '#95a5a6'
                },
                axisLine: {
                    lineStyle: {
                        color: '#34495e'
                    }
                },
                splitLine: {
                    lineStyle: {
                        color: '#34495e',
                        type: 'dashed'
                    }
                }
            },
            series: [
                {
                    name: '电影数量',
                    type: 'bar',
                    data: data.decade_distribution.values,
                    itemStyle: {
                        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                            { offset: 0, color: '#66ff99' },
                            { offset: 1, color: '#00cc66' }
                        ])
                    },
                    emphasis: {
                        itemStyle: {
                            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                                { offset: 0, color: '#8dffbb' },
                                { offset: 1, color: '#33dd88' }
                            ])
                        }
                    }
                }
            ]
        };
        
        myChart.setOption(option);
        this.charts.decadeDistribution = myChart;
    }

    // 渲染评分趋势图
    renderRatingTrend(data) {
        const chartDom = document.getElementById('rating-trend-chart');
        const myChart = echarts.init(chartDom);
        
        const option = {
            backgroundColor: 'transparent',
            tooltip: {
                trigger: 'axis',
                axisPointer: {
                    type: 'cross'
                },
                formatter: function(params) {
                    const data = params[0];
                    return `年份: ${data.axisValue}<br/>评分: ${data.value.toFixed(2)}`;
                }
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '3%',
                containLabel: true
            },
            xAxis: {
                type: 'value',
                name: '年份',
                nameTextStyle: {
                    color: '#95a5a6'
                },
                axisLabel: {
                    color: '#95a5a6',
                    formatter: '{value}'
                },
                axisLine: {
                    lineStyle: {
                        color: '#34495e'
                    }
                }
            },
            yAxis: {
                type: 'value',
                name: '评分',
                nameTextStyle: {
                    color: '#95a5a6'
                },
                axisLabel: {
                    color: '#95a5a6',
                    formatter: '{value}'
                },
                axisLine: {
                    lineStyle: {
                        color: '#34495e'
                    }
                },
                splitLine: {
                    lineStyle: {
                        color: '#34495e',
                        type: 'dashed'
                    }
                }
            },
            series: [
                {
                    name: '评分',
                    type: 'scatter',
                    data: data.rating_trend.points,
                    symbolSize: 8,
                    itemStyle: {
                        color: new echarts.graphic.RadialGradient(0.5, 0.5, 0.5, [
                            { offset: 0, color: '#ffcc00' },
                            { offset: 1, color: '#ff9900' }
                        ])
                    }
                },
                {
                    name: '趋势线',
                    type: 'line',
                    data: data.rating_trend.trend_line,
                    smooth: true,
                    lineStyle: {
                        color: '#ff5555',
                        width: 2
                    },
                    symbol: 'none'
                }
            ]
        };
        
        myChart.setOption(option);
        this.charts.ratingTrend = myChart;
    }

    /*
     * 渲染电影类型云图
     * 使用ECharts的词云扩展创建交互式词云图，显示电影类型的分布情况
     */
    renderGenreCloud(data) {
        const chartDom = document.getElementById('genre-cloud-chart');
        const myChart = echarts.init(chartDom);
        
        // 准备词云数据
        const wordCloudData = data.genre_distribution.labels.map((label, index) => ({
            name: label,
            value: data.genre_distribution.values[index],
            textStyle: {
                color: this.getRandomColor(index)
            }
        }));
        
        const option = {
            backgroundColor: 'transparent',
            tooltip: {
                trigger: 'item',
                formatter: function(params) {
                    return `${params.name}: ${params.value}次`;
                }
            },
            series: [
                {
                    type: 'wordCloud',
                    shape: 'circle', // 圆形词云
                    left: 'center',
                    top: 'center',
                    width: '90%',
                    height: '90%',
                    right: null,
                    bottom: null,
                    sizeRange: [16, 80], // 文字大小范围
                    rotationRange: [-45, 45], // 旋转角度范围
                    rotationStep: 45,
                    gridSize: 8,
                    drawOutOfBound: false,
                    textStyle: {
                        fontFamily: '微软雅黑, sans-serif',
                        fontWeight: 'bold',
                        // 颜色
                        color: function () {
                            const colors = ['#ff6699', '#ff3366', '#ff8844', '#ffaa33', '#ff5566', '#ff7733', '#ff3355'];
                            return colors[Math.floor(Math.random() * colors.length)];
                        }
                    },
                    emphasis: {
                        textStyle: {
                            shadowBlur: 10,
                            shadowColor: '#333'
                        }
                    },
                    data: wordCloudData
                }
            ]
        };
        
        myChart.setOption(option);
        this.charts.genreCloud = myChart;
    }
    
    /*
     * 获取颜色列表中的颜色
     * 从预定义的颜色列表中获取颜色，使用索引参数来选择颜色
     */
    getRandomColor(index) {
        const colors = [
            '#ff6699', '#ff3366', '#ff8844', '#ffaa33', 
            '#ff5566', '#ff7733', '#ff3355', '#ff9966',
            '#ff4477', '#ff6655', '#ff2266', '#ff5577'
        ];
        return colors[index % colors.length];
    }

    // 渲染国家/地区分布图
    renderCountryDistribution(data) {
        const chartDom = document.getElementById('country-distribution-chart');
        const myChart = echarts.init(chartDom);
        
        const option = {
            backgroundColor: 'transparent',
            tooltip: {
                trigger: 'item',
                formatter: function(params) {
                    return `${params.name}: ${params.value}部 (${params.percent}%)`;
                }
            },
            series: [
                {
                    name: '国家/地区',
                    type: 'pie',
                    radius: ['30%', '70%'],
                    center: ['50%', '50%'],
                    avoidLabelOverlap: false,
                    itemStyle: {
                        borderRadius: 10,
                        borderColor: '#0a0e27',
                        borderWidth: 2
                    },
                    label: {
                        show: true,
                        position: 'outside',
                        color: '#95a5a6',
                        formatter: '{b}: {c}部'
                    },
                    emphasis: {
                        label: {
                            show: true,
                            fontSize: 14,
                            fontWeight: 'bold'
                        },
                        itemStyle: {
                            shadowBlur: 10,
                            shadowOffsetX: 0,
                            shadowColor: 'rgba(0, 0, 0, 0.5)'
                        }
                    },
                    data: data.country_distribution
                }
            ]
        };
        
        myChart.setOption(option);
        this.charts.countryDistribution = myChart;
    }

    // 渲染评分区间分布图
    renderRatingInterval(data) {
        const chartDom = document.getElementById('rating-interval-chart');
        const myChart = echarts.init(chartDom);
        
        const colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99'];
        
        const option = {
            backgroundColor: 'transparent',
            tooltip: {
                trigger: 'item',
                formatter: function(params) {
                    return `${params.name}: ${params.value}部 (${params.percent}%)`;
                }
            },
            series: [
                {
                    name: '评分区间',
                    type: 'pie',
                    radius: '70%',
                    center: ['50%', '50%'],
                    data: data.rating_interval,
                    itemStyle: {
                        borderRadius: 8,
                        borderColor: '#0a0e27',
                        borderWidth: 2
                    },
                    emphasis: {
                        itemStyle: {
                            shadowBlur: 10,
                            shadowOffsetX: 0,
                            shadowColor: 'rgba(0, 0, 0, 0.5)'
                        }
                    },
                    label: {
                        color: '#95a5a6',
                        formatter: '{b}: {c}部 ({d}%)'
                    }
                }
            ]
        };
        
        myChart.setOption(option);
        this.charts.ratingInterval = myChart;
    }

    // 响应式调整图表大小
    resizeCharts() {
        Object.values(this.charts).forEach(chart => {
            if (chart && typeof chart.resize === 'function') {
                chart.resize();
            }
        });
    }
}

// 更新概览卡片
function updateOverviewCards(data) {
    if (!data) return;
    
    document.getElementById('total-movies').textContent = data.total_movies;
    document.getElementById('avg-rating').textContent = data.avg_rating.toFixed(2);
    document.getElementById('last-update').textContent = data.last_update;
    document.getElementById('main-region').textContent = data.main_region;
}

// 更新数据状态
function updateDataStatus(text, status) {
    const statusElement = document.getElementById('data-status');
    const indicator = statusElement.querySelector('.status-indicator');
    
    statusElement.querySelector('span:last-child').textContent = `数据状态: ${text}`;
    
    switch (status) {
        case 'loading':
            indicator.style.backgroundColor = '#f39c12';
            break;
        case 'success':
            indicator.style.backgroundColor = '#2ecc71';
            break;
        case 'error':
            indicator.style.backgroundColor = '#e74c3c';
            break;
    }
}

// 更新时间显示
function updateCurrentTime() {
    const timeElement = document.getElementById('current-time');
    const now = new Date();
    const timeString = now.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    timeElement.textContent = timeString;
}

// 更新最后更新时间
function updateLastUpdateTime() {
    const timeElement = document.getElementById('footer-update-time');
    const now = new Date();
    const timeString = now.toLocaleString('zh-CN');
    timeElement.textContent = timeString;
}

// 渲染所有图表
function renderCharts(data) {
    if (!data) return;
    
    const chartRenderer = new ChartRenderer();
    
    // 渲染所有图表
    chartRenderer.renderRatingDistribution(data);
    chartRenderer.renderDecadeDistribution(data);
    chartRenderer.renderRatingTrend(data);
    chartRenderer.renderGenreCloud(data);
    chartRenderer.renderCountryDistribution(data);
    chartRenderer.renderRatingInterval(data);
    
    // 响应式调整
    window.addEventListener('resize', () => {
        chartRenderer.resizeCharts();
    });
}

// 初始化仪表板
async function initDashboard() {
    // 初始化时间显示
    updateCurrentTime();
    setInterval(updateCurrentTime, 1000);
    
    // 创建数据管理器
    const dataManager = new DataManager();
    
    // 首次加载数据
    await dataManager.refreshAllData();
    
    // 启动自动刷新
    dataManager.startAutoRefresh(30); // 每30分钟刷新一次
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', initDashboard);