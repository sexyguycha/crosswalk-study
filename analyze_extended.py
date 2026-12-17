"""
확장 시뮬레이션 분석: 신호 기준 3종 비교(그림 4), 겨울철 시나리오(그림 5),
문헌 실측치 대비 모형 검증표(data/validation_comparison.csv) 생성

사용 통계: 평균·분산·표준편차·상대도수(누적상대도수 15%·85% 지점)·히스토그램 (고교 교육과정 범위)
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

df = pd.read_csv(os.path.join(DATA, 'simulation_results_extended.csv'))
df_sum = pd.read_csv(os.path.join(DATA, 'summary_extended.csv'))
df_win = pd.read_csv(os.path.join(DATA, 'winter_summary.csv'))

GROUPS = ['성인(보행)', '고령자(보행)', '어린이(보행)', '성인(휠체어)', '고령자(휠체어)', '어린이(휠체어)']
COLORS_SEASON = {'평상시(맑음)': '#4A90D9', '겨울-눈(압설)': '#7FB3D5', '겨울-빙판(결빙)': '#C0392B'}
SC_ORDER = ['2차로(8m)', '4차로(15m)', '6차로(22m)']

# ---------------------------------------------------------------------------
# 그림 4. 신호 기준 3종(일반 1.0 / 보호구역 0.8 / 개정 보호구역 0.7 m/s) 미완료율 비교
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(17, 5.6), sharey=True)
x = np.arange(len(GROUPS))
width = 0.26

for ax, sc in zip(axes, SC_ORDER):
    d = df_sum[df_sum['시나리오'] == sc].set_index('세부그룹').loc[GROUPS]
    b1 = ax.bar(x - width, d['일반_미완료율(%)'], width, label=f"일반 {int(d['일반신호_초'].iloc[0])}초 (1.0 m/s)",
                color='#95A5A6', edgecolor='black', alpha=0.9)
    b2 = ax.bar(x, d['보호구역08_미완료율(%)'], width, label=f"보호구역 {int(d['보호구역08_초'].iloc[0])}초 (0.8 m/s)",
                color='#5DADE2', edgecolor='black', alpha=0.9)
    b3 = ax.bar(x + width, d['개정07_미완료율_올림(%)'], width,
                label=f"개정 보호구역 {int(d['개정07_적용값_올림(초)'].iloc[0])}초 (0.7 m/s)",
                color='#1E8449', edgecolor='black', alpha=0.9)

    for bars in (b1, b2, b3):
        for rect in bars:
            h = rect.get_height()
            if h > 0:
                ax.annotate(f'{h:.0f}', xy=(rect.get_x() + rect.get_width() / 2, h),
                            xytext=(0, 2), textcoords='offset points',
                            ha='center', va='bottom', fontsize=7.5, weight='bold')

    ax.set_title(f'{sc}  (개정 기준 산식값 {d["개정07_산식값(초)"].iloc[0]:.1f}초 → 적용 {int(d["개정07_적용값_올림(초)"].iloc[0])}초)',
                 fontsize=12.5, fontproperties=font_prop, weight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(GROUPS, rotation=30, ha='right', fontproperties=font_prop, fontsize=9)
    ax.set_ylim(0, 80)
    ax.grid(axis='y', linestyle='--', alpha=0.5)

axes[0].set_ylabel('신호 시간 내 미완료율 (%)', fontproperties=font_prop, fontsize=11)
axes[0].legend(prop=font_prop, fontsize=8.5, loc='upper left')

plt.suptitle('보행신호 기준 3종에 따른 횡단 미완료율 비교 (같은 가상 보행자 1,200명, 평상시)',
             fontsize=15, fontproperties=font_prop, weight='bold')
plt.tight_layout()
plt.savefig(os.path.join(PLOTS, 'plot4_signal_07_comparison.png'), dpi=300)
plt.close()
print('[저장] plots/plot4_signal_07_comparison.png')

# ---------------------------------------------------------------------------
# 그림 5. 평상시 vs 겨울철(눈·빙판) 미완료율 비교 (개정 보호구역 0.7 m/s 기준)
# ---------------------------------------------------------------------------
seasons = ['평상시(맑음)', '겨울-눈(압설)', '겨울-빙판(결빙)']
fig, axes = plt.subplots(1, 3, figsize=(17, 5.6), sharey=True)
width = 0.26

for ax, sc in zip(axes, SC_ORDER):
    piv = df_win[df_win['시나리오'] == sc].pivot(index='세부그룹', columns='계절', values='개정07_미완료율(%)').loc[GROUPS]
    for i, season in enumerate(seasons):
        bars = ax.bar(x + (i - 1) * width, piv[season], width, label=season,
                      color=COLORS_SEASON[season], edgecolor='black', alpha=0.9)
        for rect in bars:
            h = rect.get_height()
            if h > 0:
                ax.annotate(f'{h:.0f}', xy=(rect.get_x() + rect.get_width() / 2, h),
                            xytext=(0, 2), textcoords='offset points',
                            ha='center', va='bottom', fontsize=7.5, weight='bold')

    sig = int(df_win[df_win['시나리오'] == sc]['개정07_올림_신호초'].iloc[0])
    ax.set_title(f'{sc} · 개정 보호구역 {sig}초 기준', fontsize=12.5, fontproperties=font_prop, weight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(GROUPS, rotation=30, ha='right', fontproperties=font_prop, fontsize=9)
    ax.set_ylim(0, 55)
    ax.grid(axis='y', linestyle='--', alpha=0.5)

axes[0].set_ylabel('미완료율 (%)', fontproperties=font_prop, fontsize=11)
axes[0].legend(prop=font_prop, fontsize=9, loc='upper left')

plt.suptitle('봉평면 겨울철(눈·결빙) 노면 감속을 반영한 횡단 미완료율 변화 (개정 보호구역 0.7 m/s 기준)',
             fontsize=14.5, fontproperties=font_prop, weight='bold')
plt.tight_layout()
plt.savefig(os.path.join(PLOTS, 'plot5_winter_scenario.png'), dpi=300)
plt.close()
print('[저장] plots/plot5_winter_scenario.png')

# ---------------------------------------------------------------------------
# 그림 5-b. 4차로(15m) 횡단 소요시간 상대도수 히스토그램: 평상시 vs 겨울(빙판)
#            (겨울 감속이 분포를 어떻게 옮기는지 한 장으로 보여 주는 보조 그림)
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(2, 3, figsize=(15, 8), sharex=True, sharey=True)
bins = np.linspace(8, 42, 18)
sig07 = int(df_win[df_win['시나리오'] == '4차로(15m)']['개정07_올림_신호초'].iloc[0])
sig_n = 22

for col, g in enumerate(['고령자(보행)', '고령자(휠체어)', '어린이(휠체어)']):
    for row, season in enumerate(['평상시(맑음)', '겨울-빙판(결빙)']):
        ax = axes[row, col]
        sub = df[(df['scenario'] == '4차로(15m)') & (df['subgroup'] == g) & (df['season'] == season)]['crossing_time_s']
        ax.hist(sub, bins=bins, weights=np.ones_like(sub) / len(sub),
                color=COLORS_SEASON[season], alpha=0.85, edgecolor='black')
        ax.axvline(sig_n, color='red', linestyle='--', linewidth=1.8, label='일반 신호 22초')
        ax.axvline(sig07, color='green', linestyle=':', linewidth=2.2, label=f'개정 보호구역 {sig07}초')
        ax.set_title(f'{g} · {season} (평균 {sub.mean():.1f}초, 표준편차 {sub.std():.1f}초)',
                     fontsize=11, fontproperties=font_prop, weight='bold')
        ax.grid(axis='y', linestyle='--', alpha=0.5)
        if row == 0 and col == 0:
            ax.legend(prop=font_prop, fontsize=8.5, loc='upper right')
        if col == 0:
            ax.set_ylabel('상대도수', fontproperties=font_prop)
        if row == 1:
            ax.set_xlabel('횡단 소요시간 (초)', fontproperties=font_prop)

plt.suptitle('4차로(15m) 횡단 소요시간 상대도수 분포: 평상시 vs 겨울철 빙판', fontsize=14.5,
             fontproperties=font_prop, weight='bold')
plt.tight_layout()
plt.savefig(os.path.join(PLOTS, 'plot5b_winter_histogram.png'), dpi=300)
plt.close()
print('[저장] plots/plot5b_winter_histogram.png')

# ---------------------------------------------------------------------------
# 문헌 실측치 대비 모형 검증표
# ---------------------------------------------------------------------------
base = df[(df['season'] == '평상시(맑음)') & (df['scenario'] == '4차로(15m)')]

def stats(g):
    t = base[base['subgroup'] == g]['crossing_time_s']
    return dict(mean=t.mean(), std=t.std(ddof=1), p85=float(np.percentile(t, 85)),
                inc07=(~base[base['subgroup'] == g]['completed_protected_07_ceil']).mean() * 100)

s_ad, s_el, s_wc_ad, s_wc_el = stats('성인(보행)'), stats('고령자(보행)'), stats('성인(휠체어)'), stats('고령자(휠체어)')

v_ad = df[df['subgroup'] == '성인(보행)']['v_desired_mps']
v_el = df[df['subgroup'] == '고령자(보행)']['v_desired_mps']
v_wc = df[df['subgroup'] == '성인(휠체어)']['v_desired_mps']
v_wc_el = df[df['subgroup'] == '고령자(휠체어)']['v_desired_mps']
d_el = base[base['subgroup'] == '고령자(보행)']['startup_delay_s']

def pct(a, b):
    return (a - b) / b * 100

rows = []

def add(cat, name, unit, measured, source, model_in, model_out, note):
    if isinstance(measured, (int, float)) and isinstance(model_out, (int, float)):
        diff = model_out - measured
        rate = pct(model_out, measured)
        judge = '근접(±5% 이내)' if abs(rate) <= 5 else ('양호(±15% 이내)' if abs(rate) <= 15 else '차이 큼')
    else:
        diff = rate = judge = ''
    rows.append({
        '구분': cat, '지표': name, '단위': unit,
        '실측_문헌값': measured, '문헌_출처': source,
        '모형_입력값': model_in, '모형_산출값(4차로 15m)': model_out,
        '차이': round(diff, 3) if diff != '' else '',
        '차이율(%)': round(rate, 1) if rate != '' else '',
        '판정': judge, '비고': note,
    })

add('A. 입력 모수', '성인(보행) 평균 보행속도', 'm/s', 1.29,
    '한음 외(2020) 서울 4,857명 실측 (안계형 외 2006: 1.30)', 1.29,
    round(float(v_ad.mean()), 3), '입력 1.29 m/s, 표본 200명 평균')
add('A. 입력 모수', '성인(보행) 하위 15% 보행속도', 'm/s', 1.01,
    '한음 외(2020) 서울 4,857명 실측', '1.29 − 0.19×(속도 표준편차 0.19)',
    round(float(np.percentile(v_ad, 15)), 3), '느린 쪽 15% 지점. 표본 추출 오차 포함')
add('A. 입력 모수', '고령자(보행) 평균 보행속도', 'm/s', 1.13,
    '한음 외(2020) 서울 4,857명 실측 (1.12~1.13)', 1.12,
    round(float(v_el.mean()), 3), '입력 1.12 m/s, 표본 200명 평균')
add('A. 입력 모수', '고령자(보행) 하위 15% 보행속도', 'm/s', 0.85,
    '한음 외(2020) 서울 4,857명 실측', '1.12 − 0.21×(속도 표준편차 0.21)',
    round(float(np.percentile(v_el, 15)), 3), '느린 쪽 15% 지점')
add('A. 입력 모수', '보행보조기구·휠체어 평균 속도', 'm/s', 0.88,
    '한음 외(2020) 보행보조장치 사용자 / Sharifi et al.(2017) 수동 0.69·전동 0.89',
    '성인휠체어 0.88 / 고령자휠체어 0.78',
    f'{v_wc.mean():.3f} / {v_wc_el.mean():.3f}', '두 휠체어 그룹 표본 평균')
add('A. 입력 모수', '보행보조기구 하위 15% 속도', 'm/s', 0.73,
    '한음 외(2020) 지팡이·휠체어 사용 노인 0.70~0.73', '0.88 − 0.20×(표준편차 0.20)',
    round(float(np.percentile(v_wc, 15)), 3), '모형이 더 느린 쪽(보수적)')
add('A. 입력 모수', '고령자 출발 지연(start-up delay)', '초', 1.58,
    '서금열 외(2017) 900명(고령 450·비고령 450) 실측', 2.10,
    round(float(d_el.mean()), 2), '모형이 더 길게(보수적) 두어 미완료율이 과대 추정될 수 있음')

add('B. 산출 결과', '성인(보행) 15m 평균 횡단시간', '초', round(15 / 1.29 + 1.58, 2),
    '실측 평균속도·출발지연으로 계산한 이론값(15/1.29+1.58)', '—',
    round(s_ad['mean'], 2), '가속 구간(τ=0.6초) 때문에 이론값보다 조금 김')
add('B. 산출 결과', '고령자(보행) 15m 평균 횡단시간', '초', round(15 / 1.13 + 1.58, 2),
    '실측 평균속도·출발지연으로 계산한 이론값(15/1.13+1.58)', '—',
    round(s_el['mean'], 2), '출발지연 2.1초·가속 구간 반영')
add('B. 산출 결과', '성인(보행) 느린 15%의 15m 횡단시간', '초', round(15 / 1.01 + 1.58, 2),
    '실측 하위 15% 속도 1.01 m/s + 출발지연 1.58초', '—',
    round(s_ad['p85'], 2), '모형 상위 15% 경계(누적상대도수 85%)와 비교')
add('B. 산출 결과', '고령자(보행) 느린 15%의 15m 횡단시간', '초', round(15 / 0.85 + 1.58, 2),
    '실측 하위 15% 속도 0.85 m/s + 출발지연 1.58초', '—',
    round(s_el['p85'], 2), '실측 기반 이론값과 거의 일치')
add('B. 산출 결과', '보행보조기구 느린 15%의 15m 횡단시간', '초', round(15 / 0.73 + 1.58, 2),
    '실측 하위 15% 속도 0.73 m/s + 출발지연 1.58초', '—',
    f"성인휠체어 {s_wc_ad['p85']:.2f} / 고령자휠체어 {stats('고령자(휠체어)')['p85']:.2f}",
    '휠체어 그룹은 문헌값보다 느리게 나타남(보수적)')

add('C. 신호 적합성', '고령자 느린 15%가 개정 보호구역 신호(28.4초)에 진입할 때', '초',
    round(15 / 0.85 + 1.58, 2), '실측 기반 이론값', '신호 29초(올림)',
    f"미완료율 {s_el['inc07']:.1f}%",
    '이론값은 여유 9초가 남지만, 모형은 속도·출발지연·가속이 함께 퍼져 있어 일부는 넘지 못함')
add('C. 신호 적합성', '휠체어 그룹 전체가 개정 보호구역 신호(28.4초)에 진입할 때', '초',
    round(15 / 0.73 + 1.58, 2), '실측 기반 이론값', '신호 29초(올림)',
    f"성인휠체어 {s_wc_ad['inc07']:.1f}% / 고령자휠체어 {s_wc_el['inc07']:.1f}%",
    '0.7 m/s 기준에서도 휠체어 이용자는 여전히 미완료가 남음')

df_val = pd.DataFrame(rows)
out_val = os.path.join(DATA, 'validation_comparison.csv')
df_val.to_csv(out_val, index=False, encoding='utf-8-sig')
print(f'[저장] {out_val}')
print(df_val.to_string(index=False))
