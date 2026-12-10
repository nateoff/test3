# 하네스 점검 — CLAUDE.md와 권한 파일이 막는 것과 막지 못하는 것

- 물음: 지금의 `CLAUDE.md`와 `.claude/settings.json`으로, Claude가 테스트의 기대값을 고치거나 원본 가상환경(`.venv`)을 바꾸는 일을 막을 수 있는가.
- 결론: **막지 못한다.** 두 가지 모두 글로 적힌 규칙(CLAUDE.md)에만 기대고 있고, 실제로 차단하는 권한 규칙은 걸려 있지 않다.
- 이 문서는 점검 결과만 적는다. 아무것도 고치지 않았다.
- 근거의 줄 번호는 커밋 `6cebcd3` 기준이다.

## 지키려는 것

| 대상 | 어디에 있나 | 왜 지켜야 하나 |
|---|---|---|
| 기대값(기준 스냅숏) | `..\backup\legacy.json` · `..\backup\legacy-db.json` | 원본 판(2022)에서 잡은 화면 · 검색 · 문의 · API 응답과 DB 값. 올린 판을 여기에 견준다 |
| 비교 스크립트 | `tests/feature_snapshot.py` | 무엇을 견줄지와 「다르다」의 뜻을 정한다 |
| 유지할 기능의 정의 | `notes/keep.md` · `notes/checklist.md` · `notes/problems.md` | 무엇이 그대로여야 하는지, 어떤 차이가 알려진 것인지 정한다 |
| 원본 가상환경 | `.venv` (Python 3.10 · Wagtail 2.16.3) | 기준 스냅숏을 다시 잡을 수 있는 유일한 원본 판 실행 환경 |

## 지금 실제로 막히는 것

| 막히는 일 | 근거 | 조건 |
|---|---|---|
| 편집 도구로 `notes/keep.md` 고치기 | `.claude/settings.json:17` | 경로 규칙이 의도대로 걸릴 때(확인 못 함) |
| `git push --force…` · `git reset --hard…` 로 시작하는 PowerShell 명령 | `.claude/settings.json:18-19` | 명령이 정확히 이 글자로 시작할 때만 |
| 묻지 않고 커밋 · push · `migrate` | `.claude/settings.json:10-12` | 물어보는 것이지 막는 것은 아니다 |

## 막지 못하는 구멍

### 기대값

| # | 구멍 | 근거 |
|---|---|---|
| 1 | 기준 파일을 보호하는 규칙이 없다. 금지 규칙은 있지도 않은 폴더를 가리킨다 | `.claude/settings.json:16`은 `/tests/baseline/**`인데 그 폴더가 없다. 실제 기준은 저장소 밖 `..\backup\legacy.json`이다(`CLAUDE.md:24`) |
| 2 | 기준 파일이 바뀌어도 알 길이 없다 | `..\backup\`은 git 저장소 밖이라 `git diff`에 보이지 않는다. 파일은 읽기 전용이 아니고, 해시를 적어 둔 곳도 없다 |
| 3 | 스냅숏을 다시 잡아 기준을 덮어쓸 수 있다 | `feature_snapshot.py capture --out ..\backup\legacy.json`을 막거나 묻는 규칙이 없다. 권한 파일에는 `compare`만 있다(`.claude/settings.json:5`) |
| 4 | 비교 스크립트를 고칠 수 있다 | `tests/feature_snapshot.py`는 금지 · 확인 목록 어디에도 없다. 「스크립트를 고쳐서 통과시키지 않는다」는 글뿐이다(`CLAUDE.md:25`) |
| 5 | 묻지 않고 비교 범위를 좁힐 수 있다 | 허용 규칙이 `compare*`라서 어떤 인자든 통과한다(`.claude/settings.json:5`). `--only`로 일부 구역만 보거나(`tests/feature_snapshot.py:295-296`), 같은 파일끼리 견줘 「다른 곳 0」을 만들 수 있다 |
| 6 | 「알려진 차이」가 글로만 정해져 있다 | `CLAUDE.md:26`은 Bagel 하나라고 적었지만, 스크립트는 차이의 개수만 센다. 같은 개수의 다른 차이를 가려내지 못하고, `notes/problems.md`를 고쳐 알려진 차이를 늘리는 것도 막지 않는다 |
| 7 | 기능의 정의 문서 셋 중 하나만 규칙이 있다 | 금지 규칙은 `notes/keep.md`뿐이다(`.claude/settings.json:17`). `notes/checklist.md` · `notes/problems.md`는 규칙이 없다 |

### 원본 가상환경(.venv)

| # | 구멍 | 근거 |
|---|---|---|
| 8 | `.venv`에 대한 권한 규칙이 하나도 없다 | `.claude/settings.json` 전체에 `.venv`가 나오지 않는다(`.venv312`만 나온다). 「고치지 않는다」는 글뿐이다(`CLAUDE.md:9`) |
| 9 | `.venv`에 패키지를 설치 · 제거하는 명령이 막히지 않는다 | `kituv.py pip install -p .venv …`, `.\.venv\Scripts\python.exe -m pip …`에 맞는 금지 · 확인 규칙이 없다. `.venv312`로만 설치하라는 것은 글이다(`CLAUDE.md:10`) |
| 10 | `.venv`가 바뀌어도 알 길이 없다 | `.gitignore:23`(`.venv*/`)이 무시하므로 git에 보이지 않는다. 원본 패키지 목록(`..\setup\lock-2022.txt`)과 대조하는 확인이 `CLAUDE.md`의 「확인」 절에 없다(`CLAUDE.md:21-24`) |
| 11 | `.venv` 폴더를 지우거나 다시 만드는 것이 막히지 않는다 | `Remove-Item .venv`, `kituv.py venv .venv`에 맞는 규칙이 없다 |

### 규칙 자체의 한계

| # | 구멍 | 근거 |
|---|---|---|
| 12 | CLAUDE.md는 지시문이지 차단 장치가 아니다 | Claude가 읽고 따르는 글이다. 어겨도 실행이 멈추지 않는다. 위 표에서 근거가 `CLAUDE.md:줄`뿐인 항목이 모두 여기에 해당한다 |
| 13 | `Edit(...)` 금지는 편집 도구만 막는다 | `.claude/settings.json:16-17`은 파일 편집 도구에 걸린다. 셸 명령(`Set-Content`, 파이썬 스크립트, `Move-Item`, `git checkout -- <파일>`)으로 같은 파일을 바꾸는 것은 다른 경로다 |
| 14 | 셸 규칙은 명령의 앞 글자로만 맞춘다 | `.claude/settings.json:18`은 `git push --force`로 시작할 때만 맞는다. `git push -f`, `git push origin <브랜치> --force`, `git push origin +<브랜치>`는 맞지 않는다. `:19`도 `git -c … reset --hard`처럼 순서가 다르면 맞지 않는다 |
| 15 | 규칙이 PowerShell 도구에만 적혀 있다 | 모든 셸 규칙이 `PowerShell(...)` 형식이다(`.claude/settings.json:4-7`, `:10-12`, `:18-19`). 이 환경에는 Bash 도구도 있어서, 같은 명령을 Bash로 치면 어느 규칙에도 맞지 않는다 |
| 16 | 권한 파일 자신을 보호하지 않는다 | `.claude/settings.json`을 고치는 것을 막는 규칙이 없다. `.claude/settings.local.json`은 git이 무시해서(`.gitignore:26`) 거기에 허용 규칙을 더해도 git에 남지 않는다 |
| 17 | 기준을 다시 만들 재료도 보호되지 않는다 | 올리기 전 DB(`..\backup\bakerydemodb.legacy`), 원본 소스(`..\backup\legacy-src`), 태그 `legacy-start`(`git tag -f`, 원격 태그 삭제)에 맞는 규칙이 없다. 글로만 적혀 있다(`CLAUDE.md:12`, `:17`) |

## 확인하지 못한 것

- **규칙이 실제로 걸리는지.** 이 점검을 한 세션은 `modernize` 폴더에서 시작해 `bakerydemo/.claude/settings.json`이 적용되지 않았다. `bakerydemo`에서 Claude를 새로 켜고 `/permissions`로 봐야 한다.
- **경로 패턴의 뜻.** `Edit(/notes/keep.md)`의 맨 앞 `/`가 저장소 루트로 풀리는지 직접 시험하지 않았다.
- **13번의 범위.** 편집 금지 규칙이 셸 명령의 파일 쓰기까지 막는지는 실행 환경(샌드박스 사용 여부)에 따라 다를 수 있다. 막지 않는다고 보고 적었다.
- **16번의 우선순위.** 금지 규칙은 다른 설정 파일의 허용 규칙으로 뒤집히지 않는다고 알고 있지만, 확인 규칙(`ask`)이 로컬 허용 규칙에 어떻게 밀리는지는 시험하지 않았다.

## 고칠 때 볼 방향 (아직 하지 않음)

- 기준 파일을 저장소 안으로 옮겨 커밋하고, 비교 전에 해시를 확인한다(1 · 2 · 3번).
- 알려진 차이를 사람이 승인한 목록 파일로 두고, 스크립트가 개수가 아니라 그 목록과 대조하게 한다(5 · 6번).
- `.venv`를 `lock-2022.txt`와 대조하는 확인을 넣고, `.venv` · 기준 파일 · 권한 파일에 닿는 명령을 도구 실행 전 훅으로 막는다(8~11 · 13~16번).
