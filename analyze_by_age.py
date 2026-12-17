import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 한글 폰트 설정
font_path = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
font_prop = fm.FontProperties(fname=font_path)
plt.rcParams['font.family'] = font_prop.get_name()
plt.rcParams['axes.unicode_minus'] = False

df = pd.read_csv('crosswalk-study/data/simulation_results_by_age.csv')

# 1. 기술통계 요약표 계산
summary_rows = []
for (sc, subgrp), gdata in df.groupby(['scenario', 'subgroup']):
    t = gdata['crossing_time_s']
    n = len(t)
    mean_val = t.mean()
    var_val = t.var(ddof=1)
    std_val = t.std(ddof=1)
    
    incomp_norm = (~gdata['completed_normal']).sum()
    incomp_norm_rate = incomp_norm / n * 100
    
    incomp_prot = (~gdata['completed_protected']).sum()
    incomp_prot_rate = incomp_prot / n * 100
    
    summary_rows.append({
        '시나리오': sc,
        '세부그룹': subgrp,
        '연령대': gdata['age_group'].iloc[0],
        '휠체어여부': '휠체어' if gdata['is_wheelchair'].iloc[0] else '보행',
        '표본수': n,
        '평균_소요시간(초)': round(mean_val, 2),
        '분산': round(var_val, 2),
        '표준편차(초)': round(std_val, 2),
        '일반신호_미완료수': incomp_norm,
        '일반신호_미완료율(%)': round(incomp_norm_rate, 1),
        '보호구역_미완료수': incomp_prot,
        '보호구역_미완료율(%)': round(incomp_prot_rate, 1),
    })

df_sum = pd.DataFrame(summary_rows)
df_sum.to_csv('crosswalk-study/data/summary_by_age.csv', index=False, encoding='utf-8-sig')

# 2. 그래프 1: 4차로(15m) 기준 6개 세부 그룹 히스토그램 (상대도수)
fig, axes = plt.subplots(3, 2, figsize=(14, 12), sharex=True, sharey=True)
subgroups_order = [
    ('어린이(보행)', '#FF9F43', 0, 0), ('어린이(휠체어)', '#E67E22', 0, 1),
    ('성인(보행)', '#10AC84', 1, 0),   ('성인(휠체어)', '#16A085', 1, 1),
    ('고령자(보행)', '#EE5253', 2, 0), ('고령자(휠체어)', '#C0392B', 2, 1)
]

df_15m = df[df['scenario'] == '4차로(15m)']
sig_norm_15m = 22.0
sig_prot_15m = 26.0
bins = np.linspace(8, 42, 18)

for name, col, r, c in subgroups_order:
    ax = axes[r, c]
    sub = df_15m[df_15m['subgroup'] == name]['crossing_time_s']
    
    ax.hist(sub, bins=bins, weights=np.ones_like(sub)/len(sub), color=col, alpha=0.8, edgecolor='black')
    ax.axvline(sig_norm_15m, color='red', linestyle='--', linewidth=2, label=f'일반 신호 (22초)')
    ax.axvline(sig_prot_15m, color='blue', linestyle=':', linewidth=2, label=f'보호구역 신호 (26초)')
    
    m, s = sub.mean(), sub.std()
    ax.set_title(f'{name} (평균: {m:.1f}초, 표준편차: {s:.1f}초)', fontsize=12, fontproperties=font_prop, weight='bold')
    ax.set_ylabel('상대도수', fontproperties=font_prop)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    if r == 0 and c == 1:
        ax.legend(prop=font_prop, loc='upper right')

for c in range(2):
    axes[2, c].set_xlabel('횡단 소요시간 (초)', fontproperties=font_prop, fontsize=11)

plt.suptitle('왕복 4차로(15m) 연령별 및 휠체어 여부별 횡단시간 히스토그램 (상대도수)', fontsize=15, fontproperties=font_prop, weight='bold')
plt.tight_layout()
plt.savefig('crosswalk-study/plots/plot1_detailed_age_histogram.png', dpi=300)
plt.close()

# 3. 그래프 2: 연령별 × 휠체어 여부별 평균 소요시간 및 표준편차 비교 (거리별)
sc_order = ['2차로(8m)', '4차로(15m)', '6차로(22m)']
fig, axes = plt.subplots(1, 3, figsize=(16, 5), sharey=True)

for idx, sc in enumerate(sc_order):
    ax = axes[idx]
    df_sc = df_sum[df_sum['시나리오'] == sc].set_index('세부그룹').loc[[s[0] for s in subgroups_order]]
    
    names = df_sc.index
    means = df_sc['평균_소요시간(초)']
    stds = df_sc['표준편차(초)']
    bar_cols = [s[1] for s in subgroups_order]
    
    bars = ax.bar(range(len(names)), means, yerr=stds, capsize=4, color=bar_cols, alpha=0.85, edgecolor='black')
    
    # 신호 기준선
    sig_n = 15 if '2' in sc else (22 if '4' in sc else 29)
    sig_p = 17 if '2' in sc else (26 if '4' in sc else 35)
    ax.axhline(sig_n, color='red', linestyle='--', linewidth=2, label=f'일반 신호 ({sig_n}초)')
    ax.axhline(sig_p, color='blue', linestyle=':', linewidth=2, label=f'보호구역 ({sig_p}초)')
    
    for b in bars:
        h = b.get_height()
        ax.annotate(f'{h:.1f}', xy=(b.get_x() + b.get_width()/2, h), xytext=(0, 2),
                    textcoords="offset points", ha='center', va='bottom', fontsize=8, weight='bold')
        
    ax.set_title(f'{sc} 횡단보도', fontsize=13, fontproperties=font_prop, weight='bold')
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, rotation=35, ha='right', fontproperties=font_prop, fontsize=9)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    if idx == 0:
        ax.set_ylabel('평균 소요시간 (초)', fontproperties=font_prop, fontsize=11)
        ax.legend(prop=font_prop, loc='upper left')

plt.suptitle('횡단보도 거리별 6개 세부 그룹 평균 횡단시간 및 표준편차 비교', fontsize=15, fontproperties=font_prop, weight='bold')
plt.tight_layout()
plt.savefig('crosswalk-study/plots/plot2_detailed_mean_std.png', dpi=300)
plt.close()

# 4. 그래프 3: 신호 기준별 미완료율 비교
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

x = np.arange(len(sc_order))
width = 0.13

# 일반 신호 미완료율
ax1 = axes[0]
for i, (name, col, _, _) in enumerate(subgroups_order):
    rates = [df_sum[(df_sum['시나리오'] == sc) & (df_sum['세부그룹'] == name)]['일반신호_미완료율(%)'].values[0] for sc in sc_order]
    rects = ax1.bar(x + (i - 2.5) * width, rates, width, label=name, color=col, alpha=0.85, edgecolor='black')
    for rect in rects:
        h = rect.get_height()
        if h > 0:
            ax1.annotate(f'{h:.0f}%', xy=(rect.get_x() + rect.get_width() / 2, h),
                         xytext=(0, 2), textcoords="offset points", ha='center', va='bottom', fontsize=7, weight='bold')

ax1.set_title('일반 보행신호(1.0 m/s 기준) 적용 시 미완료율(%)', fontsize=13, fontproperties=font_prop, weight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(sc_order, fontproperties=font_prop)
ax1.set_ylabel('미완료 비율 (%)', fontproperties=font_prop)
ax1.set_ylim(0, 95)
ax1.legend(prop=font_prop, fontsize=9)
ax1.grid(axis='y', linestyle='--', alpha=0.5)

# 보호구역 신호 미완료율
ax2 = axes[1]
for i, (name, col, _, _) in enumerate(subgroups_order):
    rates = [df_sum[(df_sum['시나리오'] == sc) & (df_sum['세부그룹'] == name)]['보호구역_미완료율(%)'].values[0] for sc in sc_order]
    rects = ax2.bar(x + (i - 2.5) * width, rates, width, label=name, color=col, alpha=0.85, edgecolor='black')
    for rect in rects:
        h = rect.get_height()
        if h > 0:
            ax2.annotate(f'{h:.0f}%', xy=(rect.get_x() + rect.get_width() / 2, h),
                         xytext=(0, 2), textcoords="offset points", ha='center', va='bottom', fontsize=7, weight='bold')

ax2.set_title('교통약자 보호구역(0.8 m/s 기준) 적용 시 미완료율(%)', fontsize=13, fontproperties=font_prop, weight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(sc_order, fontproperties=font_prop)
ax2.set_ylabel('미완료 비율 (%)', fontproperties=font_prop)
ax2.set_ylim(0, 95)
ax2.legend(prop=font_prop, fontsize=9)
ax2.grid(axis='y', linestyle='--', alpha=0.5)

plt.suptitle('횡단보도 신호 운영 기준에 따른 6개 그룹 보행 미완료율 비교', fontsize=15, fontproperties=font_prop, weight='bold')
plt.tight_layout()
plt.savefig('crosswalk-study/plots/plot3_detailed_incomplete_rate.png', dpi=300)
plt.close()

print("Detailed analysis and plots finished.")
