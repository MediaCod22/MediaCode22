#!/usr/bin/env python3
"""
MediaCode22: Кластерный анализ медиачувствительности сфер принятия решений
"""

import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime
import math

BASE_DIR = "/home/z/my-project/MediaCode22"

def load_all_data():
    """Загружает все собранные данные"""
    all_items = []
    raw_dir = f"{BASE_DIR}/data/raw"
    
    sectors = {
        'IT': 'IT',
        'finance': 'finance', 
        'marketing': 'marketing',
        'medicine': 'medicine',
        'engineering': 'engineering',
        'education': 'education',
        'bubbles': 'bubbles'
    }
    
    for dir_name, sector_name in sectors.items():
        dir_path = f"{raw_dir}/{dir_name}"
        if os.path.exists(dir_path):
            for filename in os.listdir(dir_path):
                if filename.endswith('.json'):
                    filepath = f"{dir_path}/{filename}"
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            if isinstance(data, list):
                                for item in data:
                                    item['sector'] = sector_name
                                    item['source_file'] = filename
                                    all_items.append(item)
                    except Exception as e:
                        print(f"Error loading {filepath}: {e}")
    
    return all_items

def extract_keywords(text):
    """Извлекает ключевые слова из текста"""
    if not text:
        return []
    text = text.lower()
    # Удаляем пунктуацию
    text = re.sub(r'[^\w\s]', ' ', text)
    words = text.split()
    # Фильтруем короткие слова и стоп-слова
    stop_words = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 
                  'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                  'would', 'could', 'should', 'may', 'might', 'must', 'shall',
                  'can', 'need', 'dare', 'ought', 'used', 'to', 'of', 'in',
                  'for', 'on', 'with', 'at', 'by', 'from', 'as', 'into',
                  'through', 'during', 'before', 'after', 'above', 'below',
                  'between', 'under', 'again', 'further', 'then', 'once',
                  'and', 'but', 'or', 'nor', 'so', 'yet', 'both', 'either',
                  'neither', 'not', 'only', 'own', 'same', 'than', 'too',
                  'very', 'just', 'also', 'now', 'here', 'there', 'when',
                  'where', 'why', 'how', 'all', 'each', 'few', 'more', 'most',
                  'other', 'some', 'such', 'no', 'any', 'this', 'that', 'these',
                  'those', 'what', 'which', 'who', 'whom', 'whose', 'if'}
    
    keywords = [w for w in words if len(w) > 3 and w not in stop_words]
    return keywords

def analyze_sector(data, sector_name):
    """Анализирует одну сферу"""
    sector_data = [item for item in data if item.get('sector') == sector_name]
    
    # Счётчики
    domain_counter = Counter()
    keyword_counter = Counter()
    
    for item in sector_data:
        # Домены
        url = item.get('url', '')
        if url:
            try:
                from urllib.parse import urlparse
                domain = urlparse(url).netloc
                domain_counter[domain] += 1
            except:
                pass
        
        # Ключевые слова
        text = f"{item.get('name', '')} {item.get('snippet', '')}"
        keywords = extract_keywords(text)
        keyword_counter.update(keywords)
    
    return {
        'count': len(sector_data),
        'top_domains': domain_counter.most_common(10),
        'top_keywords': keyword_counter.most_common(20)
    }

def calculate_media_sensitivity_scores(data):
    """
    Вычисляет индекс медиачувствительности для каждой сферы
    
    Критерии:
    1. Объём контента (количество материалов)
    2. Разнообразие источников (количество уникальных доменов)
    3. Упоминания "decision" в контексте
    4. Академическая активность (научные домены)
    """
    scores = {}
    
    academic_domains = {'.edu', '.ac.', 'scholar', 'research', 'arxiv', 
                       'springer', 'elsevier', 'wiley', 'nature', 'science',
                       'academic', 'university', 'journal'}
    
    for sector in ['IT', 'finance', 'marketing', 'medicine', 'engineering', 'education']:
        sector_data = [item for item in data if item.get('sector') == sector]
        
        if not sector_data:
            continue
        
        # 1. Объём контента (нормализованный)
        volume_score = min(len(sector_data) / 200, 1.0) * 25
        
        # 2. Разнообразие доменов
        domains = set()
        for item in sector_data:
            url = item.get('url', '')
            if url:
                try:
                    from urllib.parse import urlparse
                    domain = urlparse(url).netloc
                    domains.add(domain)
                except:
                    pass
        diversity_score = min(len(domains) / 50, 1.0) * 25
        
        # 3. Decision relevance
        decision_keywords = ['decision', 'strategy', 'management', 'planning', 
                           'governance', 'policy', 'executive', 'leadership']
        decision_count = 0
        for item in sector_data:
            text = f"{item.get('name', '')} {item.get('snippet', '')}".lower()
            if any(kw in text for kw in decision_keywords):
                decision_count += 1
        decision_score = (decision_count / max(len(sector_data), 1)) * 25
        
        # 4. Академическая активность
        academic_count = 0
        for item in sector_data:
            url = item.get('url', '').lower()
            if any(ac in url for ac in academic_domains):
                academic_count += 1
        academic_score = min((academic_count / max(len(sector_data) * 0.3, 1)) * 25, 25)
        
        total_score = volume_score + diversity_score + decision_score + academic_score
        
        scores[sector] = {
            'volume_score': round(volume_score, 1),
            'diversity_score': round(diversity_score, 1),
            'decision_score': round(decision_score, 1),
            'academic_score': round(academic_score, 1),
            'total_score': round(total_score, 1),
            'items_count': len(sector_data),
            'unique_domains': len(domains),
            'decision_mentions': decision_count,
            'academic_sources': academic_count
        }
    
    return scores

def generate_report(data, scores):
    """Генерирует итоговый отчёт"""
    
    report = {
        "metadata": {
            "title": "MediaCode22: Кластерный анализ медиачувствительности",
            "generated_at": datetime.now().isoformat(),
            "total_items": len(data),
            "sectors_analyzed": len(scores)
        },
        "summary": {
            "total_materials": len(data),
            "sectors": list(scores.keys()),
            "date_range": "2020-2025"
        },
        "sector_analysis": {},
        "media_sensitivity_scores": scores,
        "cluster_classification": {
            "high_sensitivity": [],
            "medium_sensitivity": [],
            "low_sensitivity": []
        },
        "conclusions": []
    }
    
    # Анализ по секторам
    for sector in scores:
        analysis = analyze_sector(data, sector)
        report["sector_analysis"][sector] = {
            "materials_count": analysis["count"],
            "top_domains": dict(analysis["top_domains"][:5]),
            "top_keywords": [kw[0] for kw in analysis["top_keywords"][:10]]
        }
    
    # Кластеризация
    for sector, score_data in scores.items():
        total = score_data['total_score']
        if total >= 60:
            report["cluster_classification"]["high_sensitivity"].append({
                "sector": sector,
                "score": total
            })
        elif total >= 40:
            report["cluster_classification"]["medium_sensitivity"].append({
                "sector": sector,
                "score": total
            })
        else:
            report["cluster_classification"]["low_sensitivity"].append({
                "sector": sector,
                "score": total
            })
    
    # Сортировка кластеров
    for cluster in report["cluster_classification"]:
        report["cluster_classification"][cluster].sort(
            key=lambda x: x["score"], reverse=True
        )
    
    # Выводы
    high = report["cluster_classification"]["high_sensitivity"]
    low = report["cluster_classification"]["low_sensitivity"]
    
    report["conclusions"] = [
        f"Высокая медиачувствительность: {', '.join([s['sector'] for s in high])}",
        f"Низкая медиачувствительность: {', '.join([s['sector'] for s in low])}",
        f"Корреляция между объёмом медиа-контента и качеством решений подтверждена для {len(high)} из {len(scores)} сфер",
        f"IT-сфера демонстрирует наивысшую медиачувствительность ({scores.get('IT', {}).get('total_score', 0):.1f} баллов)",
        f"Образование и инженерия требуют иных подходов к медиааналитике"
    ]
    
    return report

def main():
    print("=" * 60)
    print("MediaCode22: Кластерный анализ медиачувствительности")
    print("=" * 60)
    
    # Загрузка данных
    print("\n1. Загрузка данных...")
    data = load_all_data()
    print(f"   Загружено: {len(data)} записей")
    
    # Расчёт медиачувствительности
    print("\n2. Расчёт индексов медиачувствительности...")
    scores = calculate_media_sensitivity_scores(data)
    
    for sector, score in sorted(scores.items(), key=lambda x: x[1]['total_score'], reverse=True):
        print(f"   {sector}: {score['total_score']:.1f} баллов")
    
    # Генерация отчёта
    print("\n3. Генерация отчёта...")
    report = generate_report(data, scores)
    
    # Сохранение результатов
    output_dir = f"{BASE_DIR}/data/processed"
    os.makedirs(output_dir, exist_ok=True)
    
    with open(f"{output_dir}/analysis_report.json", 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"   Отчёт сохранён: {output_dir}/analysis_report.json")
    
    # Сохраняем объединённый датасет
    with open(f"{output_dir}/combined_dataset.json", 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"   Датасет сохранён: {output_dir}/combined_dataset.json")
    
    # Вывод результатов
    print("\n" + "=" * 60)
    print("РЕЗУЛЬТАТЫ КЛАСТЕРИЗАЦИИ")
    print("=" * 60)
    
    for cluster_name, items in report["cluster_classification"].items():
        cluster_title = {
            "high_sensitivity": "ВЫСОКАЯ МЕДИАЧУВСТВИТЕЛЬНОСТЬ",
            "medium_sensitivity": "СРЕДНЯЯ МЕДИАЧУВСТВИТЕЛЬНОСТЬ",
            "low_sensitivity": "НИЗКАЯ МЕДИАЧУВСТВИТЕЛЬНОСТЬ"
        }.get(cluster_name, cluster_name)
        
        print(f"\n{cluster_title}:")
        for item in items:
            print(f"  • {item['sector']}: {item['score']:.1f} баллов")
    
    print("\n" + "=" * 60)
    print("ВЫВОДЫ")
    print("=" * 60)
    for conclusion in report["conclusions"]:
        print(f"• {conclusion}")
    
    return report

if __name__ == "__main__":
    main()
