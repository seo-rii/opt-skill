# 계산과 증서 검사 도구

## 목차

1. 목적별 명령 고르기
2. 기존 네 가지 계산
3. 경로·유량·배정 증서
4. 균형·상관분포·MDP 증서
5. 불가능성과 형식 증명
6. 반례 탐색과 대전
7. 도구를 추가할 때

## 1. 목적별 명령을 골라라

**증서**는 실제 답과 함께 제출해 그 답의 경계를 확인할 추가 정보다. 최단경로의 정점별 값, 최대유량의 컷, 배정의 행·열 가중치가 예다. 값을 찾는 과정이 복잡해도 증서 검산은 간단할 수 있다.

이 스킬의 폴더를 기준으로 아래 명령을 사용하라. 다른 작업 폴더에서는 스크립트에 절대 경로를 붙여라. 문제별 파일은 작업 폴더에 저장하고 스킬 자체는 유지하라. Python 3.10 이상에서 동작한다. 소스가 읽기 전용이면 필요한 스크립트와 같은 폴더의 의존 파일을 함께 복사하라.

| 목적 | 명령 |
|---|---|
| 승패·무승부, 제로섬 혼합, LP 상하한, 실험 차이 | `python3 scripts/opt.py 모드 case.json` |
| 최단경로, 최대유량, 배정, NE·CE·CCE, 할인 MDP, 불가능 증서 | `python3 scripts/certificates.py 모드 case.json` |
| 증서의 완전한 성공을 종료코드로도 요구 | `certificates.py` 명령 뒤에 `--require-exact`를 추가하라. |
| 더 좋은 해나 점화식의 반례를 검사 | `python3 scripts/smt_check.py model.smt2` |
| 작은 Lean 최적성 정리 | `lean scripts/Optimality.lean` |
| Lean 유한 게임과 내시균형 검사 | [전용 프로젝트](lean-games.md)에서 `lake build` 후 `lake env lean CheckNash.lean`과 `lake env lean NashCertificate.lean`을 실행하라. |
| 사용자 코드 대조와 반례 축소 | `scripts/stress.py`의 find를 불러라. |
| 고정 상대들과 선후공 교대 평가 | `scripts/arena.py`의 compare를 불러라. |

두 JSON 명령은 파일명을 생략하면 표준 입력을 읽는다. 아래 중 해당 모드의 JSON 한 개를 case.json에 넣어라. 인덱스는 0부터 센다. 정수 또는 `"2/3"` 같은 분수를 쓰면 계산을 정확히 유지한다. JSON 소수도 입력한 십진수 자체로 정확히 읽으며, 측정값이 가진 불확실성을 없애 주지는 않는다.

**정상 실행과 증명 성공을 구별하라.** `exact=false`인 결과도 정상 출력될 수 있다. JSON의 exact, gap, 이탈 이득을 읽어라. certificates의 `--require-exact`는 충분한 증서면 0, 유효하지만 미증명인 결과면 1, 입력·계산 오류면 2로 끝난다. infeasible 모드는 `infeasible=true`를 성공으로 읽는다.

모든 증서의 적용 대상은 입력한 수학 모형이다. 원문을 잘못 옮겼다면 원문 답을 보장하지 않는다. 이 검사는 분수 연산으로 부등식을 확인하며, Lean 커널이 이 Python 프로그램을 증명했다는 뜻은 아니다.

## 2. 기존 네 가지 계산

### graph

```json
{"edges":[[],[1],[1,0],[2],[2,4]],"terminal_wins":false}
```

`python3 scripts/opt.py graph case.json`으로 검사하라. edges[i]에 한 수 뒤의 정점 목록을 넣어라. 매번 차례가 바뀌며 무한 진행은 무승부다. 막힌 사람이 이기면 terminal_wins를 true로 바꿔라. 결과 wdl은 L,D,W,L,D다. 2에서 0으로 가면 이긴다. 추천 수가 없으면 move가 null이다.

Python에서 [exact.py](../scripts/exact.py)의 solve_graph에 해시 가능한 상태 목록과 다음 상태 함수를 넣을 수도 있다. 다음 상태가 모두 목록에 있어야 한다. 추가 턴, 확률, 정점마다 다른 종료 보상은 이 간단 모드에 들어 있지 않다.

### matrix

```json
{"A":[[2,-1],[-3,4]],"p":["7/10","3/10"],"q":["1/2","1/2"]}
```

행이 최대화하는 2인 제로섬이다. `opt.py matrix`의 lower와 upper는 모두 1/2이고 exact는 true다. 차이가 남으면 worst_column과 best_row로 약점을 보라. payoff 하나만으로 최적성을 판단하지 마라.

p와 q를 둘 다 생략하면 SciPy linprog로 후보를 찾아 원래 행렬에서 분수로 검산한다. 큰 상수항이나 스케일은 정확한 양의 아핀 변환으로 정규화한다. 해 후보의 분수 복원에 실패해 gap이 남을 수 있다. exact가 false면 그대로 보고하거나 유리수 솔버를 쓰라. SciPy가 없어도 확률을 직접 넣는 검산은 가능하다.

### lp

```json
{"sense":"max","A":[[1,1],[1,0]],"b":[4,2],"c":[3,2],"x":[2,2],"y":[2,1],"integer":true}
```

x가 후보, y가 제약의 가중치다. `opt.py lp`에서 value와 dual은 10이다. 최대화는 x,y≥0, Ax≤b, Aᵀy≥c인 표준형이다. 최소화는 Ax≥b, Aᵀy≤c다. 행의 방향을 바꾸려면 양변에 −1을 곱하라. 등식은 두 부등식으로 넣어라.

integer는 **모든 x가 정수일 때만** 켜라. 목적 계수도 정수이면 상한은 내리고 하한은 올릴 수 있다. 일부 변수만 정수인 모형은 연속 완화의 경계와 후보의 정수 조건을 각각 검사하라.

### pairs

```json
{"sense":"min","rows":[[101,10,8],[102,12,13],[103,9,7]]}
```

각 행은 [독립 입력 ID, 기준 점수, 후보 점수]다. `opt.py pairs`에서 mean_gain이 1이면 비용이 평균 1 감소했다. ID 102에서 악화됐다. 시드 묶음을 다시 뽑아 얻는 approx_ci95의 끝점도 분수 문자열이다. 산술이 정확해도 구간의 통계적 보장은 근사다.

같은 입력의 변형을 독립 표본으로 세지 마라. 공식 점수가 비율·순위 등으로 합쳐지면 그 집계를 따로 계산하라. 세 입력은 사용법 예시이며 일반적인 성능 판단에는 정보가 부족하다.

## 3. 경로·유량·배정 증서

### shortest

```json
{"n":4,"edges":[[0,1,3],[1,2,-1],[0,2,5],[3,3,-1]],"source":0,"target":2,"path":[0,1],"h":[0,3,2,null]}
```

`certificates.py shortest`를 실행하라. 각 간선은 [출발,도착,비용]이고 path는 **간선 번호**다. 평행 간선을 구별한다. h(v)−h(u)≤비용을 검사하고 h(목표)−h(시작)를 하한으로 쓴다. 실제 경로 길이와 같으면 최단이다. 위 결과는 2다.

출발에서 도착으로 가는 보행에 들어갈 수 없는 정점은 null이어도 된다. 위 3번 정점의 음수 사이클은 이번 답에 영향을 주지 않는다. 출발에서 도달할 수 있고 그곳에서 목표로도 갈 수 있는 음수 사이클이 있으면 유한한 최단 보행 증서를 만들 수 없다. 이 모드는 정점·간선 반복이 가능한 보행을 검증하며 단순 경로 제약은 다루지 않는다.

### maxflow

```json
{"n":4,"edges":[[0,1,3],[0,2,2],[1,2,1],[1,3,2],[2,3,3]],"source":0,"target":3,"flow":[3,2,1,2,3],"cut":[0]}
```

edges는 [출발,도착,용량], flow는 각 간선의 흐름, cut은 시작점 쪽 정점 집합이다. 용량과 보존을 확인하고 흐름값 5와 컷 용량 5를 맞춘다. 중간 정점의 양이 보존되지 않으면 실패다. 단일 상품·하한 없는 유향 최대유량의 증서다. 하한이나 정점별 수요가 있으면 올바르게 변환하고 역변환도 검사하라.

### assignment

```json
{"cost":[[4,1],[2,3]],"matching":[1,0],"u":[1,2],"v":[0,0]}
```

정방 비용 행렬의 모든 행과 열을 한 번씩 배정하는 최소화다. matching[i]는 i행에 배정한 열이다. 모든 uᵢ+vⱼ≤costᵢⱼ와 실제 비용을 검사한다. 위 후보 비용과 하한은 3이다. 금지된 조합, 직사각형 배정, 여러 개 배정은 이 형식으로 전환한 이유를 먼저 설명하라. 잠재값 u,v는 음수여도 된다.

## 4. 균형·상관분포·MDP 증서

### nash

```json
{"A":[[3,0],[0,2]],"B":[[2,0],[0,3]],"p":["3/5","2/5"],"q":["2/5","3/5"]}
```

A는 행의 보상, B는 열의 보상이다. 다른 사람이 분포를 유지할 때 모든 순수 이탈을 검사한다. 두 이탈 이득이 모두 0이므로 위의 독립 혼합은 내시균형이며 양쪽 기대 보상은 6/5다. deviation_gains 중 양수가 있으면 해당 best_responses가 반례다. 전략을 일부만 넣은 표라면 그 표 안의 균형만 검사된다. 위 예제와 동일한 보상·확률에 대한 Lean 증명은 [NashCertificate.lean](../scripts/lean-game/NashCertificate.lean)에 있다.

### correlated

```json
{"A":[[3,0],[0,2]],"B":[[2,0],[0,3]],"joint":[["1/2",0],[0,"1/2"]],"concept":"ce"}
```

같은 행동을 반반 추천하는 공동 분포다. 자기 추천을 받은 뒤 바꾸는 이탈을 검사하려면 ce, 추천 전 고정행동으로 바꾸는 이탈을 검사하려면 cce를 써라. 위는 CE다. 주변 분포를 독립적으로 뽑게 바꾸지 마라.

- max_constraint_gain은 개별 추천별 부등식 하나의 최대 위반이다.
- deviation은 그 부등식의 증인이다. max_conditional_gain을 달성하는 증인과는 다를 수 있다.
- deviation_gains는 각 사람의 전체 이탈 규칙이 얻는 최대 이득이다. CE에서는 추천마다 최선의 변경을 골라 합친다. CCE에서는 추천과 무관한 최선의 고정행동이다.
- exact가 true이면 해당 균형 조건이 모두 성립한다. CE의 개별 부등식 위반을 전체 이탈 이득의 상한으로 쓰지 마라.

### mdp

```json
{"gamma":"1/2","rewards":[[1,0],[0]],"transitions":[[[1,0],[0,1]],[[0,1]]],"value":[2,0]}
```

상태별 행동의 즉시 기대 보상과 모든 다음 상태의 확률을 넣어라. 할인율은 0 이상 1 미만이고 완전 관측의 유한 MDP다. 종점은 보상 0의 자기 순환으로 표현할 수 있다. 위에서 0번 상태는 1점을 받고 그대로 있는 행동이 최적이며 가치가 2다.

Bellman 잔차 residual을 ρ라 하면 value_error_bound는 ρ/(1−gamma)다. 선택한 policy의 잔차도 따로 검사하고 policy_loss_bound에 보수적인 정책 손실 상한을 낸다. policy를 생략하면 value에 탐욕적인 행동을 고른다. value_exact만 true이고 policy가 나쁘면 exact는 false다.

γ=1, 평균 보상, 무한 행동, 숨은 정보, 적의 행동은 이 모드에 들어 있지 않다. 수식의 고정점이 있다고 그 문제에도 이 오차 경계를 적용하지 마라.

## 5. 불가능성과 형식 증명

### infeasible

```json
{"A":[[1],[-1]],"b":[1,-2],"y":[1,1]}
```

`certificates.py infeasible`은 Ax≤b의 실수 해가 없음을 확인한다. y≥0으로 더한 좌변이 0인데 우변이 −1이므로 모순이다. nonnegative=true를 쓰면 모든 변수 x≥0이며 가중 좌변의 계수가 전부 음이 아니어도 된다.

정수 해가 없는 것만으로 이 증서가 존재하는 것은 아니다. 실수 완화가 불가능하면 정수도 불가능하다. 양수 y를 몇 개 찾지 못했다는 이유로 해가 있다고 결론 내리지 마라.

### Z3

```bash
python3 scripts/smt_check.py scripts/packing.smt2
python3 scripts/smt_check.py scripts/takeaway.smt2
```

하나의 신뢰하는 SMT-LIB 제약 집합을 넣고 마지막에 (check-sat)를 한 번만 써라. Z3 실행 파일, Python z3-solver 또는 시스템 libz3 중 하나가 필요하다. 기본 제한은 각 질의 10초다. sat이면 변수값을 출력해 원문에 대입하라. unsat이면 **입력한 식**이 불가능하다. 무엇의 반례를 식으로 썼는지 [솔버 모델링](solver-modeling.md)에 따라 확인하라. unknown과 시간 초과는 증명 성공이 아니다.

### Lean

```bash
lean scripts/Optimality.lean
```

[Optimality.lean](../scripts/Optimality.lean)에 구체적인 10점 최적성과 일반적인 상한 증서 정리가 있다. Lean 4.35.0과 4.37.1에서 실행해 공리 출력을 확인했다. 실행 환경의 Lean 버전에 맞춰 다시 검사하라. 프로젝트 안에서는 lake env lean을 사용할 수 있다. [Lean 절차](lean.md)를 함께 읽어라.

### Lean에서 GameTheory를 사용할 때

[CheckNash.lean](../scripts/lean-game/CheckNash.lean)은 `#check ExistsNashEq`와 `#print axioms ExistsNashEq`를 실행한다. [빌드 및 적용 절차](lean-games.md)에 따라 해당 파일이 있는 폴더에서 Lake로 빌드하라. Mathlib과 외부 라이브러리가 필요하다. 값 하나를 검산하는 요청이라면 위 nash 모드로 시작해도 된다.

## 6. 반례 탐색과 대전

- [stress.py](../scripts/stress.py)의 find에 입력 목록, 독립 기준 풀이, 후보 풀이를 넘겨라. valid는 합법 입력, smaller는 더 작은 입력 후보, size는 크기를 정의한다. 반복 가능해야 한다. equivalent에서 여러 정답의 합법성과 점수를 비교할 수 있다.
- reduced는 정해진 축소 방법과 예산에서 남은 반례다. 더 작은 반례가 존재할 수 있다. 예외·시간 초과는 별도 실패이며, 일반적으로 입력을 줄이면 시간 초과가 사라질 수 있다.
- C++는 허용 표준으로 실제 컴파일하라. 예를 들어 `g++ -std=c++20 -O2 solution.cpp -o solution`을 실행하라. 실제 바이너리의 출력·종료·시간을 검사하고 Python 번역본의 성공으로 대체하지 마라.
- [arena.py](../scripts/arena.py)의 compare에는 매번 초기화하는 play(선공,후공,시드)를 연결하라. 그 함수는 두 점수를 순서대로 돌려준다. 제한시간과 잘못된 행동 벌점은 공식 심판에서 처리하라.
- 기준과 후보를 동일한 상대·시드·선후공에서 비교한다. 평균과 차이, CI 끝점은 Fraction이다. 큰 기준점수의 작은 개선량도 유지한다. 시각화에서만 필요한 경우 소수로 바꿔라.
- scripts/arena.py를 직접 실행하면 세 상대, 200개 시드, 2,400판 예제를 돌린다. ci95는 고정된 상대 목록과 독립 시드에 대한 근사 구간이다. 자세한 가정은 [실험 설계](experiments.md)를 읽어라.

## 7. 도구가 더 필요할 때

모든 외부 패키지를 한꺼번에 설치할 필요는 없다. 문제에서 필요한 기능과 현재 환경의 지원을 확인하라.

| 필요한 기능 | 검토할 도구 |
|---|---|
| 정수·논리·스케줄 제약 | [OR-Tools CP-SAT](https://developers.google.com/optimization/cp/cp_solver), [Z3](https://github.com/Z3Prover/z3) |
| 연속·정수 선형계획과 검산 | SciPy/HiGHS, PyGambit, 정확한 분수 증서 |
| 게임 탐색·불완전정보 | [OpenSpiel](https://github.com/google-deepmind/open_spiel) |
| 조합게임과 수열 가설 | [impartial-games](https://github.com/beling/impartial-games), [CGSuite](https://github.com/aaron-siegel/cgsuite), [OEIS](https://oeis.org/) |
| 형식 증명 | [Lean 공식 지침](https://github.com/leanprover/skills), [Lean LSP](https://github.com/oOo0oOo/lean-lsp-mcp), [조합게임](https://github.com/vihdzp/combinatorial-games), [EconCSLib](https://github.com/gametheoryinlean/EconCSLib) |
| 튜닝·전략 코드 개선 | Optuna, Pahcer, ShinkaEvolve, ALE-Bench |

외부 도구의 버전, 입력 의미, 오차 기준을 기록하라. 기능 설명만 읽고 실행했다고 보고하지 마라. 외부 도구는 이 스킬과 함께 설치되지 않는다.
