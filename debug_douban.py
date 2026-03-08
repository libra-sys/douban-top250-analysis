import requests
from bs4 import BeautifulSoup
import time

def debug_douban():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    url = "https://movie.douban.com/top250?start=0"
    response = requests.get(url, headers=headers, timeout=10)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Length: {len(response.text)}")
    
    soup = BeautifulSoup(response.text, "html.parser")
    
    # 查找所有电影项目
    items = soup.find_all("div", class_="item")
    print(f"Found {len(items)} items with class 'item'")
    
    if len(items) > 0:
        # 查看第一个项目的结构
        first_item = items[0]
        print("\nFirst item detailed structure:")
        print(first_item.prettify()[:2000])  # 显示前2000个字符
        
        # 分析所有的p标签
        bd_div = first_item.find("div", class_="bd")
        if bd_div:
            p_tags = bd_div.find_all("p")
            print(f"\nFound {len(p_tags)} p tags in bd div:")
            for i, p in enumerate(p_tags):
                print(f"P tag {i}: {p.text.strip()[:100]}...")
        
        # 尝试提取完整信息
        try:
            title = first_item.find("span", class_="title")
            print(f"\nTitle: {title.text if title else 'None'}")
            
            rating = first_item.find("span", class_="rating_num")
            print(f"Rating: {rating.text if rating else 'None'}")
            
            # 分析电影信息行
            if bd_div:
                print(f"\nBD div content:")
                print(bd_div.text.strip()[:500])
                
        except Exception as e:
            print(f"Error extracting info: {e}")
    else:
        print("No items found!")
        
        # 查看页面标题
        title_tag = soup.find("title")
        print(f"Page title: {title_tag.text if title_tag else 'No title found'}")

if __name__ == "__main__":
    debug_douban()