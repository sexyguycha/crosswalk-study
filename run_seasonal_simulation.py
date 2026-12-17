"""
계절 시나리오 통합 시뮬레이션 (평상시 · 여름 빗길 · 겨울 눈길 · 겨울 빙판)

기존 run_simulation_extended.py 의 1,200명 가상 보행자(6개 세부 그룹 × 200명, 시드 20261214)와
같은 Pymunk 물리엔진을 그대로 쓰되, 여름철 빗길(강우) 시나리오를 추가하고
네 계절을 한 표(data/seasonal_summary.csv)로 모은다.

여름철 빗길 감속 계수의 근거 (자세한 문헌 정리는 literature-data.md 4장)
  · ×0.754 : Deng, Lam, Tam, Zhang & Sumalee (2017) 홍콩 횡단보도 통제실험.
             우산을 쓴 보행자의 자유보행속도가 강우 0.10 mm/h에서 73.60 m/min,
             15.00 mm/h에서 55.50 m/min → 55.50 / 73.60 = 0.754
  · ×1.074 : (반대 방향 민감도) Knoblauch, Pietrucha & Nitzburg (1996) 미국 16개 신호횡단보도
             7,123명 관측. 65세 이상 평균 보행속도가 맑음 4.03 → 비 4.33 ft/s → +7.4%
             (비를 피하려 서두르는 쪽 문헌. 결론이 문헌 방향 선택에 좌우되는지 확인용)

겨울철 계수와 출발 지연 가정은 기존과 동일하다(출발 지연은 계절과 무관하게 평상시와 같다고 둠).

※ 본 스크립트의 결과는 실측이 아니라 문헌 모수를 입력한 '시나리오 모의실험'이다.
※ 학생용 통계 지표는 고교 교육과정 범위(평균·분산·표준편차·상대도수)만 사용한다.
"""

import os
import random
import numpy as np
import pandas as pd
import pymunk

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. 기존과 동일한 시드 · 동일한 가상 보행자 1,200명 생성 (run_simulation_extended.py 코드 그대로)
# ---------------------------------------------------------------------------
SEED = 20261214
np.random.seed(SEED)
random.seed(SEED)

SUBGROUPS = [
    {'name': '어린이(보행)', 'age_min': 7, 'age_max': 12, 'is_wheelchair': False, 'n': 200},
    {'name': '어린이(휠체어)', 'age_min': 7, 'age_max': 12, 'is_wheelchair': True, 'n': 200},
    {'name': '성인(보행)', 'age_min': 13, 'age_max': 64, 'is_wheelchair': False, 'n': 200},
    {'name': '성인(휠체어)', 'age_min': 13, 'age_max': 64, 'is_wheelchair': True, 'n': 200},
    {'name': '고령자(보행)', 'age_min': 65, 'age_max': 84, 'is_wheelchair': False, 'n': 200},
    {'name': '고령자(휠체어)', 'age_min': 65, 'age_max': 84, 'is_wheelchair': True, 'n': 200},
]

agents = []
agent_id = 1

for sg in SUBGROUPS:
    grp_name = sg['name']
    amin, amax = sg['age_min'], sg['age_max']
    is_wc = sg['is_wheelchair']
    n = sg['n']

    for _ in range(n):
        age = np.random.randint(amin, amax + 1)
        gender = np.random.choice(['남', '여'])

        if age < 13:  # 어린이 (만 7~12세)
            age_group = '어린이 (만 13세 미만)'
            if gender == '남':
                height = np.random.normal(138.8, 9.5)
                mass = np.random.normal(36.0, 7.0)
            else:
                height = np.random.normal(139.1, 9.0)
                mass = np.random.normal(35.0, 6.5)
            leg_len = height * np.random.normal(0.44, 0.015)

            if not is_wc:
                v_des = np.clip(np.random.normal(1.05, 0.18), 0.55, 1.60)
                t_delay = np.clip(np.random.normal(1.8, 0.45), 0.9, 3.5)
            else:
                v_des = np.clip(np.random.normal(0.75, 0.18), 0.35, 1.20)
                t_delay = np.clip(np.random.normal(2.2, 0.55), 1.1, 4.0)

        elif 13 <= age < 65:  # 성인 (만 13~64세)
            age_group = '성인 (만 13~64세)'
            if gender == '남':
                height = np.random.normal(173.0, 5.8)
                mass = np.random.normal(72.5, 8.5)
            else:
                height = np.random.normal(160.5, 5.2)
                mass = np.random.normal(56.5, 7.0)
            leg_len = height * np.random.normal(0.455, 0.012)

            if not is_wc:
                v_des = np.clip(np.random.normal(1.29, 0.19), 0.75, 1.85)
                t_delay = np.clip(np.random.normal(1.6, 0.35), 0.8, 3.0)
            else:
                v_des = np.clip(np.random.normal(0.88, 0.20), 0.45, 1.40)
                t_delay = np.clip(np.random.normal(2.0, 0.45), 1.0, 3.8)

        else:  # 고령자 (만 65~84세)
            age_group = '고령자 (만 65세 이상)'
            if gender == '남':
                height = np.random.normal(165.7, 5.6)
                mass = np.random.normal(66.8, 8.0)
            else:
                height = np.random.normal(152.1, 5.0)
                mass = np.random.normal(56.7, 7.5)
            leg_len = height * np.random.normal(0.443, 0.014)

            if not is_wc:
                v_des = np.clip(np.random.normal(1.12, 0.21), 0.50, 1.65)
                t_delay = np.clip(np.random.normal(2.1, 0.55), 1.0, 4.2)
            else:
                v_des = np.clip(np.random.normal(0.78, 0.17), 0.35, 1.25)
                t_delay = np.clip(np.random.normal(2.5, 0.60), 1.2, 4.8)

        agents.append({
            'agent_id': agent_id,
            'subgroup': grp_name,
            'age_group': age_group,
            'is_wheelchair': is_wc,
            'age': int(age),
            'gender': gender,
            'height_cm': round(height, 1),
            'mass_kg': round(mass, 1),
            'leg_len_cm': round(leg_len, 1),
            'v_desired_mps': round(v_des, 3),
            'startup_delay_s': round(t_delay, 2),
        })
        agent_id += 1

df_agents = pd.DataFrame(agents)
assert len(df_agents) == 1200, len(df_agents)

# ---------------------------------------------------------------------------
# 2. Pymunk 물리엔진 (기존과 동일한 모델 + 계절별 속도 계수)
# ---------------------------------------------------------------------------
def simulate_crosswalk_physics(agent, distance_m, speed_factor=1.0):
    """출발 지연 → 목표 속도까지 가속 → 횡단 완료까지 걸린 시간(초)을 돌려준다."""
    space = pymunk.Space()
    space.gravity = (0, 0)

    mass = agent['mass_kg']
    radius = 0.25 if not agent['is_wheelchair'] else 0.40
    moment = pymunk.moment_for_circle(mass, 0, radius)
    body = pymunk.Body(mass, moment)
    body.position = (0, 0)

    shape = pymunk.Circle(body, radius)
    shape.friction = 0.7
    space.add(body, shape)

    dt = 0.05
    current_time = 0.0
    tau = 0.6 if not agent['is_wheelchair'] else 0.9
    startup_delay = agent['startup_delay_s']
    v_des = agent['v_desired_mps'] * speed_factor

    current_time += startup_delay

    while body.position.x < distance_m and current_time < 120.0:
        vx = body.velocity.x
        max_acc = 1.5 if not agent['is_wheelchair'] else 1.0
        target_acc = min(max((v_des - vx) / tau, -2.0), max_acc)
        force_x = mass * target_acc
        body.apply_force_at_local_point((force_x, 0), (0, 0))

        space.step(dt)
        current_time += dt

    return round(current_time, 2), round(body.velocity.x, 2)


# ---------------------------------------------------------------------------
# 3. 신호 시간 기준 (경찰청 「교통신호기 설치·관리 매뉴얼」 T = t + L / V1, t = 7초)
# ---------------------------------------------------------------------------
SCENARIOS = [
    {'name': '2차로(8m)', 'dist_m': 8.0},
    {'name': '4차로(15m)', 'dist_m': 15.0},
    {'name': '6차로(22m)', 'dist_m': 22.0},
]

SIGNAL_NORMAL = {'2차로(8m)': 15, '4차로(15m)': 22, '6차로(22m)': 29}      # 1.0 m/s
SIGNAL_PROTECT_08 = {'2차로(8m)': 17, '4차로(15m)': 26, '6차로(22m)': 35}   # 0.8 m/s

for sc in SCENARIOS:
    sc['T_07_exact'] = round(7.0 + sc['dist_m'] / 0.7, 2)
    sc['T_07_ceil'] = int(np.ceil(sc['T_07_exact']))    # 적용값(1초 단위 운영 → 올림)

# ---------------------------------------------------------------------------
# 4. 계절 시나리오 (여름 빗길 신규 + 기존 겨울)
# ---------------------------------------------------------------------------
SEASONS = [
    {'name': '평상시(맑음)', 'group': '평상시', 'speed_factor': 1.000, 'kind': '기준',
     'basis': '기준(문헌 실측 모수 그대로)'},
    {'name': '여름-빗길(약한 비)', 'group': '여름 빗길', 'speed_factor': 0.989, 'kind': '참고',
     'basis': 'Xie, Li, Wong & Lam(2017) 홍콩 통제실험, 우산 없는 보행자 맑음 0.95→약한 비 0.94 m/s(×0.99)'},
    {'name': '여름-빗길(우산·강한 비)', 'group': '여름 빗길', 'speed_factor': 0.754, 'kind': '주 시나리오',
     'basis': 'Deng et al.(2017) 홍콩 횡단보도 통제실험, 우산 보행자 자유보행속도 73.60→55.50 m/min'
              '(강우 0.10→15.00 mm/h). 타이완 Chang et al.(2011) 1.22→0.85 m/s(×0.70)와 같은 범위'},
    {'name': '여름-빗길(서두름 가정)', 'group': '여름 빗길', 'speed_factor': 1.074, 'kind': '민감도(반대 방향)',
     'basis': 'Knoblauch et al.(1996) 미국 16개소 7,123명, 65세 이상 맑음 4.03→비 4.33 ft/s(+7.4%)'},
    {'name': '겨울-눈(압설)', 'group': '겨울 눈길', 'speed_factor': 0.927, 'kind': '주 시나리오',
     'basis': 'Fossum & Ryeng(2021) 압설 1.40/아스팔트 1.51 m/s'},
    {'name': '겨울-빙판(결빙)', 'group': '겨울 빙판', 'speed_factor': 0.834, 'kind': '주 시나리오',
     'basis': 'Fossum & Ryeng(2021) 맑은 얼음 1.26/아스팔트 1.51 m/s (−16.6%)'},
    {'name': '겨울-빙판(보수적 가정)', 'group': '겨울 빙판', 'speed_factor': 0.800, 'kind': '민감도(보수적)',
     'basis': '오카와도 외(2014) 고령자 1.58→1.08 m/s(−31.6%) 수준'},
]

# ---------------------------------------------------------------------------
# 5. 실행
# ---------------------------------------------------------------------------
records = []
for sc in SCENARIOS:
    dist = sc['dist_m']
    for season in SEASONS:
        f = season['speed_factor']
        for _, row in df_agents.iterrows():
            t_cross, v_final = simulate_crosswalk_physics(row, dist, speed_factor=f)
            records.append({
                'scenario': sc['name'],
                'distance_m': dist,
                'season': season['name'],
                'season_group': season['group'],
                'speed_factor': f,
                'agent_id': int(row['agent_id']),
                'subgroup': row['subgroup'],
                'age_group': row['age_group'],
                'is_wheelchair': bool(row['is_wheelchair']),
                'v_desired_mps': row['v_desired_mps'],
                'v_effective_mps': round(row['v_desired_mps'] * f, 3),
                'startup_delay_s': row['startup_delay_s'],
                'crossing_time_s': t_cross,
                'v_final_mps': v_final,
                'signal_normal_s': SIGNAL_NORMAL[sc['name']],
                'completed_normal': bool(t_cross <= SIGNAL_NORMAL[sc['name']]),
                'signal_protected_08_s': SIGNAL_PROTECT_08[sc['name']],
                'completed_protected_08': bool(t_cross <= SIGNAL_PROTECT_08[sc['name']]),
                'signal_protected_07_exact_s': sc['T_07_exact'],
                'signal_protected_07_ceil_s': sc['T_07_ceil'],
                'completed_protected_07_ceil': bool(t_cross <= sc['T_07_ceil']),
            })

df = pd.DataFrame(records)
out_long = os.path.join(DATA_DIR, 'simulation_results_seasonal.csv')
df.to_csv(out_long, index=False, encoding='utf-8-sig')
print(f'[저장] {out_long}  ({len(df):,}행 = 1,200명 × 3거리 × {len(SEASONS)}시나리오)')

# ---------------------------------------------------------------------------
# 6. 재현 검증: 평상시·겨울 결과가 기존 winter_summary.csv 와 같은지
# ---------------------------------------------------------------------------
old_path = os.path.join(DATA_DIR, 'winter_summary.csv')
if os.path.exists(old_path):
    old = pd.read_csv(old_path)
    order_groups = ['성인(보행)', '고령자(보행)', '어린이(보행)', '성인(휠체어)', '고령자(휠체어)', '어린이(휠체어)']
    rows = []
    for sc in SCENARIOS:
        for g in order_groups:
            for season in SEASONS:
                sub = df[(df['scenario'] == sc['name']) & (df['subgroup'] == g) & (df['season'] == season['name'])]
                t = sub['crossing_time_s']
                rows.append({
                    '시나리오': sc['name'],
                    '세부그룹': g,
                    '계절': season['name'],
                    '속도계수': season['speed_factor'],
                    '표본수': len(t),
                    '평균_소요시간(초)': round(t.mean(), 2),
                    '분산': round(t.var(ddof=1), 2),
                    '표준편차(초)': round(t.std(ddof=1), 2),
                    '일반신호_미완료율(%)': round((~sub['completed_normal']).mean() * 100, 1),
                    '개정07_올림_신호초': sc['T_07_ceil'],
                    '개정07_미완료율(%)': round((~sub['completed_protected_07_ceil']).mean() * 100, 1),
                })
    new = pd.DataFrame(rows)
    m = new.merge(old, on=['시나리오', '세부그룹', '계절'], suffixes=('_new', '_old'))
    checks = ['평균_소요시간(초)', '표준편차(초)', '일반신호_미완료율(%)', '개정07_미완료율(%)']
    bad = {}
    for c in checks:
        d = (m[f'{c}_new'] - m[f'{c}_old']).abs()
        bad[c] = int((d > 0.011).sum())
        print(f'[검증] {c}: {len(m)}건 중 불일치 {bad[c]}건 (최대차이 {d.max():.3f})')
    if any(bad.values()):
        raise SystemExit('기존 winter_summary.csv 재현에 실패했습니다. 시드/모델을 확인하세요.')
    print('[검증] 평상시·겨울 시나리오가 기존 winter_summary.csv 와 일치합니다.')

# ---------------------------------------------------------------------------
# 7. 계절 비교 요약표 (평상시 · 여름 빗길 · 겨울 눈길 · 겨울 빙판)
# ---------------------------------------------------------------------------
order_seasons = ['평상시(맑음)', '여름-빗길(약한 비)', '여름-빗길(우산·강한 비)', '여름-빗길(서두름 가정)',
                 '겨울-눈(압설)', '겨울-빙판(결빙)', '겨울-빙판(보수적 가정)']

base_lookup = (df[df['season'] == '평상시(맑음)']
               .groupby(['scenario', 'subgroup'])['crossing_time_s'].mean())

rows = []
for sc in SCENARIOS:
    for g in order_groups:
        for season in SEASONS:
            sub = df[(df['scenario'] == sc['name']) & (df['subgroup'] == g) & (df['season'] == season['name'])]
            t = sub['crossing_time_s']
            inc07 = round((~sub['completed_protected_07_ceil']).mean() * 100, 1)
            base_inc = round((~(df[(df['scenario'] == sc['name']) & (df['subgroup'] == g) &
                                  (df['season'] == '평상시(맑음)')]['completed_protected_07_ceil'])).mean() * 100, 1)
            rows.append({
                '시나리오': sc['name'],
                '세부그룹': g,
                '계절': season['name'],
                '계절구분': season['group'],
                '구분': season['kind'],
                '속도계수': season['speed_factor'],
                '표본수': len(t),
                '평균_소요시간(초)': round(t.mean(), 2),
                '분산': round(t.var(ddof=1), 2),
                '표준편차(초)': round(t.std(ddof=1), 2),
                '일반신호_미완료율(%)': round((~sub['completed_normal']).mean() * 100, 1),
                '개정07_올림_신호초': sc['T_07_ceil'],
                '개정07_미완료율(%)': inc07,
                '평상시_대비_평균증가(초)': round(t.mean() - base_lookup.loc[(sc['name'], g)], 2),
                '평상시_대비_미완료율변화(%p)': round(inc07 - base_inc, 1),
                '감속근거': season['basis'],
            })

df_sea = pd.DataFrame(rows)
out_sea = os.path.join(DATA_DIR, 'seasonal_summary.csv')
df_sea.to_csv(out_sea, index=False, encoding='utf-8-sig')
print(f'[저장] {out_sea}')

# ---------------------------------------------------------------------------
# 8. 콘솔 확인용 요약
# ---------------------------------------------------------------------------
print('\n=== 4차로(15m) 계절별 평균 횡단시간(초) ===')
p = df_sea[df_sea['시나리오'] == '4차로(15m)'].pivot(index='세부그룹', columns='계절', values='평균_소요시간(초)')
print(p.reindex(order_groups)[order_seasons].to_string())

print('\n=== 4차로(15m) 계절별 개정 0.7(29초) 미완료율(%) ===')
p = df_sea[df_sea['시나리오'] == '4차로(15m)'].pivot(index='세부그룹', columns='계절', values='개정07_미완료율(%)')
print(p.reindex(order_groups)[order_seasons].to_string())
