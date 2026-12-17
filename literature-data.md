# 공공데이터 및 국내외 문헌 조사 정리 (출처 및 접근성 구분)

## 1. 공식 기준 및 공공데이터 (누구나 무료 열람 가능)
1. **행정안전부 주민등록 인구통계 (2026년 11월 기준)** — 평창군 고령인구 현황
   - 강원특별자치도 평창군 총인구 39,766명 중 65세 이상 **15,605명(39.2%)** (전국 평균 22.3%, 초고령사회 기준 20%의 약 2배)
   - 출처: https://jumin.mois.go.kr/etcStatOldAge.do
2. **한국교통안전공단 · 한국도로교통공단 TAAS (2024년 기준)** — 고령 보행자 교통사고 통계
   - 전체 보행자 교통사고 사망자 920명 중 65세 이상 고령자 **616명(67.0%)** (2020년 57.5% → 2024년 67.0% 지속 증가)
   - 고령 보행 사망자 중 **346명(56.2%)**이 도로 횡단 중 발생
   - 출처: https://taas.koroad.or.kr/sta/acs/gus/selectTfcacdOccrrncSttusAnnual.do?menuId=WEB_KMP_
3. **경찰청 (2017 / 2020.11. 개정)**, 「교통신호기 설치·관리 매뉴얼」 제3장 신호기 설치장소 및 운영
   - 전체 녹색시간 `T = Ts + Tf = t + L / V1`
   - `t` (초기진입시간): 보통 7초 (인지반응시간 고려 최소 4초 이상)
   - `V1` (설계 보행속도): 일반 지역 **1.0 m/s**, 교통약자 보호구역 **0.8 m/s** (2020.11.30. 개정 매뉴얼에서 **0.7 m/s**로 강화)
   - 녹색점멸시간 `Tf = L / V2` (`V2 = 1.3 m/s`), 횡단거리 `L`은 소수점 이하 **절상**
   - 법적 연령 기준: 「도로교통법」 제2조 제23호(어린이: 13세 미만), 제11조 및 「노인복지법」(노인: 65세 이상)
   - **개정 0.7 m/s 조항 원문 확인**: "보행속도는 보행자의 안전을 고려하여 1.0 m/s를 적용하되, 어린이 보호구역, 노인보호구역 등 교통약자를 위한 보행신호 운영 시 0.7 m/s의 보행속도를 적용한다." — 매뉴얼 해당 면을 그대로 옮겨 둔 2차 자료로 확인 (https://humus.tistory.com/45)
   - **소수 처리 주의**: 매뉴얼 산식에 따라 2·4·6차로(8·15·22 m)를 계산하면 `18.43`·`28.43`·`38.43`초입니다. 신호등은 1초 단위로 운영되므로 **올림한 19·29·39초를 적용값**으로 두고, 산식값 그대로와 내림값(18·28·38초)의 미완료율도 함께 계산해 결론이 반올림 방식에 좌우되지 않는지 확인했습니다(`data/summary_extended.csv`). 매뉴얼이 `T` 자체의 소수 처리를 명시하는지는 원문에서 확인하지 못해, "1초 단위 운영 → 올림"이라는 실무 관행을 적용값으로 삼았습니다.
4. **산업통상자원부 국가기술표준원 (2022, 2023)**, 「제8차 한국인 인체치수조사 (사이즈코리아, 2020~2023)」
   - 성인(20~69세) 및 고령자(70~84세, 1,014명) 신장·체중·다리길이 분포
   - 출처: 산업통상자원부 보도자료 (https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/167052/view)
5. **질병관리청·대한소아청소년과학회 (2017)**, 「소아청소년 성장도표」
   - 만 7~12세 어린이 및 만 13~18세 청소년 신장 백분위수

## 2. 학술 논문 출처 (학생이 직접 전문을 구하기 어려운 유료·학술DB 자료 포함)
*아래 논문들은 초록 및 공개 인용 수치를 바탕으로 시뮬레이션 모수 설정에 활용하였으며, 포스터·보고서 참고문헌에 원출처를 명시합니다.*

1. **한음·조혜림·문성철·윤성범·박순용 (2020)**, 「노인보호구역 보행자녹색시간 산정을 위한 보행속도 기준 개선」, *한국ITS학회논문지*, 제19권 제4호, pp.45-54.
   - URL: https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART002621242
   - 활용 수치: 서울 4,857명 실측 (일반인 평균 1.29 m/s · 하위 15% 1.01 m/s, 노인 평균 1.12~1.13 m/s · 하위 15% 0.85 m/s, 보행보조장치 사용자 평균 0.88 m/s · 하위 15% 0.70~0.73 m/s).
2. **서금열·최재성·정승원·연준형·김정민 (2017)**, 「단일로 횡단보도에서의 고령보행자 횡단특성과 사고에 관한 연구」, *한국도로학회논문집*.
   - URL: https://dspace.kci.go.kr/handle/kci/1719102
   - 활용 수치: 900명(고령자 450명, 비고령자 450명) 실측 기반 고령자 출발 지연(start-up delay) 평균 1.58초.
3. **박창수 (2013)**, 「경주시 노령층의 횡단보도 통행속도와 횡단거리의 상관관계에 관한 연구」, *경주연구*, 제22집 1호, pp.18-26. *(유료 학술DB earticle)*
   - URL: https://www.earticle.net/Article/A200432
   - 활용 수치: 60세 이상 노령층 63명 현장조사 하위 15% 보행속도 0.81 m/s.
4. **안계형·김은정·이용일·정준하·김영찬 (2006)**, 「횡단보도 보행신호시간 산정에 관한 연구」, *대한교통학회지*.
   - URL: https://dspace.kci.go.kr/handle/kci/112150
   - 활용 수치: 서울시 16개 지역 일반 보행자 평균 1.30 m/s, 하위 15% 1.11 m/s, 인지반응시간 평균 2.24초.
5. **황덕수·오영태·이상수·김태호 (2008)**, 「교통약자를 고려한 보행 신호시간 산정모형 개발에 관한 연구」, *대한교통학회지*, 제26권 제1호, pp.181-190.
   - URL: https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART001223448
   - 활용 내용: 어린이·고령자 보행속도 및 인지-반응시간 특성 비교.
6. **김보성·서원호 (2016)**, 「영상 추적을 통한 교통약자 보행행태 및 속도 분석」, *대한교통학회 제74회 학술발표회*, pp.607-610. *(유료 학술DB DBpia)*
   - URL: https://www.dbpia.co.kr/journal/articleDetail?nodeId=NODE07623503
   - 활용 내용: 수동휠체어·전동휠체어·시각장애인 구분 보행 특성.
7. **Sharifi, M. S., et al. (2017)**, "A large-scale controlled experiment on pedestrian walking behavior involving individuals with disabilities", *Travel Behaviour and Society*, (Boyce et al., 1999 인용 포함). *(해외 유료 저널)*
   - URL: https://doi.org/10.1016/j.tbs.2017.03.003
   - 활용 수치: 수동휠체어 평지 평균 0.69 m/s, 전동휠체어 평균 0.89 m/s.

## 3. 겨울철(눈·결빙) 노면 보행속도 실측 문헌 ★신규

포스터의 "봉평면 겨울철 시나리오"에 쓴 감속률의 근거입니다. 모두 **실제 사람을 측정한** 연구이며, 저자·연도·학술지·DOI를 함께 적어 두었습니다.

1. **Fossum, M., & Ryeng, E. O. (2021)**, "The walking speed of pedestrians on various pavement surface conditions during winter", *Transportation Research Part D: Transport and Environment*, 97, 102934.
   - DOI: https://doi.org/10.1016/j.trd.2021.102934
   - 노르웨이 트론헤임, 2019.11~2020.3, **관측 2,498건**, 평지(경사 0%) 모형
   - 노면별 평균 보행속도: 아스팔트 **1.51** / 압설(compact snow) **1.40** / 2~8 cm 적설 **1.38** / 자갈 뿌린 얼음 **1.36** / 맑은 얼음 **1.26** m/s
   - 아스팔트 대비 감속: 압설 −0.11, 적설 −0.13, 자갈 얼음 −0.15, 맑은 얼음 **−0.26 m/s(−16.6%)**
   - 그 밖에: 기온 1℃ 오르면 0.01 m/s 감소, 남성이 0.08 m/s 빠름, **보행기(walker) 사용 노인은 0.33 m/s 느림**, 아이젠 착용 시 +0.08 m/s
2. **Willberg, E., Fink, C., & Toivonen, T. (2022)**, "The 15-minute city for all? – Measuring individual and temporal variations in walking accessibility", *Journal of Transport Geography*, 106, 103521.
   - DOI: https://doi.org/10.1016/j.jtrangeo.2022.103521
   - 핀란드 헬싱키, 20 m 구간 스톱워치 측정, 2021년 가을(건조) vs 2021년 겨울
   - 성인 기준 5.15 km/h = 100%로 볼 때: 압설 **−2.1%**, 2~8 cm 적설 **−5.6%**, 자갈 뿌린 얼음 **−13.0%**
   - 65세 이상: 건조 4.26 km/h(성인보다 **−17.2%**), 자갈 뿌린 얼음에서 3.50 km/h → **성인 기준 −32.0%** (= 노인 자신의 건조 상태 대비 **−17.8%**)
   - **얼음이 눈보다 보행속도에 더 큰 영향**을 준다는 결론
3. **Fossum, M., Hillnhütter, H., & Ryeng, E. O. (2022)**, "Winter walking – the effect of winter conditions on pedestrians' step length and step frequency", *Transportmetrica A: Transport Science*.
   - DOI: https://doi.org/10.1080/23249935.2022.2122760
   - 관측 **1,551건**. 보폭: 아스팔트 0.79 m → 압설·적설·자갈 얼음 0.73·0.73·0.71 m → **얼음 0.64 m(약 15 cm 감소)**
   - 얼음에서는 보행빈도가 분당 약 4걸음 **증가**(넘어지지 않으려는 행동), 그럼에도 보폭 감소가 더 커서 **속도는 느려짐**
4. **오카와도 외 4인 (2014)**, 「고령자의 전도 불안 경감을 향한 동기 노면에서의 보행 기초 실험」, *제30회 한지기술심포지엄*(삿포로, 2014.12), CTC 14-II-064.
   - PDF: https://www.tsurutsuru.jp/paper/2014_264.pdf
   - 삿포로, 노인 13명(65세 이상 8명) + 성인, 10 m 측정 구간, 인공 노면(무설·압설·氷板)
   - 일상 겨울 신발 기준: 노인 **1.58 → 1.56 → 1.08 m/s**, 성인 **1.74 → 1.60 → 1.31 m/s**
   - **얼음판에서 무설·압설보다 20~30% 느려짐** (노인 −31.6%, 성인 −24.7%)
   - 아이젠(스파이크) 착용 시 얼음판에서도 노인 1.54 m/s까지 회복
5. (참고) **Takamiya, N. et al.**, "Analyses of walking characteristics in winter and falling accidents in Sapporo" — 겨울 노면 중 **물이 고인 슬러시**에서 가장 느리고, 얼어붙은 노면보다 슬러시가 더 큰 방해가 된다는 결과(초록만 확인).
   - URL: https://www.taylorfrancis.com/chapters/edit/10.1201/9781003761679-75/

### 우리가 채택한 겨울 감속 계수와 가정

| 시나리오 | 속도 계수 | 근거 | 비고 |
| --- | --- | --- | --- |
| 겨울-눈(압설) | **×0.927** | Fossum & Ryeng(2021) 압설 1.40 ÷ 아스팔트 1.51 | 헬싱키 2~8 cm 적설 −5.6%(×0.944)와 비슷한 범위 |
| 겨울-빙판(결빙) | **×0.834** | Fossum & Ryeng(2021) 맑은 얼음 1.26 ÷ 아스팔트 1.51 (−16.6%) | 헬싱키 자갈 얼음 −13.0%(성인)와 삿포로 노인 −31.6%의 중간 |
| (민감도) 빙판 보수적 | ×0.800 | 오카와도 외(2014) 노인 −31.6% 수준에 가깝게 | 결론이 감속률 선택에 좌우되지 않는지 확인용 |

**가정으로 둔 것 (포스터 한계에 그대로 적을 것)**
- 겨울에도 **출발 지연과 가속 특성은 평상시와 같다**고 두었습니다(겨울철 출발 지연 실측 자료를 찾지 못함).
- **휠체어 이용자에게도 같은 감속 비율을 적용**했습니다(겨울 노면 휠체어 실측 자료 없음). 실제로는 바퀴가 미끄러져 **더 느려질 가능성이 큽니다**.
- 눈은 '압설'을 기준으로 했습니다. **폭설·슬러시**는 더 느립니다(문헌 5).
- 제설·염화칼슘·모래 살포 여부는 반영하지 못했습니다. 아이젠 착용 효과(+0.08 m/s)도 넣지 않았습니다.
- 감속률은 속도에만 곱했습니다. 실제로는 **보폭이 줄고 걸음 빈도가 늘어** 걸음걸이 자체가 달라지지만, 우리 모형은 일정 속도로 걷는 것으로 단순화했습니다.

## 4. 여름철(빗길·강우) 보행속도 실측 문헌 ★신규

포스터의 "봉평면 여름철 빗길 시나리오"에 쓴 감속 계수의 근거입니다. **겨울과 달리 빗길 문헌은 방향이 갈립니다.** 비를 피하려고 **빨라지는** 연구(미국·이란)와, 우산·젖은 노면 때문에 **느려지는** 연구(타이완·중국·홍콩)가 함께 있어, 어느 쪽을 택하느냐에 따라 결론이 달라집니다. 그래서 두 방향을 모두 적어 두었습니다.

### 4-1. 느려진다는 실측 (아시아 횡단보도 현장·통제실험)

1. **Deng, H.-Y., Lam, W. H. K., Tam, M. L., Zhang, P., & Sumalee, A. (2017)**, "Pedestrian Behavior at Signalized Crosswalks in Rainy Conditions: Calibration and Simulation", *Journal of the Eastern Asia Society for Transportation Studies*, Vol.12, pp.1346~ (J-STAGE 12_1346).
   - PDF: https://www.jstage.jst.go.jp/article/easts/12/0/12_1346/_pdf
   - 홍콩이공대 옥외 실험장 통제실험(2016.5.26·5.27·6.11), 참가자 120명 이상, 살수기로 인공 강우
   - **우산을 쓴 보행자의 자유보행속도: 강우 0.10 mm/h에서 73.60 m/min(1.23 m/s) → 15.00 mm/h에서 55.50 m/min(0.925 m/s)** = **×0.754**
   - 같은 논문이 Chang et al.(2011)을 인용해 "비가 안 올 때 1.22 m/s, 비 올 때 0.85 m/s"를 근거로 제시
2. **Chang, C.-Y., Woo, T. H., & Wang, S.-F. (2011)**, "Analysis of Pedestrian Walking Speeds at Crosswalks in Taiwan", *Journal of the Eastern Asia Society for Transportation Studies*, Vol.9, pp.1186~ (J-STAGE 9_1186).
   - PDF: https://www.jstage.jst.go.jp/article/easts/9/0/9_0_1186/_pdf/-char/en
   - 타이완 4개 도시(타이베이·신주·타이중·가오슝) 8개 교차로, **5,235명** 비디오 관측(성인 13~64세만 대상)
   - 날씨별 성인 평균 보행속도: 맑음 **1.19(여)·1.25(남)**, 흐림 1.24·1.21, **비 0.85·0.85 m/s**, 하위 15%는 비 올 때 0.66·0.70 m/s
   - 맑은 날(1.22) 대비 **비 오는 날 −30%(×0.70)**. 논문 결론: "사람들은 추운 날 더 빨리 걷지만, 비 오는 날에는 더 느리게 걷는다"
3. **Yang, H., Lu, S., Li, Y., Chen, X., & Wang, L. (2024)**, "Characteristics and a Simulation Model of Self-organizing Behavior of Pedestrian Flow at Crosswalk under Rainy Condition", *Journal of Transport Information and Safety* (中国), 2024년 제2호.
   - DOI: https://doi.org/10.3963/j.jssn.1674-4861.2024.02.014
   - 중국 횡단보도 현장 관측(맑음 vs 약·보통 비) 후 속도 분포 비교
   - **비가 오면 0.5~1.25 m/s 구간 비율이 58.80% 늘고, 1.25~2.0 m/s 구간은 24.37% 줄어 속도 분포가 낮은 쪽으로 이동(p<0.001)**
   - 다만 우산이 없거나 공간이 부족한 **8.05%**는 2.0~2.5 m/s로 오히려 더 빨리 건넘
4. **Xie, S., Li, Y. C., Wong, S. C., & Lam, W. H. K. (2017)**, "Experimental study on pedestrian flow characteristics at crosswalks under rainy conditions", *22nd International Conference of the HKSTS*(홍콩, 2017.12).
   - PDF: https://ira.lib.polyu.edu.hk/bitstream/10397/102617/1/Lam_Experimental_Study_Pedestrian.pdf
   - 통제실험 108명, 97개 시나리오. 우산 **비율**이 늘수록 흐름 평균속도가 떨어짐
   - 우산 비율 0 → 1/3 → 2/3 → 1: **0.98 → 0.89 → 0.83 → 0.76 m/s**(우산만 쓴 상태 ×0.78). 우산이 점유 면적을 늘려 밀도가 0.94 → 0.57명/㎡로 떨어지기 때문
   - ※ 같은 실험에서 **우산이 없는** 보행자는 오히려 빨라짐(아래 4-2 참고)

### 4-2. 빨라진다는 실측 (서두름 효과)

5. **Knoblauch, R. L., Pietrucha, M. T., & Nitzburg, M. (1996)**, "Field Studies of Pedestrian Walking Speed and Start-Up Time", *Transportation Research Record* 1538, pp.27–38.
   - DOI: https://doi.org/10.1177/0361198196153800104 (같은 조사 원자료 표: FHWA(1995) 「Older Pedestrian Characteristics for Use in Highway Design」, https://rosap.ntl.bts.gov/view/dot/68163)
   - 미국 4개 도시 16개 신호횡단보도, **7,123명(65세 이상 3,665명)** 스톱워치 실측. 날씨를 맑음·이슬비·비·눈으로 구분
   - **65세 이상 평균: 맑음 4.03 → 이슬비 4.08 → 비 4.33 → 눈 4.41 ft/s** (비에서 **+7.4%**, 1.23 → 1.32 m/s)
   - 65세 미만: 4.82 → 4.98 → **5.24** → 5.24 ft/s(+8.7%). 신호를 지킨 사람만 보면 65세 이상 3.91 → 4.07 ft/s(+4.1%)
   - **고령자를 따로 나눈 유일한 빗길 실측**인데, 방향은 '빨라짐'이다
6. **Bargegol, I., Najafi Moghaddam Gilani, V., Hosseinian, S. M., & Habibzadeh, M. (2022)**, "Pedestrians Crossing and Walking Speeds Analysis in Urban Areas under the Influence of Rain and Personality Characteristics", *Journal of Advanced Transportation*, 2022, 7768160.
   - DOI: https://doi.org/10.1155/2022/7768160
   - 이란 라슈트, **14,490명**(맑음 12,559 / 비 1,931), CCTV 10.5시간
   - 신호교차로 횡단보도: 맑음 하위 15% 0.97·평균 1.16 → **비 1.05·1.24 m/s**(평균 +6.9%)
   - 우산 유무는 대부분 시설에서 유의한 차이가 없었음(여성이 신호교차로에서만 유의)
7. **Bagheri Movahhed, M., Ayoubinejad, J., Najjari Asl, F., & Feizbahr, M. (2020)**, "The Effect of Rain on Pedestrians Crossing Speed", *CRPASE* Vol.6 No.3.
   - PDF: https://crpase.com/archive/CRPASE-Vol-06-issue-03-10891214.pdf
   - 이란 라슈트 신호교차로 2곳 **4,381명**; 비 올 때 횡단속도가 유의하게 **더 빠름**
   - 하위 15% 속도가 비 올 때 남 **+3.0%**, 여 **+21.5%**; 비 올 때 평균 1.24 m/s
8. **Shirani, A., Shiran, G. R., & Naderan, A. (2024)**, "Evaluation of Factors Affecting Pedestrian Walking Speed in Pedestrianized Areas (Case Study: Tehran City)", *International Journal of Transportation Engineering*.
   - URL: https://www.ijte.ir/article_210516.html
   - 테헤란 보행자전용구역 **5,805명**(맑음 4,935 / 비 870), 2019년 3개월
   - 권장값: 맑음 하위 15% 0.79·평균 1.09 → 비 0.99·**1.12 m/s**

### 4-3. 왜 갈리는가 — 몸의 움직임을 본 실험(보조 근거)

- **Menant, J. C., Steele, J. R., Menz, H. B., Munro, B. J., & Lord, S. R.**, "Effects of walking surfaces and footwear on temporo-spatial gait parameters in young and older people", *Gait & Posture* — 젊은 10명·고령 26명. **고령자는 젖은 노면에서 더 보수적인 보행**(짧은 보폭, 긴 양발지지 시간)을 보임. https://pubmed.ncbi.nlm.nih.gov/19041245/
- **Lockhart, T. E., Spaulding, J. M., & Park, S. H. (2007)**, "Age-related slip avoidance strategy while walking over a known slippery floor surface", *Gait & Posture*, 26(1), 142–149 — 젊은 14명·고령 14명. 미끄러운 노면에서는 보폭·마찰 이용·뒤꿈치 속도가 줄고, **고령자는 걸음을 조정하는 데 한 걸음이 더 필요**. https://doi.org/10.1016/j.gaitpost.2006.08.009
- **Peintner, J. B., Manger, C., Álvarez, I., & Riener, A. (2025)**, "Enhancing Pedestrian Realism in Adverse-Weather Driving Simulations Using Motion Capture Data", *ACM*(VR 실험) — 횡단 속도가 **비+우산+휴대전화 1.40 / 비+우산+캐리어 1.48 / 비+우산 없음 1.57 m/s**로, 우산을 들면 느려짐. https://doi.org/10.1145/3744335.3758507
- **Kulmala, R., & Salusjärvi, M. (1987)**, "The effect of weather conditions on pedestrians' risk taking" — 비가 오면 보행자가 평균 **8% 짧은** 차량 간격을 받아들임(우산 쓴 사람은 더 긴 간격). 위험 감수 행동이 늘어나는 근거.

### 우리가 채택한 여름 빗길 계수와 가정

| 시나리오 | 속도 계수 | 근거 | 비고 |
| --- | --- | --- | --- |
| 여름-빗길(약한 비) | **×0.989** | Xie et al.(2017) 우산 없는 보행자 0.95 → 0.94 m/s | 약한 비는 거의 영향 없음(참고용) |
| **여름-빗길(우산·강한 비)** | **×0.754** | Deng et al.(2017) 우산 쓴 보행자 73.60 → 55.50 m/min (강우 0.10 → 15 mm/h) | 타이완 Chang et al.(2011) ×0.70과 같은 범위 |
| (민감도) 빗길 서두름 | ×1.074 | Knoblauch et al.(1996) 65세 이상 4.03 → 4.33 ft/s(+7.4%) | 결론이 문헌 방향 선택에 좌우되는지 확인용 |

**방향이 갈리는데 왜 '감속'을 기본으로 했나**
- 빨라지는 쪽(미국·이란)은 **비를 피해 서두르는** 효과이고, 느려지는 쪽(타이완·중국·홍콩)은 **우산 + 젖은 노면** 효과입니다. 봉평면처럼 보행자가 드물고 우산을 쓴 고령자가 단독으로 건너는 조건은 뒤쪽에 가깝다고 보았습니다.
- 신호시간은 **안전한 쪽(느린 쪽)**에 맞춰야 하므로 보수적인 감속 시나리오를 기본으로 두고, 반대 방향(×1.074)도 함께 계산해 **어느 문헌을 택해도 결론이 유지되는지** 확인했습니다(`data/seasonal_summary.csv`의 '여름-빗길(서두름 가정)' 행).

**가정으로 둔 것 (포스터 한계에 그대로 적을 것)**
- 빗길 감속비도 **고령자·어린이·휠체어 모두에 같은 비율로** 적용했습니다. 고령자만 따로 잰 빗길 실측은 Knoblauch et al.(1996) 하나뿐이고 방향이 반대입니다.
- **강우 세기**는 Deng et al.(2017)의 15 mm/h(시간당 15mm, 집중호우 수준)를 기준으로 했습니다. 장마의 약한 비는 이보다 영향이 작습니다(같은 표의 ×0.989 행).
- **출발 지연과 가속 특성은 비가 와도 평상시와 같다**고 두었습니다(빗길 출발 지연 실측 자료 없음).
- 우산을 든 팔 때문에 **보폭·걸음 빈도가 달라지는 것**은 넣지 않았고, 일정 속도로 걷는 모형으로 단순화했습니다.
- 젖은 노면의 **미끄럼 자체(넘어짐 위험)**는 속도 모형에 들어가지 않습니다. 이 점은 빗길이 겨울 빙판보다 '덜 위험하다'고 말할 수 없는 이유입니다.

## 5. 문헌 실측치 대비 우리 모형 검증

- 검증표 본문: `validation-comparison.md`
- 원자료: `data/validation_comparison.csv`
- 요지: 고령자(보행) 느린 15%의 4차로(15m) 횡단시간이 **실측 기반 이론값 19.23초 vs 모형 19.27초(+0.2%)**로 거의 일치했습니다. 다만 **출발 지연은 문헌(1.58초)보다 길게(2.10초)** 두어 미완료율이 실제보다 높게 나올 수 있습니다.
- **이 검증은 실측이 아닙니다.** 문헌의 실측 분포를 모형에 넣고 모형이 같은 값을 재현하는지 본 것입니다.

## 6. 확인하지 못한 것 (추측해서 쓰지 않기)

- 봉평면 후보 횡단보도 2곳의 **실제 보행자 신호 시간**(녹색·녹색점멸·적색) — 현장 측정 필요 (`bongpyeong-crosswalks.md`)
- 후보 2곳의 **정확한 횡단거리** — 지도 영상 측정값(6.6 m / 10.6 m, ±1~2 m)일 뿐, 현장 줄자 측정 필요
- 매뉴얼이 `T`(전체 녹색시간)의 소수점 처리를 규정하는지 — 원문 해당 면 확인 필요(현재는 1초 단위 운영에 맞춘 올림값을 적용값으로 사용)
- 농촌 고령자의 겨울철 보행속도 **국내** 실측치 — 국내 자료를 찾지 못해 노르웨이·핀란드·일본 연구를 근거로 사용
- **국내(한국) 빗길 보행속도 실측치** — 국내 자료를 찾지 못해 타이완·홍콩·중국·미국·이란 연구를 근거로 사용
- **우산을 쓴 고령자**의 횡단보도 보행속도 실측치 — 노면·우산 연구(4-3)는 실험실 보행이라 횡단 상황 값이 아님
- 빗길에서 고령자의 **출발 지연**이 평상시와 같은지 — 확인하지 못해 '같다'고 가정
