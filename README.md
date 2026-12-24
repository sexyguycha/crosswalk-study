# 농촌 고령 보행자 및 교통약자 횡단보도 물리 시뮬레이션 연구

## 1. 연구 개요
- **목적**: 실제 현장에서 고령자·어린이·휠체어 이용자 등을 대상으로 위험한 횡단 실험을 진행하기 어려운 한계를 극복하기 위해, 국내 공식 통계(사이즈코리아, 경찰청 매뉴얼) 및 학술 문헌을 기반으로 **물리엔진(Pymunk) 기반 보행 시뮬레이션**을 구축하고, 보행신호 시간 내 횡단 가능 여부를 비교 분석한다.
- **대상 그룹**: 법적 연령 3구분(어린이 만 7~12세 / 성인 만 13~64세 / 고령자 만 65~84세) × 이동유형(보행 / 휠체어) = **6개 세부 그룹 × 각 200명 = 총 1,200명** (동일 시드 20261214)
- **비교 시나리오**
  - 횡단거리 3수준: 왕복 2차로(8m) / 4차로(15m) / 6차로(22m)
  - 신호 기준 3수준
    | 기준 | 설계 보행속도 | 8m | 15m | 22m |
    | --- | --- | --- | --- | --- |
    | 일반 | 1.0 m/s | 15초 | 22초 | 29초 |
    | 보호구역 (기존) | 0.8 m/s | 17초 | 26초 | 35초 |
    | **보호구역 (2020.11. 개정)** | **0.7 m/s** | **19초** | **29초** | **39초** |
  - 계절 시나리오: 평상시 / **여름-빗길(우산·강한 비, ×0.754)** / 겨울-눈(압설, ×0.927) / 겨울-빙판(결빙, ×0.834) + 민감도 3종(빗길 서두름 ×1.074, 빗길 약한 비 ×0.989, 겨울 빙판 보수적 ×0.80)
  - 총 실행 횟수: 1,200명 × 3거리 × 7시나리오 = **25,200회**

## 2. 재현 및 실행 방법
```bash
# 1. 필수 패키지 설치
pip install numpy pandas pymunk matplotlib

# 2. (기본) 6개 그룹 물리 시뮬레이션 → data/simulation_results_by_age.csv
python run_simulation_by_age.py
python analyze_by_age.py         # 그림 1~3

# 3. (확장) 개정 0.7 m/s 기준 + 겨울 시나리오 + 검증표
python run_simulation_extended.py    # data/simulation_results_extended.csv, summary_extended.csv,
                                     # winter_summary.csv, speed_distribution.csv
python analyze_extended.py           # plots/plot4, plot5, plot5b + data/validation_comparison.csv

# 4. (계절 통합) 여름 빗길 + 겨울 눈·빙판을 한 번에 → data/seasonal_summary.csv, plots/plot6
python run_seasonal_simulation.py    # data/seasonal_summary.csv, data/simulation_results_seasonal.csv
python analyze_seasonal.py           # plots/plot6_seasonal_comparison.png

# 5. 4그룹 이전 버전 (참고용)
python run_simulation.py && python analyze_data.py
```
- `viewer_3d.html`: Three.js 기반 3D 웹 시각화 뷰어 (브라우저로 바로 열어서 시나리오별 보행 시뮬레이션 재생 가능)

## 3. 파일 안내
| 파일 | 내용 |
| --- | --- |
| `run_simulation_by_age.py` | 1,200명 생성 + 3거리 물리 시뮬레이션 (일반·보호구역 0.8 기준) |
| `run_simulation_extended.py` | **확장판**: 개정 0.7 m/s 기준(산식값·올림·내림) + 겨울 시나리오 3종 |
| `run_seasonal_simulation.py` | **계절 통합판**: 평상시 + 여름 빗길 3종 + 겨울 3종 (같은 1,200명) |
| `analyze_seasonal.py` | 그림 6(계절 4조건 비교: 미완료율·평균±표준편차) 생성 |
| `analyze_by_age.py` | 기술통계 요약표 + 그림 1~3 |
| `analyze_extended.py` | 그림 4(신호 3종)·그림 5(겨울)·그림 5b(겨울 히스토그램) + 검증표 생성 |
| `data/summary_by_age.csv` | 6그룹 × 3거리 요약(평균·분산·표준편차·미완료율) |
| `data/summary_extended.csv` | **신호 기준 3종 비교**: 산식값/올림/내림 미완료율 포함 |
| `data/winter_summary.csv` | **계절별 비교**: 평상시·눈·빙판(+민감도) |
| `data/seasonal_summary.csv` | **여름 빗길 포함 계절 비교**: 평상시·빗길 3종·눈·빙판 2종 (+평상시 대비 증가초·%p) |
| `data/simulation_results_seasonal.csv` | 계절 통합 원자료(1,200명 × 3거리 × 7시나리오) |
| `data/validation_comparison.csv` | 문헌 실측치 대비 모형 검증 |
| `data/speed_distribution.csv` | 그룹별 속도·출발지연 분포(평균·분산·표준편차·하위 15%) |
| `results-tables.md` | 결과 전체 표(마크다운) |
| `validation-comparison.md` | 검증 방법·표·해석·한계 |
| `bongpyeong-crosswalks.md` | 봉평면 실제 횡단보도 후보 2곳 + 현장 조사 체크리스트 |
| `field-checklist.md` | 봉평면 2곳 현장 실측 기록표(줄자·스톱워치 3회·표지·보행자 수)·사진 3장 체크리스트·안전 수칙 |
| `info-request-draft.md` | 정보공개포털(open.go.kr) 정보공개청구 초안 2건(평창군청·평창경찰서) + 접수 절차 |
| `school-survey-draft.md` | 교내 '평균의 함정' 사전→자료→사후 설문 문항·A/B 대조 설계·1분 체감 활동·집계표 |
| `literature-data.md` | 공식 기준·국내외 문헌·겨울 노면·여름 빗길 문헌 정리 |
| `plots/` | 그림 1~6 |
| `poster-plan.md` | 포스터 설계서(A0 세로, 13~14 pt) |

## 4. 연구 방법 및 한계
1. **가상 데이터 및 물리 모델의 한계**: 본 연구의 데이터는 실제 횡단보도 실측 데이터가 아닌, 문헌의 평균·분포를 반영한 **가상 모집단**을 `Pymunk` 2D 강체 물리엔진에 적용해 산출한 모의실험 결과입니다. **실측이 아니라 모형 검증**입니다(`validation-comparison.md`).
2. **가속 및 인체 모델 가정**: 보행자는 출발 지연 후 최대 가속도 제한(1.5 m/s²) 하에 목표 보행속도에 도달하도록 모델링되었으며, `viewer_3d.html`의 3D 인체 모델은 검증된 생체역학 모델이 아닌 시각적 표현용 모델입니다.
3. **겨울·여름(빗길) 시나리오의 가정**: 노면·날씨 감속은 Fossum & Ryeng(2021)의 겨울 실측 비율과 Deng et al.(2017)의 빗길(우산 쓴 보행자) 실측 비율을 목표 속도에 곱한 것입니다. 출발 지연 변화는 반영하지 못했고, 휠체어 이용자에게도 같은 비율을 적용했습니다(겨울·빗길 휠체어 실측 자료 없음). **빗길 문헌은 방향이 갈려**(미국·이란은 비 올 때 3~7% 빨라짐, 타이완·중국·홍콩은 느려짐) 두 방향을 모두 계산해 두었습니다(`data/seasonal_summary.csv`).
4. **고교 통계 교육과정 준수**: 결과 분석 및 포스터용 통계 지표는 고등학교 교육과정 범위 내인 **평균, 분산, 표준편차, 상대도수, 히스토그램**으로만 구성하였습니다.
5. **정책 제안의 범위**: 미완료 비율이 높은 구간의 신호 연장 필요성은 관할 경찰청 및 지자체의 현장 검토가 필요한 정책 제안으로 다룹니다. 실제 신호 시간은 현장 측정이 필요합니다.
