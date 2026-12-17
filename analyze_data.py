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

df = pd.read_csv('crosswalk-study/data/simulation_results.csv')
os.makedirs('crosswalk-study/plots', exist_ok=True)

# 1. 고교 통계 범위 기술통계 요약표 계산 (평균, 분산, 표준편차, 미완료 인원 및 상대도수)
summary_rows = []
for (sc, grp), gdata in df.groupby(['scenario', 'group']):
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
        '보행자_그룹': grp,
        '표본수': n,
        '평균_소요시간(초)': round(mean_val, 2),
        '분산': round(var_val, 2),
        '표준편차(초)': round(std_val, 2),
        '일반신호_미완료수': incomp_norm,
        '일반신호_미완료율(%)': round(incomp_norm_rate, 1),
        '보호구역_미완료수': incomp_prot,
        '보호구역_미완료율(%)': round(incomp_prot_rate, 1),
    })

df_summary = pd.DataFrame(summary_rows)
df_summary.to_csv('crosswalk-study/data/summary_statistics.csv', index=False, encoding='utf-8-sig')

# 2. 그래프 1: 4차로(15m) 기준 보행자 그룹별 소요시간 히스토그램 및 상대도수
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()
colors = {'어린이': '#FF9F43', '성인': '#10AC84', '고령자': '#EE5253', '휠체어·보조기구': '#54A0FF'}
groups_order = ['어린이', '성인', '고령자', '휠체어·보조기구']

df_15m = df[df['scenario'] == '4차로(15m)']
sig_norm_15m = df_15m['signal_normal_s'].iloc[0]
sig_prot_15m = df_15m['signal_protected_s'].iloc[0]

bins = np.linspace(8, 40, 17) # 2초 간격 계급

for i, grp in enumerate(groups_order):
    ax = axes[i]
    sub = df_15m[df_15m['group'] == grp]['crossing_time_s']
    
    # 히스토그램 및 상대도수 (weights)
    counts, edges, patches = ax.hist(sub, bins=bins, weights=np.ones_like(sub)/len(sub),
                                     color=colors[grp], alpha=0.75, edgecolor='black')
    
    # 신호 시간 기준선 표시
    ax.axvline(sig_norm_15m, color='red', linestyle='--', linewidth=2, label=f'일반 신호 ({sig_norm_15m}초)')
    ax.axvline(sig_prot_15m, color='blue', linestyle=':', linewidth=2, label=f'보호구역 신호 ({sig_prot_15m}초)')
    
    mean_g = sub.mean()
    std_g = sub.std()
    ax.set_title(f'[{grp}] 횡단 소요시간 상대도수 분포\n(평균: {mean_g:.1f}초, 표준편차: {std_g:.1f}초)', 
                 fontsize=12, fontproperties=font_prop, weight='bold')
    ax.set_xlabel('횡단 소요시간 (초)', fontproperties=font_prop, fontsize=10)
    ax.set_ylabel('상대도수 (비율)', fontproperties=font_prop, fontsize=10)
    ax.set_ylim(0, 0.45)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.legend(prop=font_prop, loc='upper right')

plt.suptitle('왕복 4차로(15m) 횡단보도 보행자 그룹별 소요시간 히스토그램 (상대도수)', fontsize=15, fontproperties=font_prop, weight='bold')
plt.tight_layout()
plt.savefig('crosswalk-study/plots/plot1_histogram_15m.png', dpi=300)
plt.close()

# 3. 그래프 2: 횡단보도 거리별 4개 그룹의 평균 소요시간 및 표준편차 비교
sc_order = ['2차로(8m)', '4차로(15m)', '6차로(22m)']
x = np.arange(len(sc_order))
width = 0.2

fig, ax = plt.subplots(figsize=(11, 6))

for i, grp in enumerate(groups_order):
    means = [df_summary[(df_summary['시나리오'] == sc) & (df_summary['보행자_그룹'] == grp)]['평균_소요시간(초)'].values[0] for sc in sc_order]
    stds = [df_summary[(df_summary['시나리오'] == sc) & (df_summary['보행자_그룹'] == grp)]['표준편차(초)'].values[0] for sc in sc_order]
    
    rects = ax.bar(x + (i - 1.5) * width, means, width, yerr=stds, capsize=4,
                   label=grp, color=colors[grp], alpha=0.85, edgecolor='black')
    
    # 막대 위 평균값 표시
    for rect in rects:
        height = rect.get_height()
        ax.annotate(f'{height:.1f}',
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=8, weight='bold')

# 신호시간 표시
sig_norms = [15, 22, 29]
ax.plot(x, sig_norms, 'r--o', linewidth=2.5, label='일반 보행신호시간 (1.0 m/s)')
sig_prots = [17, 26, 35]
ax.plot(x, sig_prots, 'b:s', linewidth=2.5, label='보호구역 신호시간 (0.8 m/s)')

ax.set_title('횡단보도 규모별 보행자 그룹 평균 횡단시간 및 표준편차 비교', fontsize=14, fontproperties=font_prop, weight='bold')
ax.set_xlabel('횡단보도 시나리오', fontproperties=font_prop, fontsize=12)
ax.set_ylabel('평균 횡단 소요시간 (초)', fontproperties=font_prop, fontsize=12)
ax.set_xticks(x)
ax.set_xticklabels(sc_order, fontproperties=font_prop, fontsize=11)
ax.legend(prop=font_prop, loc='upper left')
ax.grid(axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig('crosswalk-study/plots/plot2_mean_std_comparison.png', dpi=300)
plt.close()

# 4. 그래프 3: 신호시간 기준별 미완료율(%) 비교
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# (1) 일반 신호 기준 미완료율
ax1 = axes[0]
for i, grp in enumerate(groups_order):
    rates = [df_summary[(df_summary['시나리오'] == sc) & (df_summary['보행자_그룹'] == grp)]['일반신호_미완료율(%)'].values[0] for sc in sc_order]
    rects = ax1.bar(x + (i - 1.5) * width, rates, width, label=grp, color=colors[grp], alpha=0.85, edgecolor='black')
    for rect in rects:
        h = rect.get_height()
        if h > 0:
            ax1.annotate(f'{h:.1f}%', xy=(rect.get_x() + rect.get_width() / 2, h),
                         xytext=(0, 2), textcoords="offset points", ha='center', va='bottom', fontsize=8, weight='bold')

ax1.set_title('일반 보행신호(1.0 m/s 기준) 적용 시 미완료율(%)', fontsize=12, fontproperties=font_prop, weight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(sc_order, fontproperties=font_prop)
ax1.set_ylabel('미완료 비율 (%)', fontproperties=font_prop)
ax1.set_ylim(0, 85)
ax1.legend(prop=font_prop)
ax1.grid(axis='y', linestyle='--', alpha=0.5)

# (2) 보호구역 신호 기준 미완료율
ax2 = axes[1]
for i, grp in enumerate(groups_order):
    rates = [df_summary[(df_summary['시나리오'] == sc) & (df_summary['보행자_그룹'] == grp)]['보호구역_미완료율(%)'].values[0] for sc in sc_order]
    rects = ax2.bar(x + (i - 1.5) * width, rates, width, label=grp, color=colors[grp], alpha=0.85, edgecolor='black')
    for rect in rects:
        h = rect.get_height()
        if h > 0:
            ax2.annotate(f'{h:.1f}%', xy=(rect.get_x() + rect.get_width() / 2, h),
                         xytext=(0, 2), textcoords="offset points", ha='center', va='bottom', fontsize=8, weight='bold')

ax2.set_title('노인·어린이보호구역(0.8 m/s 기준) 적용 시 미완료율(%)', fontsize=12, fontproperties=font_prop, weight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(sc_order, fontproperties=font_prop)
ax2.set_ylabel('미완료 비율 (%)', fontproperties=font_prop)
ax2.set_ylim(0, 85)
ax2.legend(prop=font_prop)
ax2.grid(axis='y', linestyle='--', alpha=0.5)

plt.suptitle('횡단보도 신호 운영 기준에 따른 보행 미완료율 비교', fontsize=15, fontproperties=font_prop, weight='bold')
plt.tight_layout()
plt.savefig('crosswalk-study/plots/plot3_incomplete_rate.png', dpi=300)
plt.close()

print("Plots generated successfully.")
