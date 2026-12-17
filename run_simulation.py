import os
import random
import numpy as np
import pandas as pd
import pymunk
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 1. 시드 고정 (재현성 보장)
SEED = 20261214
np.random.seed(SEED)
random.seed(SEED)

# 한글 폰트 설정
font_path = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
if os.path.exists(font_path):
    font_prop = fm.FontProperties(fname=font_path)
    plt.rcParams['font.family'] = font_prop.get_name()
plt.rcParams['axes.unicode_minus'] = False

# 2. 보행자 그룹별 문헌 기반 모수 설정
# N = 250 per group, total 1,000
groups = ['어린이', '성인', '고령자', '휠체어·보조기구']
N_PER_GROUP = 250

agents = []
agent_id = 1

for grp in groups:
    for i in range(N_PER_GROUP):
        gender = np.random.choice(['남', '여'])
        
        if grp == '어린이':  # 초등학생 (만 7~12세)
            age = np.random.randint(7, 13)
            # 2017 성장도표 기준
            if gender == '남':
                height = np.random.normal(138.8, 10.0)
                mass = np.random.normal(36.0, 7.0)
            else:
                height = np.random.normal(139.1, 9.5)
                mass = np.random.normal(35.0, 6.5)
            leg_len = height * np.random.normal(0.44, 0.015)
            # 문헌: Chang et al.(2010), 도로교통공단(1992)
            v_des = np.clip(np.random.normal(1.05, 0.18), 0.55, 1.60)
            t_delay = np.clip(np.random.normal(1.8, 0.45), 0.9, 3.5)
            
        elif grp == '성인':  # 20~59세
            age = np.random.randint(20, 60)
            # 사이즈코리아 8차 (2020~2023)
            if gender == '남':
                height = np.random.normal(173.5, 5.5)
                mass = np.random.normal(74.0, 8.5)
            else:
                height = np.random.normal(160.8, 5.1)
                mass = np.random.normal(57.0, 7.0)
            leg_len = height * np.random.normal(0.455, 0.012)
            # 문헌: 한음 외(2020), 안계형 외(2006) - 평균 1.28~1.30, 하위 15% 1.00
            v_des = np.clip(np.random.normal(1.29, 0.19), 0.75, 1.85)
            t_delay = np.clip(np.random.normal(1.6, 0.35), 0.8, 3.0)
            
        elif grp == '고령자':  # 65~84세
            age = np.random.randint(65, 85)
            # 사이즈코리아 2022 고령자 8차 (70~84세)
            if gender == '남':
                height = np.random.normal(165.7, 5.6)
                mass = np.random.normal(66.8, 8.0)
            else:
                height = np.random.normal(152.1, 5.0)
                mass = np.random.normal(56.7, 7.5)
            leg_len = height * np.random.normal(0.443, 0.014)
            # 문헌: 한음 외(2020) - 노인 3,188명 평균 1.12, 15% 0.85; 서금열 외(2017) 출발지연 1.58초
            v_des = np.clip(np.random.normal(1.12, 0.21), 0.50, 1.65)
            t_delay = np.clip(np.random.normal(2.1, 0.55), 1.0, 4.2)
            
        else:  # 휠체어·보조기구
            age = np.random.randint(40, 85)
            device_type = np.random.choice(['수동휠체어', '전동휠체어', '지팡이·보행보조차'], p=[0.35, 0.35, 0.30])
            if gender == '남':
                height = np.random.normal(167.0, 6.0)
                mass = np.random.normal(68.0, 8.0)
            else:
                height = np.random.normal(154.0, 5.5)
                mass = np.random.normal(57.0, 7.5)
            leg_len = height * 0.44
            # 문헌: 한음 외(2020) 보조장치 0.88m/s (15% 0.70m/s); Boyce(1999) 수동 0.69, 전동 0.89
            if device_type == '수동휠체어':
                v_des = np.clip(np.random.normal(0.72, 0.16), 0.35, 1.15)
                t_delay = np.clip(np.random.normal(2.4, 0.60), 1.2, 4.5)
            elif device_type == '전동휠체어':
                v_des = np.clip(np.random.normal(0.92, 0.18), 0.50, 1.35)
                t_delay = np.clip(np.random.normal(2.0, 0.50), 1.0, 4.0)
            else:  # 지팡이/보행기 고령자
                v_des = np.clip(np.random.normal(0.75, 0.15), 0.35, 1.10)
                t_delay = np.clip(np.random.normal(2.5, 0.65), 1.2, 4.8)

        agents.append({
            'agent_id': agent_id,
            'group': grp,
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

# 3. Pymunk 물리엔진 기반 횡단 시뮬레이션
# 각 보행자를 질량(m)을 가진 강체로 두고, 전방 추진력(F = m * (v_des - v)/tau), 노면 마찰 및 보행 가속 반영
def simulate_crosswalk_physics(agent, distance_m):
    space = pymunk.Space()
    space.gravity = (0, 0)  # 평면 2D (상하좌우가 아닌 지면 x축 이동)
    
    mass = agent['mass_kg']
    radius = 0.25  # 보행자 반경 25cm
    moment = pymunk.moment_for_circle(mass, 0, radius)
    body = pymunk.Body(mass, moment)
    body.position = (0, 0)
    
    shape = pymunk.Circle(body, radius)
    shape.friction = 0.7
    space.add(body, shape)
    
    dt = 0.05  # 물리 타임스텝 50ms
    current_time = 0.0
    tau = 0.6  # 가속 완화시간 (초)
    startup_delay = agent['startup_delay_s']
    v_des = agent['v_desired_mps']
    
    # 1) 출발 지연 시간 경과
    current_time += startup_delay
    
    # 2) 물리엔진 주행 루프
    while body.position.x < distance_m and current_time < 120.0:
        vx = body.velocity.x
        # 전방 추진력 F = mass * (v_des - vx) / tau
        # 최대 가속도 제한 (인체 물리 한계 ~1.5 m/s^2)
        target_acc = min(max((v_des - vx) / tau, -2.0), 1.5)
        force_x = mass * target_acc
        body.apply_force_at_local_point((force_x, 0), (0, 0))
        
        space.step(dt)
        current_time += dt
        
    return round(current_time, 2), round(body.velocity.x, 2)

# 4. 시나리오 설정 (경찰청 공식 기준)
# 8m (왕복 2차로), 15m (왕복 4차로), 22m (왕복 6차로)
scenarios = [
    {
        'name': '2차로(8m)',
        'dist_m': 8.0,
        'signal_normal_s': 7 + int(np.ceil(8.0 / 1.0)),      # 15초
        'signal_protected_s': 7 + int(np.ceil(8.0 / 0.8))    # 17초
    },
    {
        'name': '4차로(15m)',
        'dist_m': 15.0,
        'signal_normal_s': 7 + int(np.ceil(15.0 / 1.0)),     # 22초
        'signal_protected_s': 7 + int(np.ceil(15.0 / 0.8))   # 26초
    },
    {
        'name': '6차로(22m)',
        'dist_m': 22.0,
        'signal_normal_s': 7 + int(np.ceil(22.0 / 1.0)),     # 29초
        'signal_protected_s': 7 + int(np.ceil(22.0 / 0.8))   # 35초
    }
]

records = []
for sc in scenarios:
    dist = sc['dist_m']
    sig_norm = sc['signal_normal_s']
    sig_prot = sc['signal_protected_s']
    
    for idx, row in df_agents.iterrows():
        t_cross, v_final = simulate_crosswalk_physics(row, dist)
        comp_norm = (t_cross <= sig_norm)
        comp_prot = (t_cross <= sig_prot)
        
        records.append({
            'scenario': sc['name'],
            'distance_m': dist,
            'agent_id': row['agent_id'],
            'group': row['group'],
            'age': row['age'],
            'gender': row['gender'],
            'height_cm': row['height_cm'],
            'mass_kg': row['mass_kg'],
            'leg_len_cm': row['leg_len_cm'],
            'v_desired_mps': row['v_desired_mps'],
            'startup_delay_s': row['startup_delay_s'],
            'crossing_time_s': t_cross,
            'signal_normal_s': sig_norm,
            'completed_normal': comp_norm,
            'signal_protected_s': sig_prot,
            'completed_protected': comp_prot
        })

df_results = pd.DataFrame(records)
os.makedirs('crosswalk-study/data', exist_ok=True)
df_results.to_csv('crosswalk-study/data/simulation_results.csv', index=False, encoding='utf-8-sig')
print("Simulation finished. Rows:", len(df_results))
