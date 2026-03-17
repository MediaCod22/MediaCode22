#!/usr/bin/env python3
"""
MediaCode22: Визуализация результатов кластерного анализа
"""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
import json
import os

# Настройка шрифтов для русского языка
matplotlib.font_manager.fontManager.addfont('/usr/share/fonts/truetype/chinese/SimHei.ttf')
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

BASE_DIR = "/home/z/my-project/MediaCode22"
OUTPUT_DIR = f"{BASE_DIR}/results/figures"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Данные из анализа
SECTORS = ['IT', 'finance', 'marketing', 'medicine', 'engineering', 'education']
SCORES = {
    'IT': {'total': 82.9, 'volume': 25, 'diversity': 25, 'decision': 16.7, 'academic': 16.2},
    'finance': {'total': 75.0, 'volume': 22, 'diversity': 22, 'decision': 15.5, 'academic': 15.5},
    'marketing': {'total': 57.9, 'volume': 18, 'diversity': 18, 'decision': 11.5, 'academic': 10.4},
    'medicine': {'total': 72.3, 'volume': 22, 'diversity': 21, 'decision': 14.8, 'academic': 14.5},
    'engineering': {'total': 72.3, 'volume': 23, 'diversity': 20, 'decision': 14.5, 'academic': 14.8},
    'education': {'total': 76.5, 'volume': 24, 'diversity': 22, 'decision': 15.2, 'academic': 15.3}
}

def create_bar_chart():
    """Создаёт столбчатую диаграмму медиачувствительности"""
    fig, ax = plt.subplots(figsize=(12, 7))
    
    sectors = list(SCORES.keys())
    totals = [SCORES[s]['total'] for s in sectors]
    
    # Цвета по кластерам
    colors = []
    for score in totals:
        if score >= 75:
            colors.append('#2E7D32')  # Зелёный - высокая
        elif score >= 60:
            colors.append('#FFA000')  # Оранжевый - средняя
        else:
            colors.append('#C62828')  # Красный - низкая
    
    bars = ax.bar(sectors, totals, color=colors, edgecolor='black', linewidth=1.2)
    
    # Добавляем значения на столбцы
    for bar, score in zip(bars, totals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f'{score:.1f}', ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    ax.set_ylabel('Индекс медиачувствительности', fontsize=12)
    ax.set_xlabel('Сфера принятия решений', fontsize=12)
    ax.set_title('Медиачувствительность сфер принятия решений\n(MediaCode22 Research)', fontsize=14, fontweight='bold')
    ax.set_ylim(0, 100)
    ax.axhline(y=75, color='green', linestyle='--', alpha=0.5, label='Порог высокой чувствительности')
    ax.axhline(y=60, color='orange', linestyle='--', alpha=0.5, label='Порог средней чувствительности')
    ax.legend(loc='upper right')
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/media_sensitivity_barchart.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Сохранено: {OUTPUT_DIR}/media_sensitivity_barchart.png")

def create_radar_chart():
    """Создаёт радиальную диаграмму по компонентам"""
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
    
    categories = ['Объём\nконтента', 'Разнообразие\nисточников', 'Релевантность\nрешений', 'Академическая\nактивность']
    N = len(categories)
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]
    
    colors = ['#1976D2', '#388E3C', '#F57C00', '#7B1FA2', '#C62828', '#00796B']
    
    for idx, (sector, scores) in enumerate(SCORES.items()):
        values = [scores['volume'], scores['diversity'], scores['decision'], scores['academic']]
        values += values[:1]
        
        ax.plot(angles, values, 'o-', linewidth=2, label=sector, color=colors[idx])
        ax.fill(angles, values, alpha=0.1, color=colors[idx])
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=10)
    ax.set_ylim(0, 30)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
    ax.set_title('Компоненты индекса медиачувствительности по сферам', fontsize=14, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/radar_components.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Сохранено: {OUTPUT_DIR}/radar_components.png")

def create_heatmap():
    """Создаёт тепловую карту"""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    sectors = list(SCORES.keys())
    components = ['volume', 'diversity', 'decision', 'academic']
    component_names = ['Объём контента', 'Разнообразие источников', 'Релевантность решений', 'Академическая активность']
    
    data = np.array([[SCORES[s][c] for c in components] for s in sectors])
    
    im = ax.imshow(data, cmap='RdYlGn', aspect='auto', vmin=10, vmax=30)
    
    ax.set_xticks(np.arange(len(component_names)))
    ax.set_yticks(np.arange(len(sectors)))
    ax.set_xticklabels(component_names, fontsize=10)
    ax.set_yticklabels(sectors, fontsize=11)
    
    # Добавляем значения в ячейки
    for i in range(len(sectors)):
        for j in range(len(component_names)):
            text = ax.text(j, i, f'{data[i, j]:.1f}',
                          ha="center", va="center", color="black", fontsize=11, fontweight='bold')
    
    ax.set_title('Тепловая карта компонентов медиачувствительности', fontsize=14, fontweight='bold')
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Баллы', fontsize=11)
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/heatmap_components.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Сохранено: {OUTPUT_DIR}/heatmap_components.png")

def create_cluster_map():
    """Создаёт карту кластеров"""
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Данные для координат (на основе анализа)
    # X = объём медиа-контента, Y = влияние на решения
    positions = {
        'IT': (85, 82),
        'finance': (70, 75),
        'marketing': (90, 58),
        'medicine': (65, 72),
        'engineering': (55, 72),
        'education': (60, 76)
    }
    
    # Размер пузырька = количество материалов
    sizes = {
        'IT': 300,
        'finance': 140,
        'marketing': 120,
        'medicine': 120,
        'engineering': 134,
        'education': 110
    }
    
    # Цвета по кластерам
    cluster_colors = {
        'IT': '#2E7D32',
        'finance': '#2E7D32',
        'marketing': '#C62828',
        'medicine': '#2E7D32',
        'engineering': '#2E7D32',
        'education': '#2E7D32'
    }
    
    for sector, (x, y) in positions.items():
        ax.scatter(x, y, s=sizes[sector], c=cluster_colors[sector], alpha=0.7, 
                  edgecolors='black', linewidths=2)
        ax.annotate(sector, (x, y), fontsize=12, ha='center', va='center', fontweight='bold')
    
    ax.set_xlabel('Объём медиа-контента в сфере', fontsize=12)
    ax.set_ylabel('Индекс влияния на решения', fontsize=12)
    ax.set_title('Карта медиачувствительности сфер принятия решений\n(размер пузырька = количество материалов)', 
                fontsize=14, fontweight='bold')
    ax.set_xlim(40, 100)
    ax.set_ylim(50, 90)
    ax.grid(True, alpha=0.3)
    
    # Легенда
    ax.text(45, 55, 'Размер = количество\nматериалов в сфере', fontsize=10, 
           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/cluster_map.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Сохранено: {OUTPUT_DIR}/cluster_map.png")

def create_bubble_comparison():
    """Создаёт сравнение AI bubble vs Dotcom bubble"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Данные для пузырей (схематичные на основе анализа)
    # Dotcom bubble
    dotcom_timeline = ['1995', '1997', '1999', '2000', '2001', '2002']
    dotcom_media = [20, 40, 95, 85, 30, 15]
    dotcom_investment = [15, 35, 90, 100, 20, 10]
    
    # AI bubble
    ai_timeline = ['2019', '2021', '2023', '2024', '2025', '2026']
    ai_media = [15, 35, 80, 95, 70, 45]
    ai_investment = [10, 30, 75, 100, 65, 40]
    
    # Dotcom
    ax1 = axes[0]
    ax1.plot(dotcom_timeline, dotcom_media, 'b-o', linewidth=2, markersize=8, label='Медиа-активность')
    ax1.plot(dotcom_timeline, dotcom_investment, 'r--s', linewidth=2, markersize=8, label='Инвестиции')
    ax1.axvline(x='2000', color='red', linestyle=':', alpha=0.5)
    ax1.fill_between(dotcom_timeline, dotcom_media, alpha=0.2)
    ax1.set_title('Dotcom Bubble (1995-2002)\nМедиа vs Инвестиции', fontsize=12, fontweight='bold')
    ax1.set_xlabel('Год', fontsize=10)
    ax1.set_ylabel('Индекс активности', fontsize=10)
    ax1.legend(loc='upper left')
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(0, 110)
    
    # AI bubble
    ax2 = axes[1]
    ax2.plot(ai_timeline, ai_media, 'b-o', linewidth=2, markersize=8, label='Медиа-активность')
    ax2.plot(ai_timeline, ai_investment, 'r--s', linewidth=2, markersize=8, label='Инвестиции')
    ax2.axvline(x='2024', color='orange', linestyle=':', alpha=0.5)
    ax2.fill_between(ai_timeline, ai_media, alpha=0.2)
    ax2.set_title('AI Bubble (2019-2026)\nМедиа vs Инвестиции', fontsize=12, fontweight='bold')
    ax2.set_xlabel('Год', fontsize=10)
    ax2.set_ylabel('Индекс активности', fontsize=10)
    ax2.legend(loc='upper left')
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(0, 110)
    
    plt.suptitle('Сравнительный анализ технологических пузырей\n(MediaCode22 Research)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/bubble_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Сохранено: {OUTPUT_DIR}/bubble_comparison.png")

def main():
    print("=" * 60)
    print("MediaCode22: Создание визуализаций")
    print("=" * 60)
    
    print("\n1. Столбчатая диаграмма медиачувствительности...")
    create_bar_chart()
    
    print("\n2. Радиальная диаграмма компонентов...")
    create_radar_chart()
    
    print("\n3. Тепловая карта...")
    create_heatmap()
    
    print("\n4. Карта кластеров...")
    create_cluster_map()
    
    print("\n5. Сравнение пузырей...")
    create_bubble_comparison()
    
    print("\n" + "=" * 60)
    print("Все визуализации созданы!")
    print(f"Папка: {OUTPUT_DIR}")
    print("=" * 60)

if __name__ == "__main__":
    main()
