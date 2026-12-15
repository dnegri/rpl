# 실습 A — CROMA (1시간 30분)

i-SMR 집합체와 2D 노심을 노트북 CPU로 계산하고, 결과 파일에서 k, 핀 출력, 단면적을 꺼내 본다.
시간은 8 스레드 기준(빠른 워크스테이션 / 보통 노트북 추정).

| 파일 | 내용 |
|---|---|
| `lib_essm.yaml`, `lib_sg.yaml` | 라이브러리 한 줄. 덱의 `include:`에서 바꿔 끼운다 |
| `laptop.yaml` | `option: {device: cpu}` — 키트 덱은 GPU를 쓰도록 되어 있다 |
| `a1_essm.yaml`, `a1_sg.yaml` | 집합체 I42 (17×17, Gd 핀 포함) 한 상태 |
| `a1_depletion.yaml` | 같은 집합체를 22 GWd/tHM까지 연소 |
| `a3_core.yaml` | i-SMR 2D 1/4 노심 (연료 A1–A8, 반사체 R1–R9) |
| `croma_tools.py` | `.croma` 읽기 도우미 (k 목록, 핀 지도, 노심 지도, 집합체 출력) |
| `a2_results.py`, `a3_core_map.py` | 결과 꺼내기 예제 (그림 저장) |

## A1. 집합체 계산과 라이브러리 비교 (20분)

```bash
cd practice/croma
croma --yaml-test a1_essm.yaml     # 입력만 검사: 오류는 한 번에 줄 번호와 함께
croma a1_essm.yaml                 # ESSM      : k = 0.986543  (3 s / 10 s)
croma a1_sg.yaml                   # Subgroup  : k = 0.985229  (3 s / 10 s)
croma a1_depletion.yaml            # 0–22 GWd/tHM, 10 상태 (17 s / 1–2 분)
```

- `.out`: 맨 앞 `-INP`에 덱과 include된 파일이 모두 그대로 남는다. 끝의 요약 표에서 상태별 k를 본다.
- 두 라이브러리의 차이(약 130 pcm)와 공명 계산 시간(`-TIME`의 `RESONANCE`)을 비교한다.
- 해 보기: `a1_essm.yaml` 끝에 재료 하나를 덮어써 농축도를 4.95 → 4.5 w/o로 바꾼다 (k 0.986543 → 0.957197).

```yaml
material:                          # 같은 id는 필드 단위로 병합된다: 바꿀 핵종만 쓴다
  - {id: UO2_495, isotopes: {U235: 1.04538e+21, U238: 2.19050e+22}}   # 원자수밀도 (/cm3)
```

  병합 규칙: include된 맵은 키 단위로, `id`가 있는 목록은 id 단위·필드 단위로 합쳐진다. 그래서 단위가 다른
  `isotope_unit: weight_percent`로 바꾸면 기존 원자수밀도 핵종과 섞여 입력 오류가 난다. 단위를 바꾸려면 새
  id의 재료와 셀·핀을 따로 만든다.

## A2. `.croma`에서 결과 꺼내기 (25분)

```bash
python a2_results.py a1_depletion.croma
```

- 상태별 k (Gd가 타면서 18 GWd/tHM 근처까지 오르다 내려간다) → `a1_depletion_k.png`
- 핀 출력 지도 (안내관 자리는 빈칸, Gd 핀은 낮다) → `a1_depletion_power.png`
- 핀별 열군 흡수 단면적 Σa(4군) → `a1_depletion_xs.png`

파이썬에서 직접:

```python
import croma_tools as ct
f = ct.open_croma("a1_depletion.croma")
ct.list_cases(f)                                  # state, branch, burnup, k
f["state_001/case_001"].attrs["keff"]             # 한 상태의 k
p = ct.pin_map(f, "power", state=5)               # 17×17 핀 출력
s = ct.pin_map(f, "macro/nu_fission", group=4)    # 핀별 νΣf, 4군
list(f["state_001/case_001/plane_001/assembly_001/macro"])   # 들어 있는 단면적
```

## A3. 2D 노심 (45분)

```bash
croma a3_core.yaml                 # k = 1.029823  (25 s / 2–3 분)
python a3_core_map.py a3_core.croma
```

- 집합체 출력 표는 `.out`의 `NORMALIZED 2D ASSEMBLY POWER DISTRIBUTION`과 같은 값이다.
- `a3_core_pins.png`: 1/4 노심 핀 출력 (최대 1.476).
- 해 보기
  - `lp_map`에서 집합체 두 개를 맞바꾸고 k와 출력 분포 변화를 본다.
  - `include:`의 `lib_essm.yaml`을 `lib_sg.yaml`로 바꿔 라이브러리 차이를 노심에서 본다.
  - `core.mod_temp`를 바꿔 감속재 온도 효과(pcm/K)를 계산한다.

빠른 실습을 위해 ray 간격 0.05 cm, 제논 없음으로 두었다 (원래 예제: 0.01 cm, 제논 과도).
