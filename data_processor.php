<?php
/**
 * 数据处理器 - 用于处理豆瓣电影数据
 */
class DataProcessor {
    
    /**
     * 读取CSV文件并转换为数组
     */
    public function readCsvFile($filePath) {
        if (!file_exists($filePath)) {
            throw new Exception("文件不存在: $filePath");
        }
        
        $data = [];
        if (($handle = fopen($filePath, 'r')) !== FALSE) {
            // 跳过标题行
            $header = fgetcsv($handle);
            
            // 读取数据行
            while (($row = fgetcsv($handle)) !== FALSE) {
                if (count($row) >= 6) { // 确保有足够的列
                    $data[] = [
                        'title' => $row[0],
                        'rating' => floatval($row[1]),
                        'rating_num' => intval($row[2]),
                        'year' => intval($row[3]),
                        'country' => $row[4],
                        'genre' => $row[5]
                    ];
                }
            }
            fclose($handle);
        }
        
        return $data;
    }
    
    /**
     * 统计评分的分布情况
     */
    public function getRatingDistribution($data, $intervals = []) {
        if (empty($intervals)) {
            $intervals = [
                ['min' => 0, 'max' => 7, 'label' => '7分以下'],
                ['min' => 7, 'max' => 8, 'label' => '7-8分'],
                ['min' => 8, 'max' => 9, 'label' => '8-9分'],
                ['min' => 9, 'max' => 10, 'label' => '9分以上']
            ];
        }
        
        $distribution = [];
        foreach ($intervals as $interval) {
            $count = 0;
            foreach ($data as $movie) {
                $rating = $movie['rating'];
                if ($rating >= $interval['min'] && $rating < $interval['max']) {
                    $count++;
                }
            }
            
            $distribution[] = [
                'label' => $interval['label'],
                'count' => $count
            ];
        }
        
        return $distribution;
    }
    
    /**
     * 统计年代分布
     */
    public function getDecadeDistribution($data) {
        $decades = [];
        
        foreach ($data as $movie) {
            $year = $movie['year'];
            $decade = floor($year / 10) * 10; // 计算年代
            
            if (!isset($decades[$decade])) {
                $decades[$decade] = 0;
            }
            $decades[$decade]++;
        }
        
        // 排序
        ksort($decades);
        
        $distribution = [];
        foreach ($decades as $decade => $count) {
            $distribution[] = [
                'label' => $decade . '年代',
                'count' => $count
            ];
        }
        
        return $distribution;
    }
    
    /**
     * 统计国家/地区分布
     */
    public function getCountryDistribution($data, $limit = 10) {
        $countries = [];
        
        foreach ($data as $movie) {
            $countryList = explode(' ', trim($movie['country']));
            foreach ($countryList as $country) {
                $country = trim($country);
                if (!empty($country) && $country !== '未知') {
                    if (!isset($countries[$country])) {
                        $countries[$country] = 0;
                    }
                    $countries[$country]++;
                }
            }
        }
        
        // 排序并取前N个
        arsort($countries);
        $topCountries = array_slice($countries, 0, $limit, true);
        
        $distribution = [];
        foreach ($topCountries as $country => $count) {
            $distribution[] = [
                'name' => $country,
                'value' => $count
            ];
        }
        
        return $distribution;
    }
    
    /**
     * 统计类型分布
     */
    public function getGenreDistribution($data, $limit = 15) {
        $genres = [];
        
        foreach ($data as $movie) {
            $genreList = explode(' ', trim($movie['genre']));
            foreach ($genreList as $genre) {
                $genre = trim($genre);
                if (!empty($genre) && $genre !== '未知') {
                    if (!isset($genres[$genre])) {
                        $genres[$genre] = 0;
                    }
                    $genres[$genre]++;
                }
            }
        }
        
        // 排序并取前N个
        arsort($genres);
        $topGenres = array_slice($genres, 0, $limit, true);
        
        $distribution = [];
        foreach ($topGenres as $genre => $count) {
            $distribution[] = [
                'name' => $genre,
                'value' => $count
            ];
        }
        
        return $distribution;
    }
    
    /**
     * 统计评分趋势
     */
    public function getRatingTrend($data) {
        // 按年份排序
        usort($data, function($a, $b) {
            return $a['year'] - $b['year'];
        });
        
        // 准备散点图数据
        $points = [];
        foreach ($data as $movie) {
            $points[] = [
                $movie['year'],
                $movie['rating']
            ];
        }
        
        // 计算趋势线
        $trendLine = $this->calculateTrendLine($points);
        
        return [
            'points' => $points,
            'trend_line' => $trendLine
        ];
    }
    
    /**
     * 计算趋势线（线性回归）
     */
    public function calculateTrendLine($points) {
        if (count($points) < 2) {
            return $points;
        }
        
        $n = count($points);
        $sumX = 0;
        $sumY = 0;
        $sumXY = 0;
        $sumXX = 0;
        
        foreach ($points as $point) {
            $x = $point[0];
            $y = $point[1];
            $sumX += $x;
            $sumY += $y;
            $sumXY += $x * $y;
            $sumXX += $x * $x;
        }
        
        // 计算线性回归参数
        $slope = ($n * $sumXY - $sumX * $sumY) / ($n * $sumXX - $sumX * $sumX);
        $intercept = ($sumY - $slope * $sumX) / $n;
        
        // 生成趋势线上的点
        $trendLine = [];
        $minX = $points[0][0];
        $maxX = $points[count($points) - 1][0];
        
        for ($x = $minX; $x <= $maxX; $x += 5) { // 每5年取一个点
            $y = $slope * $x + $intercept;
            $trendLine[] = [$x, $y];
        }
        
        return $trendLine;
    }
    
    /**
     * 获取基础统计数据
     */
    public function getBasicStats($data) {
        // 计算基本统计信息
        $totalMovies = count($data);
        
        $ratings = array_column($data, 'rating');
        $avgRating = array_sum($ratings) / count($ratings);
        
        // 找出主要国家/地区
        $countries = $this->getCountryDistribution($data, 1);
        $mainRegion = empty($countries) ? '未知' : $countries[0]['name'];
        
        // 获取最后更新时间
        $filePath = 'douban_top250_clean.csv';
        $lastUpdate = file_exists($filePath) ? date('Y-m-d H:i:s', filemtime($filePath)) : date('Y-m-d H:i:s');
        
        return [
            'total_movies' => $totalMovies,
            'avg_rating' => $avgRating,
            'last_update' => $lastUpdate,
            'main_region' => $mainRegion
        ];
    }
}