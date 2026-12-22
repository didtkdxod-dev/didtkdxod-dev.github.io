# career — 공개 이력서/포트폴리오 사이트

GitHub Pages 로 공개하는 정적 사이트. **이 폴더의 모든 내용은 공개된다**는 전제로 다룬다.

## 구조

| 경로 | 설명 |
|---|---|
| `data/projects.json` | **유일한 내용 원본.** 사이트 정보(`site`)와 프로젝트 목록(`projects`) |
| `scripts/build.py` | `projects.json` → `index.html` 생성 (`python scripts/build.py`) |
| `scripts/sanitize_images.py` | 공개용 이미지 정리: 고객사 모자이크 + EXIF 제거 + 2000px 축소 (Pillow 필요) |
| `index.html` | 생성물. 직접 고치지 않는다 |
| `assets/style.css` | 스타일 (라이트/다크 자동, 인쇄 대응). 디자인을 바꿀 때는 `style.css` 와 `build.py` 의 템플릿만 고친다 |
| `assets/img/<project-id>/`, `assets/files/` | 갤러리 이미지, 다운로드 파일 |
| `_original/` | 마이그레이션 전 단일 HTML 원본(13.8MB)과 **정리 전 원본 이미지**(`_original/img/`). git 제외, 로컬 보관용 |

## 프로젝트 항목 스키마 (`projects[]`)

`id`(URL 앵커로 노출되므로 고객사명을 넣지 않는다), `visible`(false 면 페이지에서 제외), `title`, `company`, `period`, `role`, `client`, `tech[]`, `hero`,
`blocks[{title, lines[]}]`, `troubleshooting[{title, challenge, solution}]`,
`galleries[{category, images[{file, caption}]}]`, `download{file, filename, label}`(선택)
`resume`(경력·이력서 섹션): `skills[]`, `experience[{company, dept, position, field, period, duration, desc?, projects?[id]}]`, `education[]`, `training[]`, `certs[]`, `about[{title,text}]`. **생년·주소·희망연봉은 넣지 않는다.** 연락처는 `site.contact` 에 인코딩 값으로만 둔다.
비어 있는 필드는 화면에서 생략된다. `site` 에는 `name`, `tagline`, `title`, `summary`, `highlights[{value,label}]`, `footer`.

## 갱신 절차

1. `data/projects.json` 수정 (새 프로젝트는 `projects` 맨 앞에 추가 — 최신순)
2. 새 이미지는 `assets/img/<id>/` 에 넣고 JSON 에 경로 기록 → `python scripts/sanitize_images.py` (EXIF 제거·축소, 고객사 표기가 있으면 `MASKS` 에 영역 등록)
3. `python scripts/build.py` 로 `index.html` 재생성
4. 브라우저로 `index.html` 을 직접 열어 확인
5. 커밋·푸시는 **사용자가 요청할 때만**

## 공개 전 확인 (반드시)

- **연락처는 전화·이메일만 공개한다 (2026-12-22 사용자 결정).** `site.contact` 에 '뒤집기 + base64' 로 인코딩해 두고 브라우저 스크립트가 복원한다. 평문으로 저장소·HTML 에 쓰지 않는다. 주소는 공개하지 않는다. 원본은 workspace 저장소의 `career-private/` 에 있다.
- **고객사명은 앞 글자 + `xxx` 로 표기한다** (예: `삼xxx`, `Kxxx`). 풀네임은 이 저장소 어디에도 쓰지 않는다 (CLAUDE.md·주석·커밋 메시지 포함). 텍스트뿐 아니라 **이미지 안의 로고·문구**도 확인해서 모자이크한다. 실명 목록은 `career-private/` 에만 둔다.
- 사진은 EXIF(GPS) 를 반드시 제거한다 (`sanitize_images.py` 가 처리). 사람 얼굴이 있는 사진은 사용자에게 확인한다.
- 매출·계약 규모, 제품 카탈로그 PDF, 내부 사진은 **사용자 확인 없이 새로 공개하지 않는다.** 확신이 없으면 `visible: false` 로 두고 묻는다.
- 상용 라이선스 소스(예: DNP3 TMW 스택)와 사내 자료는 내용에 쓰지 않는다.
- 워크스페이스 작업(commit 내역, md)에서 이력 초안을 만들 때는 초안을 먼저 보여 주고 **승인받은 뒤에만** JSON 에 반영한다.

## 배포

- 저장소 이름: `didtkdxod-dev.github.io` (GitHub 사용자 사이트 → `https://didtkdxod-dev.github.io`)
- 공개 저장소여야 무료 Pages 로 서비스된다. Git LFS 는 쓰지 않는다 (Pages 가 LFS 파일을 서빙하지 못함).
- 2026-11-19 배포 완료. 푸시하면 Pages 가 자동 빌드한다 (보통 1분 이내). 이력서에 적는 주소는 `github.io` 주소이며, `github.com` 저장소 주소(파일 목록만 보임)를 쓰면 안 된다.
- 커밋 작성자 이메일은 이 저장소 로컬 설정으로 GitHub noreply 주소를 쓴다 (공개 저장소라 실제 이메일이 노출되므로 바꾸지 않는다).

## 확정된 공개 정책 (2026-11-19, 사용자 결정)

- 금액 문구("약 2조 원 규모", "~6억원 매출 기여")는 그대로 공개한다.
- 엑스포 사진(`datalogger-24bit/01`)은 가운데 인물(본인)만 얼굴을 남기고 나머지는 모자이크한다.
- 제품 카탈로그 PDF 다운로드 버튼은 유지한다.
- 포트폴리오(`projects.json`)의 고객사·저장소 표기(삼xxx, MySQL)가 맞다. `career-private/old.txt` 의 해당 표기는 틀린 것으로 확인됨.
