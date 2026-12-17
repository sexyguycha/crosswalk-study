import os
import random
import numpy as np
import pandas as pd
import pymunk

# 1. 시드 고정
SEED = 20261214
np.random.seed(SEED)
random.seed(SEED)

# 2. 법적 기준 연령대 구분:
# - 어린이: 도로교통법 제2조 제23호 (만 13세 미만, 초등학생 연령 만 7~12세)
# - 성인(청소년/청장년): 만 13~64세 (중·고등학생 및 성인, 신체 성징 완료 및 표준 보행능력)
# - 고령자(노인): 도로교통법 제11조 및 노인복지법 (만 65세 이상, 65~84세)
#
# 휠체어 이용자 역시 동일하게 3개 연령대로 구분:
# 1) 어린이(보행) / 2) 어린이(휠체어)
# 3) 성인(보행) / 4) 성인(휠체어)
# 5) 고령자(보행) / 6) 고령자(휠체어)
# 각 세부 그룹당 200명씩 총 1,200명 (또는 보행 3그룹 각 250명 + 휠체어 3그룹 각 100명 = 총 1,050명)
# 균형 있게: 6개 세부 그룹 각 200명 = 총 1,200명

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
        
        # 신체치수 및 속도 모수 (문헌 및 사이즈코리아/성장도표 기반)
        if age < 13: # 어린이 (만 7~12세)
            age_group = '어린이 (만 13세 미만)'
            if gender == '남':
                height = np.random.normal(138.8, 9.5)
                mass = np.random.normal(36.0, 7.0)
            else:
                height = np.random.normal(139.1, 9.0)
                mass = np.random.normal(35.0, 6.5)
            leg_len = height * np.random.normal(0.44, 0.015)
            
            if not is_wc:
                # 보행 어린이: 평균 1.05 m/s, std 0.18, 출발지연 1.8s
                v_des = np.clip(np.random.normal(1.05, 0.18), 0.55, 1.60)
                t_delay = np.clip(np.random.normal(1.8, 0.45), 0.9, 3.5)
            else:
                # 휠체어 어린이: 체력 한계 감안 수동/전동 혼합, 평균 0.75 m/s, std 0.18
                v_des = np.clip(np.random.normal(0.75, 0.18), 0.35, 1.20)
                t_delay = np.clip(np.random.normal(2.2, 0.55), 1.1, 4.0)
                
        elif 13 <= age < 65: # 성인 (만 13~64세, 고교생 포함 청소년~장년)
            age_group = '성인 (만 13~64세)'
            if gender == '남':
                height = np.random.normal(173.0, 5.8)
                mass = np.random.normal(72.5, 8.5)
            else:
                height = np.random.normal(160.5, 5.2)
                mass = np.random.normal(56.5, 7.0)
            leg_len = height * np.random.normal(0.455, 0.012)
            
            if not is_wc:
                # 보행 성인: 평균 1.29 m/s, std 0.19, 출발지연 1.6s
                v_des = np.clip(np.random.normal(1.29, 0.19), 0.75, 1.85)
                t_delay = np.clip(np.random.normal(1.6, 0.35), 0.8, 3.0)
            else:
                # 휠체어 성인: 수동/전동 휠체어, 평균 0.88 m/s, std 0.20
                v_des = np.clip(np.random.normal(0.88, 0.20), 0.45, 1.40)
                t_delay = np.clip(np.random.normal(2.0, 0.45), 1.0, 3.8)
                
        else: # 고령자 (만 65세 이상, 65~84세)
            age_group = '고령자 (만 65세 이상)'
            if gender == '남':
                height = np.random.normal(165.7, 5.6)
                mass = np.random.normal(66.8, 8.0)
            else:
                height = np.random.normal(152.1, 5.0)
                mass = np.random.normal(56.7, 7.5)
            leg_len = height * np.random.normal(0.443, 0.014)
            
            if not is_wc:
                # 보행 고령자: 평균 1.12 m/s, std 0.21, 출발지연 2.1s
                v_des = np.clip(np.random.normal(1.12, 0.21), 0.50, 1.65)
                t_delay = np.clip(np.random.normal(2.1, 0.55), 1.0, 4.2)
            else:
                # 휠체어·보조기구 고령자: 평균 0.78 m/s, std 0.17 (한음 외 2020: 0.70~0.88 m/s)
                v_des = np.clip(np.random.normal(0.78, 0.17), 0.35, 1.25)
                t_delay = np.clip(np.random.normal(2.5, 0.60), 1.2, 4.8)

        agents.append({
            'agent_id': agent_id,
            'subgroup': grp_name,
            'age_group': age_group,
            'is_wheelchair': is_wc,
            'age': age,
            'gender': gender,
            'height_cm': round(height, 1),
            'mass_kg': round(mass, 1),
            'leg_len_cm': round(leg_len, 1),
            'v_desired_mps': round(v_des, 3),
            'startup_delay_s': round(t_delay, 2)
        })
        agent_id += 1

df_agents = pd.DataFrame(agents)

# 3. Pymunk 물리엔진 시뮬레이션 함수
def simulate_crosswalk_physics(agent, distance_m):
    space = pymunk.Space()
    space.gravity = (0, 0)
    
    mass = agent['mass_kg']
    radius = 0.25 if not agent['is_wheelchair'] else 0.40 # 휠체어 투영 반경 반영
    moment = pymunk.moment_for_circle(mass, 0, radius)
    body = pymunk.Body(mass, moment)
    body.position = (0, 0)
    
    shape = pymunk.Circle(body, radius)
    shape.friction = 0.7
    space.add(body, shape)
    
    dt = 0.05
    current_time = 0.0
    tau = 0.6 if not agent['is_wheelchair'] else 0.9 # 휠체어 가속 관성 고려
    startup_delay = agent['startup_delay_s']
    v_des = agent['v_desired_mps']
    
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

# 4. 시나리오 실행
scenarios = [
    {'name': '2차로(8m)', 'dist_m': 8.0, 'signal_normal_s': 15, 'signal_protected_s': 17},
    {'name': '4차로(15m)', 'dist_m': 15.0, 'signal_normal_s': 22, 'signal_protected_s': 26},
    {'name': '6차로(22m)', 'dist_m': 22.0, 'signal_normal_s': 29, 'signal_protected_s': 35}
]

records = []
for sc in scenarios:
    dist = sc['dist_m']
    sig_norm = sc['signal_normal_s']
    sig_prot = sc['signal_protected_s']
    
    for idx, row in df_agents.iterrows():
        t_cross, v_final = simulate_crosswalk_physics(row, dist)
        records.append({
            'scenario': sc['name'],
            'distance_m': dist,
            'agent_id': row['agent_id'],
            'subgroup': row['subgroup'],
            'age_group': row['age_group'],
            'is_wheelchair': row['is_wheelchair'],
            'age': row['age'],
            'gender': row['gender'],
            'height_cm': row['height_cm'],
            'mass_kg': row['mass_kg'],
            'leg_len_cm': row['leg_len_cm'],
            'v_desired_mps': row['v_desired_mps'],
            'startup_delay_s': row['startup_delay_s'],
            'crossing_time_s': t_cross,
            'signal_normal_s': sig_norm,
            'completed_normal': (t_cross <= sig_norm),
            'signal_protected_s': sig_prot,
            'completed_protected': (t_cross <= sig_prot)
        })

df_results = pd.DataFrame(records)
os.makedirs('crosswalk-study/data', exist_ok=True)
df_results.to_csv('crosswalk-study/data/simulation_results_by_age.csv', index=False, encoding='utf-8-sig')
print("Detailed simulation finished. Total runs:", len(df_results))
