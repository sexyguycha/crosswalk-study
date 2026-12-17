"""
전국대회 1등 목표 업그레이드 시뮬레이션 (확장판)

기존 run_simulation_by_age.py 의 1,200명 가상 보행자(6개 세부 그룹 × 200명, 시드 20261214)를
그대로 재사용하여 아래 세 가지를 추가로 계산한다.

1) 개정 교통약자 보호구역 기준(0.7 m/s) 비교
   - 경찰청 「교통신호기 설치·관리 매뉴얼」(2020.11.30. 개정) 산식  T = t + L / V1
     (t = 초기진입시간 7초, V1 = 설계 보행속도)
   - 일반 1.0 m/s, 기존 보호구역 0.8 m/s, 개정 보호구역 0.7 m/s  세 가지 기준을 같은 표본에 적용
   - 매뉴얼 산식값(18.4·28.4·38.4초)은 소수이므로, 실제 신호등이 1초 단위로 운영되는 점을 반영해
     올림값(19·29·39초)을 '적용값'으로 쓰고, 산식값 그대로(18.43·28.43·38.43초)와
     내림값(18·28·38초)의 미완료율도 함께 산출해 결론이 반올림 방식에 좌우되지 않는지 확인한다.

2) 봉평면 겨울철(눈·결빙) 감속 시나리오
   - 겨울 노면 보행속도 실측 문헌의 감속비를 목표 보행속도에 곱해 같은 물리엔진으로 재실행
     · 눈(압설)  : 0.927  (Fossum & Ryeng, 2021: 아스팔트 1.51 → 압설 1.40 m/s)
     · 빙판(결빙): 0.834  (Fossum & Ryeng, 2021: 맑은 얼음 1.26 m/s, −16.6%)
   - 출발 지연·가속 특성은 겨울에도 평상시와 같다고 두었다(자료 없음 → 가정).

3) 문헌 실측치 대비 검증용 기술통계(평균·분산·표준편차·누적상대도수 15% 지점)를 함께 저장

※ 본 스크립트의 결과는 실측이 아니라 문헌 모수를 입력한 '모형 검증'이다.
※ 통계 지표는 고교 교육과정 범위(평균·분산·표준편차·상대도수·히스토그램)만 사용한다.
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
# 1. 기존과 동일한 시드 · 동일한 가상 보행자 1,200명 생성 (run_simulation_by_age.py 코드 그대로)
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
# 2. Pymunk 물리엔진 (기존과 동일한 모델 + 겨울철 속도 감속 계수)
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
# 3. 신호 시간 기준 (경찰청 교통신호기 설치·관리 매뉴얼 산식 T = t + L / V1, t = 7초)
# ---------------------------------------------------------------------------
def signal_time(distance_m, speed):
    return 7.0 + distance_m / speed

SCENARIOS = [
    {'name': '2차로(8m)', 'dist_m': 8.0},
    {'name': '4차로(15m)', 'dist_m': 15.0},
    {'name': '6차로(22m)', 'dist_m': 22.0},
]

# 기존 파일과 같은 값이 되도록 일반·보호구역 신호는 정수로 고정
SIGNAL_NORMAL = {'2차로(8m)': 15, '4차로(15m)': 22, '6차로(22m)': 29}      # 1.0 m/s
SIGNAL_PROTECT_08 = {'2차로(8m)': 17, '4차로(15m)': 26, '6차로(22m)': 35}   # 0.8 m/s

for sc in SCENARIOS:
    d = sc['dist_m']
    T_exact = signal_time(d, 0.7)
    sc['T_07_exact'] = round(T_exact, 2)
    sc['T_07_ceil'] = int(np.ceil(T_exact))      # 적용값(1초 단위 운영 → 올림)
    sc['T_07_floor'] = int(np.floor(T_exact))    # 민감도 확인용
    sc['T_07_round'] = int(round(T_exact))       # 반올림(참고)

SEASONS = [
    {'name': '평상시(맑음)', 'speed_factor': 1.000, 'basis': '기준(문헌 실측 모수 그대로)'},
    {'name': '겨울-눈(압설)', 'speed_factor': 0.927, 'basis': 'Fossum & Ryeng(2021) 압설 1.40/아스팔트 1.51 m/s'},
    {'name': '겨울-빙판(결빙)', 'speed_factor': 0.834, 'basis': 'Fossum & Ryeng(2021) 맑은 얼음 1.26/아스팔트 1.51 m/s (−16.6%)'},
    # 민감도 확인용: 삿포로 실험(오카와도 외 2014)의 고령자 빙판 감속 −31.6%에 가까운 값
    {'name': '겨울-빙판(보수적 가정)', 'speed_factor': 0.800, 'basis': '민감도: 오카와도 외(2014) 고령자 1.58→1.08 m/s (−31.6%) 수준'},
]

# ---------------------------------------------------------------------------
# 4. 실행
# ---------------------------------------------------------------------------
records = []
for sc in SCENARIOS:
    dist = sc['dist_m']
    sn = SIGNAL_NORMAL[sc['name']]
    sp = SIGNAL_PROTECT_08[sc['name']]
    for season in SEASONS:
        f = season['speed_factor']
        for _, row in df_agents.iterrows():
            t_cross, v_final = simulate_crosswalk_physics(row, dist, speed_factor=f)
            records.append({
                'scenario': sc['name'],
                'distance_m': dist,
                'season': season['name'],
                'speed_factor': f,
                'agent_id': int(row['agent_id']),
                'subgroup': row['subgroup'],
                'age_group': row['age_group'],
                'is_wheelchair': bool(row['is_wheelchair']),
                'age': int(row['age']),
                'gender': row['gender'],
                'v_desired_mps': row['v_desired_mps'],
                'v_effective_mps': round(row['v_desired_mps'] * f, 3),
                'startup_delay_s': row['startup_delay_s'],
                'crossing_time_s': t_cross,
                'v_final_mps': v_final,
                'signal_normal_s': sn,
                'completed_normal': bool(t_cross <= sn),
                'signal_protected_08_s': sp,
                'completed_protected_08': bool(t_cross <= sp),
                'signal_protected_07_exact_s': sc['T_07_exact'],
                'completed_protected_07_exact': bool(t_cross <= sc['T_07_exact']),
                'signal_protected_07_ceil_s': sc['T_07_ceil'],
                'completed_protected_07_ceil': bool(t_cross <= sc['T_07_ceil']),
                'signal_protected_07_floor_s': sc['T_07_floor'],
                'completed_protected_07_floor': bool(t_cross <= sc['T_07_floor']),
            })

df = pd.DataFrame(records)
out_long = os.path.join(DATA_DIR, 'simulation_results_extended.csv')
df.to_csv(out_long, index=False, encoding='utf-8-sig')
print(f'[저장] {out_long}  ({len(df):,}행 = 1,200명 × 3거리 × {len(SEASONS)}계절)')

# ---------------------------------------------------------------------------
# 5. 기존 결과 재현 검증 (평상시 결과가 data/simulation_results_by_age.csv 와 같은지)
# ---------------------------------------------------------------------------
old_path = os.path.join(DATA_DIR, 'simulation_results_by_age.csv')
if os.path.exists(old_path):
    old = pd.read_csv(old_path)
    old = old[['scenario', 'agent_id', 'crossing_time_s']].rename(columns={'crossing_time_s': 'old_t'})
    base = df[df['season'] == '평상시(맑음)'][['scenario', 'agent_id', 'crossing_time_s']]
    m = base.merge(old, on=['scenario', 'agent_id'])
    diff = (m['crossing_time_s'] - m['old_t']).abs()
    mism = (diff > 0.001).sum()
    print(f'[검증] 기존 결과와 비교: {len(m):,}건 중 불일치 {mism}건 (최대차이 {diff.max():.3f}초)')
    if mism:
        raise SystemExit('기존 결과 재현에 실패했습니다. 시드/모델을 확인하세요.')

# ---------------------------------------------------------------------------
# 6. 요약표 1: 신호 기준 3종 비교 (평상시)
# ---------------------------------------------------------------------------
base = df[df['season'] == '평상시(맑음)']

order_groups = ['성인(보행)', '고령자(보행)', '어린이(보행)', '성인(휠체어)', '고령자(휠체어)', '어린이(휠체어)']

rows = []
for sc in SCENARIOS:
    for g in order_groups:
        sub = base[(base['scenario'] == sc['name']) & (base['subgroup'] == g)]
        t = sub['crossing_time_s']
        n = len(t)
        rows.append({
            '시나리오': sc['name'],
            '횡단거리(m)': sc['dist_m'],
            '세부그룹': g,
            '표본수': n,
            '평균_소요시간(초)': round(t.mean(), 2),
            '분산': round(t.var(ddof=1), 2),
            '표준편차(초)': round(t.std(ddof=1), 2),
            '하위15%_횡단시간(초)': round(float(np.percentile(t, 15)), 2),
            '일반신호_초': SIGNAL_NORMAL[sc['name']],
            '일반_미완료율(%)': round((~sub['completed_normal']).mean() * 100, 1),
            '보호구역08_초': SIGNAL_PROTECT_08[sc['name']],
            '보호구역08_미완료율(%)': round((~sub['completed_protected_08']).mean() * 100, 1),
            '개정07_산식값(초)': sc['T_07_exact'],
            '개정07_적용값_올림(초)': sc['T_07_ceil'],
            '개정07_미완료율_올림(%)': round((~sub['completed_protected_07_ceil']).mean() * 100, 1),
            '개정07_미완료율_산식값(%)': round((~sub['completed_protected_07_exact']).mean() * 100, 1),
            '개정07_미완료율_내림(%)': round((~sub['completed_protected_07_floor']).mean() * 100, 1),
        })

df_sum = pd.DataFrame(rows)
df_sum['보호구역08→개정07_감소(p%p)'] = (
    df_sum['보호구역08_미완료율(%)'] - df_sum['개정07_미완료율_올림(%)']
).round(1)
out_sum = os.path.join(DATA_DIR, 'summary_extended.csv')
df_sum.to_csv(out_sum, index=False, encoding='utf-8-sig')
print(f'[저장] {out_sum}')

# ---------------------------------------------------------------------------
# 7. 요약표 2: 평상시 vs 겨울철(눈·빙판)
# ---------------------------------------------------------------------------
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

df_win = pd.DataFrame(rows)
out_win = os.path.join(DATA_DIR, 'winter_summary.csv')
df_win.to_csv(out_win, index=False, encoding='utf-8-sig')
print(f'[저장] {out_win}')

# ---------------------------------------------------------------------------
# 8. 보행속도 분포 기술통계 (문헌 검증용)
# ---------------------------------------------------------------------------
rows = []
for g in order_groups:
    sub = df_agents[df_agents['subgroup'] == g]
    v = sub['v_desired_mps']
    d = sub['startup_delay_s']
    rows.append({
        '세부그룹': g,
        '표본수': len(sub),
        '속도_평균(m/s)': round(v.mean(), 3),
        '속도_분산': round(v.var(ddof=1), 4),
        '속도_표준편차(m/s)': round(v.std(ddof=1), 3),
        '속도_하위15%(m/s)': round(float(np.percentile(v, 15)), 3),
        '속도_최솟값(m/s)': round(v.min(), 3),
        '속도_최댓값(m/s)': round(v.max(), 3),
        '출발지연_평균(초)': round(d.mean(), 2),
        '출발지연_표준편차(초)': round(d.std(ddof=1), 2),
    })
df_speed = pd.DataFrame(rows)
out_speed = os.path.join(DATA_DIR, 'speed_distribution.csv')
df_speed.to_csv(out_speed, index=False, encoding='utf-8-sig')
print(f'[저장] {out_speed}')

print('\n=== 신호 기준 3종 미완료율 (4차로 15m, 평상시) ===')
print(df_sum[df_sum['시나리오'] == '4차로(15m)'][
    ['세부그룹', '평균_소요시간(초)', '보호구역08_미완료율(%)', '개정07_미완료율_올림(%)']
].to_string(index=False))

print('\n=== 겨울철 시나리오 (4차로 15m, 개정 0.7 기준) ===')
w = df_win[(df_win['시나리오'] == '4차로(15m)')].pivot(index='세부그룹', columns='계절', values='개정07_미완료율(%)')
print(w.reindex(order_groups).to_string())