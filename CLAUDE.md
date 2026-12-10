# bakerydemo — 2022 원본을 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

## 목표와 범위
- 목표 판: Wagtail 8.1 · Django 6.0 · Python 3.12. 다른 판으로 바꾸지 않는다.
- 유지할 기능은 notes/keep.md 가 기준이다. 여기 적힌 것이 올리기 전과 달라지면 실패다.
- 판 올리기에 필요한 것만 고친다. jQuery · Bootstrap 교체, 리팩터링, 포매팅은 하지 않는다.

## 환경
- 새 판: `.venv312` (Python 3.12). 원본 판: `.venv` (Python 3.10, 고치지 않는다).
- 패키지 설치는 `py -3.14 ..\setup\kituv.py pip install -p .venv312 …` 로만 한다(캐시가 키트 안에 남는다).
- 키트 폴더(`modernize`) 밖은 바꾸지 않는다. 시스템 Python · 전역 git 설정 · 환경 변수에 손대야 하면 먼저 묻는다.
- `..\setup\` 과 태그 `legacy-start` 는 고치지 않는다.
- 서버는 127.0.0.1 에만 띄운다(`manage.py runserver 8040`).

## 데이터
- 작업본 DB `bakerydemodb` 로 실험하지 않는다. 사본을 만들어 그 사본에 `migrate` · 검색 · 문의 제출을 한다.
- 작업본 DB를 마이그레이션하기 전에 `..\backup\` 에 백업이 있는지 확인한다.
- `load_initial_data` 는 `bakerydemo/media` 에 파일을 복사한다. 시험할 때는 MEDIA_ROOT를 다른 폴더로 돌린다.

## 확인
- 고친 뒤에는 매번 다음을 돌리고 결과를 그대로 보고한다.
  1. `.\.venv312\Scripts\python.exe -Wa manage.py check`
  2. `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run`
  3. `tests\feature_snapshot.py` 로 `..\backup\legacy.json` 과 비교
- 비교에서 다른 곳이 나오면 원인을 찾는다. 기준 파일(`legacy.json`)이나 스크립트를 고쳐서 통과시키지 않는다.
- 알려진 차이는 검색 "bread"의 Bagel 하나다(notes/problems.md 14번). 그 밖의 차이는 새 문제다.
- 돌려 보지 못한 것(Docker 빌드, 실제 Elasticsearch · S3)은 「확인 못 함」으로 적는다.

## 고칠 때
- 옛 마이그레이션은 import 경로만 고친다. 연산은 바꾸지 않는다.
- 외부 연동 API(`/api/v2/pages/`)의 항목 이름과 값을 바꾸는 변경은 하지 않는다.
- 파일은 UTF-8(BOM 없음) · LF로 쓴다. PowerShell의 `Set-Content` 로 소스 파일을 쓰지 않는다.
- 유지할 기능이 달라지는 선택(예: 검색 결과 차이를 받아들일지)은 정하지 말고 묻는다.

## git
- `main` 은 2022 원본 그대로 둔다. 작업은 `upgrade-wagtail-8.1` 브랜치에서 한다.
- 커밋 · push · PR은 요청받았을 때만 한다. force push는 하지 않는다.
