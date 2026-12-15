# CROMA 실습 키트 — i-SMR, SKN3 (APR1400)

강의 실습용 CROMA 입력 모음. 모델(재료·셀·핀·집합체·격자)을 파일로 한 번만 두고, 계산 케이스는
`include:`로 모델을 불러 바꿀 것만 쓴다. 기준 코드: **CROMA 0.3.4**, SPHINCS 0.9.9. (아래 "검증"은 0.3.2 때 한 것이고, 0.3.4에서는 25개 케이스 모두 입력 검사를 통과했다.)

## 구성

```
kit/<core>/                      core = ismr | skn3
  lib.yaml                       단면적 라이브러리 경로 (다른 머신에서는 이 줄만 바꾼다)
  model/
    model.yaml                   모델 전체: 이 파일 하나만 include
    materials.yaml               재료 (id 접두어가 CROMA form을 정함: UO2* → uo2, MOD*/COO* → 물)
    cells.yaml                   핀 셀 (내용으로 이름: U495, UG4, GA08, IT, GT / F_314, FG8_200, GT_SE …)
    pins.yaml                    핀 = 같은 이름의 셀 하나
    assemblies.yaml              집합체 종류별 pin_map (핀 이름으로 그린 그림)
    geometry.yaml                격자 기하 (num_pin, pitch, part, 대칭, gap, albedo, spacer grid)
  state/hfp.yaml                 고온 전출력 상태 (mod_temp, fuel_temp, power, pressure)
  option/solver.yaml             수송 계산 설정과 출력 (ray, CMFD, boron, xenon, output)
  option/xs.yaml                 단면적 표용 연소 단계와 분기 (HYBRID 입력)
  cases/<집합체>.yaml             집합체 하나의 단면적 표 계산 = 위 파일들 include + lp_map
```

케이스 파일은 이렇게 짧다:

```yaml
include: [../lib.yaml, ../model/model.yaml, ../state/hfp.yaml, ../option/solver.yaml, ../option/xs.yaml]
core:
  lp_map: [[B1]]
```

## 실행

```bash
cd kit/skn3/cases
croma --yaml-test B1.yaml          # 입력만 검사
hybrid.make B1.yaml                # CROMA 실행 → HYBRID → B1.hbd (+ 자가시험)
hybrid.make B1.yaml --dhc          # DHC 이력 계산까지
```

계산 장치는 입력에 있다: `option/solver.yaml`의 `device: gpu`. CPU로 돌리려면 케이스에
`option: {device: cpu}`를 더한다. hybrid.make는 케이스 파일을 그대로 CROMA에 넘긴다.

## 바꾸는 법 (병합 규칙)

include된 파일은 그 자리에 들어가고, 맵은 키 단위로, `id`가 있는 목록은 id 단위로 병합된다. 케이스에
같은 id를 다시 쓰면 그 항목만 바뀐다.

```yaml
include: [../lib.yaml, ../model/model.yaml, ../state/hfp.yaml, ../option/solver.yaml]
core:
  lp_map: [[B1]]
  mod_temp: 565.0                  # 상태 하나만 바꾸기
material:                          # 재료 하나만 바꾸기 (농축도)
  - {id: UO2_314, density: 10.313, temperature: 960.95, type: fuel, depletable: true,
     isotope_unit: weight_percent, isotopes: {U235: 3.5}}
```

`option/xs.yaml`을 빼면 연소·분기 없이 한 상태만 계산한다(빠른 실습용).
`.out`의 `-INP` 절에 include된 모든 파일이 경로와 함께 그대로 기록된다.

## 내용과 출처

| core | 집합체 | 출처 (변환 전 덱) |
|---|---|---|
| ismr | A00 A01 A21 A45 A55 A65 B81 B82 BL1 BL2 E11 E18 H42 I42 M18 M19 (17×17, octant) | `corefollow/ismr/higa/croma_make/*_HFP.yaml` (PRAGMA HIGA 입력에서 변환, 원자수밀도) |
| skn3 | A0 B0 B1 B2 B3 C0 C1 C2 C3 (16×16, quarter, 1주기) | `corefollow/apr1400/skn3/croma_make/0[1-9]_dec_DCD_APR1400_*_edu.yaml` |

- 라이브러리: CROMA 0.3.4는 DeCART의 `decart.lib`를 직접 읽는다(`/opt/bin/decart.lib`). 0.3.2용 대응
  라이브러리 `croma-sg-47g-decart.h5`는 0.3.4에서 퇴역되어 입력 단계에서 거부된다. 결과는 같다(같은
  집합체를 0.3.1 + `decart.lib`와 0.3.2 + 대응 라이브러리로 돌린 k 295개의 차이 최대 0.1 pcm, 출력 자릿수).
- SKN3의 두 번째 제어봉(CRS)의 분기 id는 `CR2 VARIATION …`이다. HYBRID는 분기 id로 제어봉 종류를 읽으므로,
  원본처럼 두 제어봉이 같은 id(`CONTROLLED VARIATION`)를 쓰면 한 종류로 섞인다.
- 재료 값은 원본 그대로다. 원본에서 같은 id(`UO2N`, `UO2Z`, `UO2G`)가 집합체마다 다른 조성을 가졌던
  SKN3 연료만 내용으로 이름을 바꿨다: `UO2_314` = 3.14 w/o, `UO2G8_200` = 2.00 w/o + Gd₂O₃ 8 w/o.
- 검증: 모든 키트 케이스가 원본 덱과 같은 결과를 낸다(아래 "검증").
- 제외: SKN3 X 계열(X0–X8, 후속 주기)은 원본 덱에서 집합체 id가 겹쳐(`C3`) 이번 판에서 뺐다.
  `albedo: 1e-09`(옛 변환기 잔재)는 모두 지웠다(반사 경계 0).

## 검증

`corefollow/lecture_kit_build/gate/`에서 원본 25개 덱과 키트 케이스 25개를 CROMA 0.3.2로 계산해 비교했다.

| 관문 | 결과 |
|---|---|
| CPU 16 스레드, 초기 상태 1개: 출력의 k와 `.croma`의 모든 수치 데이터셋 | 25쌍 모두 **비트 동일** |
| GPU, 연소·분기 전체(295 / 432 상태) | k 차이 최대 0.1 pcm. 데이터셋 차이는 같은 원본 덱을 두 번 돌린 차이와 같은 크기(GPU 실행은 비트 재현되지 않음) |
| `hybrid.make I42.yaml` / `--dhc` (i-SMR) | PASS / PASS |

## 알려진 문제

- **hybrid.make 재사용 판단**: hybrid.make는 케이스 파일의 내용만 보고 이전 결과를 다시 쓸지 정한다. include된
  파일(`materials.yaml` 등)만 고쳤다면 `.croma`를 지우고 다시 돌린다.
- **SKN3 자가시험**: B1 단면적 표의 자가시험에서 제어봉 + 감속재 온도 602 K 분기 8개 상태가 30 pcm 기준을
  넘는다(30–41 pcm; 함수화 재구성 오차 최대 2 %). 원본 덱에서도 같다.
- **SKN3 DHC**: B4C 제어봉 이력은 핵종 목록에 B10이 더해져 HYBRID DHC 점검(S3 "nuclide list differs from the
  base")에 걸린다. 기준 덱의 첫 상태(제어봉 없음)와 비교하기 때문이다. CRS 제어봉과 i-SMR(AIC)은 통과한다.
