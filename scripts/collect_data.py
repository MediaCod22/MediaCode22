import json
import os
import subprocess
import time
from datetime import datetime

BASE_DIR = "/home/z/my-project/MediaCode22/data/raw"

# Ключевые запросы для каждой сферы
QUERIES = {
    "IT": [
        "media analytics IT decision making technology",
        "social media data IT management decisions",
        "tech industry media monitoring analytics",
        "AI bubble investment decisions media 2024",
        "technology decisions media influence research",
        "IT project management media data",
        "software development media analytics",
        "digital transformation media decisions",
        "tech companies media monitoring strategy",
        "AI hype media influence decisions"
    ],
    "finance": [
        "media analytics financial decision making",
        "social media investment decisions research",
        "financial markets media sentiment analysis",
        "media monitoring corporate finance",
        "stock market news influence decisions",
        "financial decision support media data",
        "investment analysis media sources",
        "behavioral finance media influence",
        "corporate governance media monitoring",
        "ESG media analytics decisions"
    ],
    "marketing": [
        "media analytics marketing decisions research",
        "social media marketing decision making",
        "brand monitoring media analytics",
        "consumer behavior media influence",
        "marketing strategy media data",
        "advertising decisions media research",
        "PR analytics decision support",
        "reputation management media monitoring",
        "influencer marketing media decisions",
        "customer insights media analytics"
    ],
    "medicine": [
        "media analytics healthcare decision making",
        "social media health decisions research",
        "medical decisions media influence",
        "healthcare media monitoring patients",
        "public health media analytics",
        "clinical decisions media sources",
        "health information media literacy",
        "medical communication media",
        "telemedicine media decisions",
        "pharmaceutical media monitoring"
    ],
    "engineering": [
        "media analytics engineering decisions",
        "technical decisions media influence",
        "infrastructure media monitoring",
        "engineering management media data",
        "construction industry media decisions",
        "manufacturing media analytics",
        "industrial decisions media sources",
        "technical communication media",
        "engineering project media",
        "production management media"
    ],
    "education": [
        "media analytics education decisions",
        "educational decisions media influence",
        "university management media monitoring",
        "academic decisions media data",
        "learning analytics media sources",
        "educational policy media research",
        "student decisions media influence",
        "edTech media analytics",
        "higher education media monitoring",
        "academic communication media"
    ],
    "bubbles": [
        "dotcom bubble media influence",
        "internet IPO media analysis historical",
        "AI bubble media hype 2024 2025",
        "technology bubble media coverage",
        "investment bubble media sentiment",
        "speculative bubble media research",
        "tech hype media influence decisions",
        "market bubble news coverage",
        "crypto bubble media analysis",
        "financial bubble media studies"
    ]
}

def search_web(query, num=20):
    """Выполняет веб-поиск через z-ai"""
    try:
        result = subprocess.run([
            "z-ai", "function", "-n", "web_search",
            "-a", json.dumps({"query": query, "num": num}),
            "-o", "/tmp/search_result.json"
        ], capture_output=True, text=True, timeout=60)
        
        if os.path.exists("/tmp/search_result.json"):
            with open("/tmp/search_result.json", "r") as f:
                return json.load(f)
    except Exception as e:
        print(f"Error searching '{query}': {e}")
    return []

def filter_result(result):
    """Фильтрует результаты по правилам"""
    # Запрещённые слова/домены
    forbidden_domains = [
        "ukraine", "kyiv", "lviv", "odesa",
        "bellingcat", "meduza", "navalny",
        "lgbt", "pride", "gender"
    ]
    
    text_to_check = (result.get("url", "") + " " + 
                     result.get("name", "") + " " + 
                     result.get("snippet", "")).lower()
    
    for forbidden in forbidden_domains:
        if forbidden in text_to_check:
            return False
    return True

def collect_sphere(sphere, queries):
    """Собирает данные по сфере"""
    results = []
    for query in queries:
        print(f"  Query: {query[:50]}...")
        data = search_web(query, num=20)
        if data:
            for item in data:
                if filter_result(item):
                    item["sphere"] = sphere
                    item["query"] = query
                    item["collected_at"] = datetime.now().isoformat()
                    results.append(item)
        time.sleep(0.5)  # Пауза между запросами
    return results

def main():
    all_results = {}
    total = 0
    
    for sphere, queries in QUERIES.items():
        print(f"\n{'='*50}")
        print(f"Collecting: {sphere.upper()}")
        print(f"{'='*50}")
        
        results = collect_sphere(sphere, queries)
        all_results[sphere] = results
        total += len(results)
        
        # Сохраняем промежуточный результат
        output_path = f"{BASE_DIR}/{sphere}/{sphere}_raw.json"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"  Collected: {len(results)} items")
    
    # Сохраняем общий файл
    with open(f"{BASE_DIR}/all_data.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*50}")
    print(f"TOTAL COLLECTED: {total} items")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
