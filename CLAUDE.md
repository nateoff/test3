# bakerydemo — 2022 원본을 현행 판으로 올린다

대화마다 읽히는 글이다. 늘 지킬 규칙만 둔다. 자세한 것은 `notes/`와 `harness/CONTRACT.md`에 있다.

## 목표

- 목표 판: Wagtail 8.1 · Django 6 · Python 3.12.
- 지킬 것: `notes/request.md`대로다. 지킬 기능 체크리스트는 `notes/keep.md`, 문제 기록은 `notes/problems.md`다.

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모: 요청 · 체크리스트 · 차이 분석 · 문제 기록 · 판단 · 보고 | 묻지 않고 쓴다 |
| `tests/expected/` | 기대값: 2022년 원본이 실제로 낸 출력 | 고치지 않는다 |
| `tests/` | 기능 중심 테스트 | 테스트를 만들 때만 쓴다. 그 뒤로는 고치지 않는다 |
| `requirements/` | 의존성 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |
| `bakerydemo/` | 앱 코드 · 템플릿 · 마이그레이션 | 규칙을 두지 않는다(고칠 때마다 묻는다) |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 폴더에서 PowerShell로 실행한다.

- 앱 Python: `.\.venv312\Scripts\python.exe` (목표 판). `.\.venv\Scripts\python.exe`는 2022년 원본 판이다. 기대값을 꺼낼 때만 쓰고 바꾸지 않는다.
- 서버: `.\.venv312\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv312\Scripts\python.exe manage.py test`
- 점검: `.\.venv312\Scripts\python.exe manage.py check` · `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run`
- 테스트는 별도 테스트 DB를 쓴다. 실제 DB `bakerydemodb`는 테스트가 바꾸지 않는다.
- 답과 보고는 한국어로 쓴다.

## 공통 규칙

- 목표 판으로 한 번에 올린다. 중간 판을 거치지 않는다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 원인을 알리고 사람에게 묻는다.
- 커밋과 태그는 사람이 한다. 요청받지 않으면 `git commit` · `git tag` · `git push`를 하지 않는다.
- 원본 가상환경 `.venv`, 태그 `legacy-start`, 실제 DB `bakerydemodb`는 요청받았을 때만 건드린다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 사람이 판단할 것: 정하거나 직접 확인할 것 1~3줄

- 테스트 결과는 명령의 출력에서만 옮긴다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
