# meet-rag

AI Hub 국회 회의록 데이터로 만드는 한국어 RAG 질의응답 시스템. 데이터 명세는 `docs/data.md`에 있다.

## 명령

한 줄에 명령 하나와 호출법만 적는다. 옵션·절차·한도는 SLICE 문서나 DECISIONS에 두고 경로만 단다. SLICE가 끝나면 그 조각의 호출법만 여기에 추가한다. 매 세션 읽히는 파일이라 특정 작업에서만 쓰는 세부가 쌓이면 다른 지시가 묻힌다. 빠른 확인은 dev-small로 한다.

- 환경: `uv sync --extra cpu` (GPU 환경은 `--extra cu126`)
- 비밀 값: Doppler(project `meet-rag`, config `dev`, 저장소에 `doppler setup`으로 연결). `rag.*` 실행과 노트북 커널은 `doppler run -- uv run python -m …`처럼 앞에 붙인다(API 키, `HF_HOME`). LangSmith 추적 값 `LANGSMITH_TRACING`은 그 앞에 붙인다(켜고 끄는 기준: D-71). `.env`는 쓰지 않는다(지난 코드의 예외: ADR-0068). "환경 변수 …이(가) 없다"로 멈추면 사용자에게 알리고 `doppler run --`을 붙여 다시 실행한다. 셸에서 `doppler`를 찾지 못하면 winget 설치 경로(`%LOCALAPPDATA%\Microsoft\WinGet\Packages\Doppler.doppler_*\doppler.exe`)로 부른다
- 테스트·린트: `uv run pytest -q`, `uv run ruff check .`
- 최종 설정 확인: `uv run python -m rag.show_config [+exp=current …]` (EXP 상속을 모두 푼 설정을 YAML로 출력, 보간 `${…}`은 그대로)
- 데이터 적재: `uv run python -m rag.ingest` (→ `data/processed/`)
- 평가 분할: `uv run python -m rag.splits` (→ `data/splits/`)
- 값 사전: `uv run python -m rag.meta_dict` (확인용 파일. 검색·생성의 조건 추출은 실행 때 코퍼스에서 직접 만든다(S12), slices/10-speaker-fields.md)
- 질의 조건: `uv run python -m rag.conditions [search.queries=summary_q|multidoc]` (→ `data/conditions/` 확인용 파일. 검색·생성은 실행 config의 추출기로 직접 뽑는다(S12), slices/11-query-conditions.md)
- 채점: `uv run python -m rag.eval.score --run <순위.csv> --layer dev-small|dev-full [--out <결과.json> [--overwrite]]` (순위 파일 열 `qid`, `rank`, `doc_id`)
- 판정: `uv run python -m rag.eval.compare --base <기준.csv> --cand <후보.csv> [--out <결과.json> [--overwrite]]` (dev-full 고정)
- 생성 설정 판정: `uv run python -m rag.gen_eval.compare --base <기준 judge.jsonl> --cand <후보 judge.jsonl> [--out <결과.json> [--overwrite]]` (gen-full 고정, 같은 judge 설정만, slices/27-gen-compare.md)
- 발언자 표시(S29): 생성·judge 명령에 `speakers.mode=head|marks`(기본 off), 기준 judge 지시는 `+exp=current`의 설정을 따른다. 집계 `uv run python -m rag.speakers [--gen <생성 기록.jsonl>]` (slices/29-speakers.md)
- multi-doc 채점·비교: `uv run python -m rag.eval_multi.score --run <순위.csv> [--out <결과.json> [--overwrite]]`, `rag.eval_multi.compare --base <기준.csv> --cand <후보.csv>` (순위는 `rag.search index.scope=full search.queries=multidoc`, slices/09-multidoc-eval.md)
- 인덱스: `uv run python -m rag.index index.scope=dev-small|full [embedding.device=cuda embedding.dtype=float16]` (full은 Colab L4 약 21분. 옵션: slices/04-index.md)
- 검색: `uv run python -m rag.search [index.scope=full]` (질의 임베딩 캐시가 없을 때: slices/05-retrieve.md)
- test 1회(S13): 실행을 마쳤고 다시 돌리지 않는다. 절차·명령·결과는 slices/13-test-run.md, D-39
- 생성 test 1회(S46): 실행을 마쳤고 다시 돌리지 않는다. 절차는 slices/46-gen-test.md, 결과는 D-90
- judge 변형 시험(S53): `PYTHONUTF8=1 LANGSMITH_TRACING=false doppler run -- uv run python -m rag.gen_eval.perturb +exp=current` (gen-full 표본 답변을 망가뜨려 같은 judge로 다시 채점, slices/53-judge-perturb.md)
- 생성: `uv run python -m rag.generate +exp=current ask.qid=<dev qid>` (`current`는 지금 기준 EXP의 별칭 `configs/exp/current.yaml`. 검색은 `+exp`의 설정. 재정렬 점수 파일이 있는 dev 질의만, 경로·옵션: slices/06-generate.md, slices/14-gen-eval.md. 5xx는 서버 상태부터 확인)
- 생성 평가(S14): `uv run python -m rag.gen_eval.generate +exp=current` → `rag.gen_eval.judge` → `rag.gen_eval.report` (같은 override, 기본은 판정용 세트 dev-full 330질의(D-50), 반복은 `gen_eval.gen_rep`·`judge.rep`, 비용·시간: slices/24-variance.md)
- 블라인드 확인(S25): 1질의 검수 뒤 중단(D-51). 표본·집계 도구 `uv run python -m rag.gen_eval.blind +exp=exp017 [--score]` (S25 기록, slices/25-blind-baseline.md)
- multi-doc 질의(S8·G3): 생성을 마치고 동결했다(D-15). 다시 만들 때의 절차는 slices/08-multidoc-queries.md, 하네스 ADR-0017\~0024, 작업자 정의·실행 순서는 ADR-0049 이전 git 이력
- Hugging Face: `hf …` (pyenv shim에 가려 멈추면 `~/.local/bin/hf`로 부른다. 스킬·규칙: meet-rag 스킬 "Hugging Face 작업" 절, ADR-0087)
- 화면 검증: `aside` (`%LOCALAPPDATA%\Aside\CLI\current\aside.exe`. 규칙: meet-rag 스킬 "화면 검증" 절, ADR-0089)
- 채팅 API(S35, S48): `LANGSMITH_TRACING=true doppler run -- uv run --extra cpu --extra app python -m rag.app +exp=current retriever.rerank.enabled=false` (화면 없이 API만 연다, 시작 약 2분, slices/48-remove-gradio-ui.md)
- Space 배포(S38): `deploy/space/`와 `src/`, `configs/`를 `ingyoun/meet-rag`에 `hf upload`. 커밋한 코드를 올리고, 올릴 폴더에만 파일 `COMMIT`을 만들어 그 커밋을 넣는다(저장소에 두면 로컬 기록의 커밋이 틀린다, S49). 구간 파일 `uv run python -m rag.speakers --export-spans`. Dataset은 `deploy.dataset_revision` 커밋을 내려받는다(D-84). 시크릿 `HF_TOKEN`이 필요하다, slices/38-hf-space.md, slices/39-zerogpu-rerank.md
- 대화 이어 가기 표본 실행(S51): `LANGSMITH_TRACING=false doppler run -- uv run python -m rag.multiturn_check +exp=current retriever.rerank.enabled=false [app.multiturn.check.split=dev|check]` (→ `data/multiturn/runs/`, 방식 비교 override: slices/51-evidence-reuse.md)
- 화면 배포(S39b): `deploy/web/`을 Git 연결로 Vercel `meet-rag`에 배포한다. CLI는 `vercel`, 저장소 루트에서 `vercel deploy`를 하지 않는다(`data/`가 올라갈 수 있다). 병합 전 확인은 미리보기 주소, slices/39b-vercel-front.md

한글 출력이 깨지면 `PYTHONUTF8=1`로 실행한다. 파일은 `encoding="utf-8"`로 연다.

## 금지

- `src/rag/eval/`, `src/rag/eval_multi/`와 `configs/config.yaml`의 `multidoc.eval`, G3 동결 세트를 정하는 `configs/multidoc/g3_exclude.yaml`, `paths.multidoc_frozen`(D-15), 동결 sha `multidoc.frozen_sha256`(D-62), `configs/eval/`, `data/splits/`를 수정하지 않는다. 바꿔야 하면 사용자 승인 후 DECISIONS.md에 기록한다
- test 분할의 질의를 읽거나 test 점수를 계산하지 않는다. test는 검색 단계와 생성 단계 종료 시 사용자 지시로 단계마다 1회만 실행한다. 검색 단계 1회는 S13에서 마쳤고(D-39), 생성 단계 1회는 S46 경로로 마쳤다(D-90)
- `docs/SPEC.md`의 평가 프로토콜은 사용자 승인 없이 바꾸지 않는다
- 파라미터를 코드에 직접 쓰지 않는다. `configs/`로만 바꾸고, 실험 설정은 `configs/exp/expNNN.yaml`에 둔다. 채택마다 바뀌는 값(지금 기준 EXP, 프롬프트 버전, 기준 결과 경로)도 명령·테스트 기대값·하네스 절차 문서에 적지 않는다. 지금 기준은 별칭 `configs/exp/current.yaml`과 DECISIONS 머리 줄 두 곳에만 두고, 명령은 `+exp=current`, 테스트는 config에서 값을 읽고, 문서는 머리 줄을 가리킨다(PR #180 리뷰, ADR-0076)
- HF에서 받는 모델·토크나이저(임베딩, 리랭커 등)는 `configs/`에 revision(커밋 해시)을 고정하고, 불러오는 코드는 revision을 `rag.index.pinned(...)`로만 넘긴다(커밋 해시가 아니면 받기 전에 멈춤). 고정하지 않으면 같은 설정이 다른 가중치를 받아 재현되지 않는다. `tests/test_revisions.py`가 점검한다. API로 부르는 생성·judge 모델은 고정할 수 없어 모델 이름과 제공자를 기록한다(D-46)
- AI Hub 데이터(코퍼스·질의·라벨·분할)는 처리 목적으로 외부 API(Google AI Studio, OpenRouter, 생성 평가 judge용 opencode Go(D-38), 추적용 LangSmith(D-72), 화면 검증용 Aside(D-77, 평가 질의 제외), 배포용 Hugging Face(비공개 Dataset에 저장하고 공개 Space에서 처리, D-79, D-92, D-93, 라벨·질의 제외))와 Colab에 보낼 수 있다. 허용 처리처 목록은 이 줄에만 두고(`docs/SPEC.md` 자원 제약과 `protocol-guard` P6은 이 줄을 가리킨다), 더하거나 바꾸려면 사용자 승인 후 DECISIONS에 기록한다(D-72). 금지하는 것은 공개다: 저장소 커밋, 노트북·로그·문서처럼 저장소에 남는 곳에 질의 원문을 대량으로 남기기, 외부에서 내려받을 수 있게 두기(D-31). 앱 화면에서 코퍼스 문서와 근거 원문(발언자 표시 포함)을 읽는 것은 이 금지 밖이고, 생성 요약 라벨(`summary_q`, `summary_a`)과 평가 질의는 화면에 보이지 않는다(D-74). `test` 질의는 평가 프로토콜에 따라 단계(검색·생성)마다 종료 시 사용자 지시 1회 실행에서만 읽고 보낸다. test 1회 실행은 `LANGSMITH_TRACING=false`로 한다(D-72). 질의 전체처럼 많이 보내는 실행은 호출 수·소요 시간·비용을 보고하고 사용자 승인 후에 한다
- 외부 GPU(Colab) 실행과 유료 API(OpenRouter) 호출은 예상 시간·비용을 보고하고 사용자 승인 후에만 한다. dev-small은 Jupyter 노트북(`notebooks/`)에서 자유롭게 실행하되, GPU가 필요한 dev-small 임베딩도 Colab 승인 대상이다
- `data/`와 `.env`는 어떤 형태로도 커밋하지 않는다 (AI Hub 재배포 제한)
- `owner/`는 사용자가 의도를 전달하는 메모다. 읽고 의도를 파악하되 어떤 문서·코드에서도 참조하지 않고, 사용자 요청 없이 수정하지 않는다

## 문서

- 성공 기준·평가 프로토콜: `docs/SPEC.md`
- 베이스라인 조각·실험 백로그: `docs/PLAN.md`(진행 중·대기 항목과 최신 순서), 완료 기록: `docs/PLAN-done.md`
- 조각 지시서: `docs/slices/NN-이름.md`
- 실험 지시서: `docs/experiments/EXP-NNN.md` (config는 `configs/exp/expNNN.yaml`)
- 실험별 판정 목록: `docs/EXPERIMENTS.md`(EXP 초안, 다음 실험 결정, 단계 종료 점검 때 읽는다)
- 채택 설정·방향 결정: `docs/DECISIONS.md`
- docs 기록 규약(문서 종류별 목적·필수 절·고치는 방식, 결정 작성과 바뀐 앞 결정 표시, 당시 기록 보강, 단계 종료 정합 점검): `docs/CLAUDE.md`. `docs/` 문서를 고치거나 DECISIONS에 적힌 대상(config 값, 코드 동작, 명령)을 바꾸기 전에 읽는다. 하위 폴더 CLAUDE.md는 Read·Write·Edit로 그 폴더 파일을 다룰 때만 불러와지고, 셸로 고치거나 docs를 열지 않는 작업에는 불러와지지 않을 수 있다
- 구현·테스트 규약: `src/CLAUDE.md`, `tests/CLAUDE.md`. `src/`·`tests/`를 고치기 전에 읽는다(셸로 고치면 불러와지지 않을 수 있다)
- 현재 상태: `docs/STATUS.md`
- 브랜치·커밋·PR, 노트북 규약: `.claude/rules/`

## 세션 마무리

작업 PR을 올리기 전에 작업 브랜치에서 한다.

1. 끝난 실행이 있으면 평가하고 EXP 문서의 결과·결론을 채운다
2. 판정한 실험과 답변 생성 설정을 바꾼 기준 EXP config(판정 실험이 아니어도)를 EXPERIMENTS.md에 한 줄 추가하고, 채택이면 DECISIONS.md를 갱신한다
3. PLAN.md 백로그 상태를 갱신하고 우선순위를 다시 정한다. 끝난 항목이 PLAN에 남지 않았는지 확인한다(옮기는 방식: `docs/CLAUDE.md` PLAN 절)

핸드오프는 사용자가 요청할 때 한다.

4. STATUS.md를 덮어쓴다(형식: `docs/CLAUDE.md` STATUS 절)
5. `.claude/rules/git.md`의 핸드오프 절차로 커밋한다

## 하네스: meet-rag

**목표:** SLICE 구현과 EXP 판정에서 검증·감사·판정을 작성 맥락과 분리해 평가 오염을 막는다.

**호출 조건:** SLICE 구현, EXP 실행·판정, G 항목(사람 검수 게이트)의 표본 추출·집계·결정 기록, Colab GPU 작업(전체 코퍼스 임베딩·인덱스 구축), PR 준비, 세션 마무리, STATUS "다음 행동" 진행을 요청받으면 `meet-rag` 스킬을 사용한다. 같은 세션에서 다음 조각·게이트·실험으로 넘어갈 때도 스킬의 0단계부터 다시 한다. 하네스 수정과 하네스 피드백 반영은 스킬의 F 흐름으로 하고, 첫 단계에서 `harness:evolve`를 불러온다. 단순 질문에는 직접 답해도 된다.

**변경 기록:** 하네스(`.claude/`의 스킬·에이전트·규약)를 바꾸면 `docs/harness/adr/`에 ADR을 하나 추가하고 목록을 갱신한다(형식: `docs/harness/adr/README.md`).
