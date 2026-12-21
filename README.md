# opt-skill

게임이론·알고리즘 대회·대규모 최적화 문제를 한국어로 분석하는 에이전트 스킬입니다. 문제를 모델링하고 후보 해를 찾은 뒤, 최적성을 증명하거나 실험으로 확인한 성능과 남은 간격을 보고합니다.

## 사용하기

Codex에서 사용하려면 작업할 프로젝트의 루트에서 실행하세요.

```sh
git clone https://github.com/seo-rii/opt-skill.git .agents/skills/opt-skill
```

Codex에서 `$opt-skill`을 선택한 뒤 요청하세요.

> $opt-skill로 모델 후보를 비교하고, 작은 입력에서 완전탐색과 대조해 줘. 최적성을 증명할 수 없다면 검증된 해와 상하한을 알려 줘.

다른 에이전트에서는 저장소 전체를 읽을 수 있는 곳에 두고 [SKILL.md](SKILL.md)를 시작점으로 지정하세요. 상대 경로를 유지해야 문서와 스크립트가 연결됩니다.

## 주요 자료

- [큰 문제 모델링](references/large-problems.md)과 [일곱 가지 예제](references/modeling-recipes.md)
- [게임 탐색](references/games.md), [균형](references/equilibria.md), [확률 게임](references/stochastic-games.md)
- [알고리즘](references/algorithms.md), [점수 개선](references/search.md), [실험 설계](references/experiments.md)
- [최적성 증명](references/proof.md), [Lean](references/lean.md), [검증 도구](references/tools.md)
- [Lean 게임이론](references/lean-games.md)과 [내시균형 검증 예제](scripts/lean-game/NashCertificate.lean)

## Lean에서 GameTheory 사용하기

Git과 [elan](https://github.com/leanprover/elan)을 준비한 뒤 `opt-skill` 폴더에서 실행하세요. 처음에는 네트워크 연결과 충분한 디스크 공간이 필요합니다. Lean 4.35.0과 외부 라이브러리의 버전을 고정해 두었습니다. 컴파일러와 빌드 캐시는 포함되어 있지 않습니다.

```sh
cd scripts/lean-game
lake exe cache get
lake build
```

[CheckNash.lean](scripts/lean-game/CheckNash.lean)은 `import GameTheory`로 시작해 `ExistsNashEq`의 타입과 공리를 출력합니다. [NashCertificate.lean](scripts/lean-game/NashCertificate.lean)은 같은 2×2 게임에서 정확한 균형, 균형을 깨는 이탈, 1/4-근사 균형을 증명합니다. 빌드 후 정리의 타입과 공리만 다시 보려면 같은 폴더에서 `lake env lean CheckNash.lean`을 실행하세요.

## 빠른 검산

Python 3.10 이상에서 저장소 루트를 기준으로 실행하세요.

```sh
echo '{"cost":[[4,1],[2,3]],"matching":[1,0],"u":[1,2],"v":[0,0]}' | python3 scripts/certificates.py assignment --require-exact
```

후보 배정 비용과 쌍대 하한이 모두 3인지 확인합니다. 분수 검산에는 Python 표준 라이브러리만 필요합니다. 행렬 게임의 자동 풀이에는 SciPy, SMT 예제에는 Z3, 형식 증명 예제에는 Lean 4가 필요합니다. 외부 도구는 별도로 준비하세요.
