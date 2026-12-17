"""
계절 비교 그래프: plots/plot6_seasonal_comparison.png

평상시 · 여름 빗길 · 겨울 눈길 · 겨울 빙판 네 조건에서
같은 가상 보행자 1,200명(시드 20261214)의
 (위) 개정 보호구역 0.7 m/s 신호 기준 미완료율(%)
 (아래) 평균 횡단 소요시간(초) ± 표준편차
를 2차로(8m)·4차로(15m)·6차로(22m)별로 비교한다.

사용 통계: 평균·표준편차 (고교 교육과정 범위)
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, 'data')
PLOTS = os.path.join(BASE, 'plots')
os.makedirs(PLOTS, exist_ok=True)

font_path = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
font_prop = fm.FontProperties(fname=font_path)
plt.rcParams['font.family'] = font_prop.get_name()
plt.rcParams['axes.unicode_minus'] = False

df = pd.read_csv(os.path.join(DATA, 'seasonal_summary.csv'))

GROUPS = ['성인(보행)', '고령자(보행)', '어린이(보행)', '성인(휠체어)', '고령자(휠체어)', '어린이(휠체어)']
SC_ORDER = ['2차로(8m)', '4차로(15m)', '6차로(22m)']

SEASONS = [
    ('평상시(맑음)', '평상시 (×1.000)', '#4A90D9'),
    ('여름-빗길(우산·강한 비)', '여름 빗길 (×0.754)', '#8E44AD'),
    ('겨울-눈(압설)', '겨울 눈길 (×0.927)', '#7FB3D5'),
    ('겨울-빙판(결빙)', '겨울 빙판 (×0.834)', '#C0392B'),
]
SIGNAL_NORMAL = {'2차로(8m)': 15, '4차로(15m)': 22, '6차로(22m)': 29}

fig, axes = plt.subplots(2, 3, figsize=(17.5, 9.8))
x = np.arange(len(GROUPS))
width = 0.20

for col, sc in enumerate(SC_ORDER):
    d = df[df['시나리오'] == sc]
    sig07 = int(d['개정07_올림_신호초'].iloc[0])

    # --- 위: 미완료율 ---
    ax = axes[0, col]
    for i, (season, label, color) in enumerate(SEASONS):
        vals = (d[d['계절'] == season].set_index('세부그룹').loc[GROUPS, '개정07_미완료율(%)'])
        bars = ax.bar(x + (i - 1.5) * width, vals, width, label=label,
                      color=color, edgecolor='black', linewidth=0.6)
        for rect, v in zip(bars, vals):
            if v > 0:
                ax.annotate(f'{v:.1f}', xy=(rect.get_x() + rect.get_width() / 2, v),
                            xytext=(0, 2), textcoords='offset points',
                            ha='center', va='bottom', fontsize=7, weight='bold')
    ax.set_title(f'{sc} · 개정 보호구역 {sig07}초(0.7 m/s) 기준 미완료율',
                 fontsize=12.5, fontproperties=font_prop, weight='bold')
    ax.set_ylim(0, 62)
    ax.set_ylabel('미완료율 (%)', fontproperties=font_prop, fontsize=11)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.axhline(0, color='black', linewidth=0.8)

    # --- 아래: 평균 횡단 소요시간 ---
    ax = axes[1, col]
    for i, (season, label, color) in enumerate(SEASONS):
        sub = d[d['계절'] == season].set_index('세부그룹').loc[GROUPS]
        ax.bar(x + (i - 1.5) * width, sub['평균_소요시간(초)'], width,
               yerr=sub['표준편차(초)'], capsize=2.5,
               error_kw={'linewidth': 0.9, 'ecolor': '#333333'},
               label=label, color=color, edgecolor='black', linewidth=0.6)
    ax.axhline(SIGNAL_NORMAL[sc], color='#7F8C8D', linestyle='--', linewidth=1.5,
               label=f'일반 신호 {SIGNAL_NORMAL[sc]}초 (1.0 m/s)')
    ax.axhline(sig07, color='#1E8449', linestyle=':', linewidth=2.0,
               label=f'개정 보호구역 {sig07}초 (0.7 m/s)')
    ax.set_title(f'{sc} · 평균 횡단 소요시간(초) ± 표준편차',
                 fontsize=12.5, fontproperties=font_prop, weight='bold')
    ax.set_ylim(0, 62)
    ax.set_ylabel('횡단 소요시간 (초)', fontproperties=font_prop, fontsize=11)
    ax.grid(axis='y', linestyle='--', alpha=0.5)

    for row in (0, 1):
        axes[row, col].set_xticks(x)
        axes[row, col].set_xticklabels(GROUPS, rotation=25, ha='right',
                                       fontproperties=font_prop, fontsize=8.5)
        axes[row, col].tick_params(axis='y', labelsize=9)

axes[0, 0].legend(prop=font_prop, fontsize=9, loc='upper left', ncol=2)
axes[1, 0].legend(prop=font_prop, fontsize=8.5, loc='upper left', ncol=2)

plt.suptitle('계절별 횡단 미완료율·소요시간 비교 — 여름 빗길(우산)은 겨울 빙판보다 느리다',
             fontsize=15.5, fontproperties=font_prop, weight='bold')
fig.text(0.5, 0.012,
         'n = 1,200명 (6개 세부그룹 × 각 200명, 시드 20261214) · 동일 가상 보행자에 계절 속도 계수만 적용한 모의실험(실측 아님) · '
         '감속 근거: Deng et al.(2017) 빗길 ×0.754, Fossum & Ryeng(2021) 눈 ×0.927·빙판 ×0.834 · 생성일 2026-12-17',
         ha='center', fontsize=9.5, fontproperties=font_prop)

plt.tight_layout(rect=[0, 0.035, 1, 0.955])
out = os.path.join(PLOTS, 'plot6_seasonal_comparison.png')
plt.savefig(out, dpi=300)
plt.close()
print(f'[저장] {out}')
