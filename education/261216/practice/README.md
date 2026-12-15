# 실습 — CROMA, HYBRID, SPHINCS (i-SMR)

| 순서 | 시간 | 내용 | 폴더 |
|---|---|---|---|
| A | 1시간 30분 | CROMA: 집합체 계산(라이브러리 2종), `.croma`에서 결과 꺼내기, 2D 노심 — k, 핀 출력, 단면적 | `croma/` |
| B | — | HYBRID + SPHINCS: 단면적 표 생산(핀별·노달), 1·2주기 노심, 제어봉 위치 탐색, flexible 운전, ITC 등 계수, 제어봉 고착 | `sphincs/` (준비 중) |

## 준비 (노트북, CPU)

1. **프로그램**: CROMA 0.3.4, HYBRID 0.9.9, SPHINCS 0.9.9 (Windows는 각 릴리스의 `*-windows-x64.zip`).
   압축을 풀고 실행 파일 폴더를 PATH에 넣는다.
2. **단면적 라이브러리** → `practice/lib/`에 둔다 (CROMA가 덱 폴더부터 위로 올라가며 `lib/`까지 찾는다).
   - ESSM: `croma-essm0-47g-e71-1.0.1.v5.h5`
   - Subgroup: `decart.lib` (CROMA 0.3.4는 `decart.lib`를 직접 읽는다. 0.3.2용 `croma-sg-47g-decart.h5`는 쓰지 않는다)
3. **Python**: `pip install numpy h5py matplotlib`
4. 이 폴더(`practice/`)와 옆의 `kit/`를 같은 위치에 둔다 (실습 덱이 `../../kit/ismr/...`을 include한다).

```
261216/
  kit/ismr/...           i-SMR 모델 (재료, 셀, 핀, 집합체 16종, 상태, 계산 설정)
  practice/
    lib/                 라이브러리 2개 파일
    croma/               실습 A
    sphincs/             실습 B
```

문제가 생기면 <https://github.com/dnegri/rpl-support> 에 남긴다.
