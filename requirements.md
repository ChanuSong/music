```md
# SunoAPI 기반 음악 생성 시스템 요구사항 (requirements.md)

## 1. 목적
SunoAPI를 활용하여 다음 3가지 입력 방식으로 음악을 생성하는 로컬 실행형 시스템을 개발한다.

- Case 1: 아이디어(prompt) + style 입력으로 음악 생성
- Case 2: 가사(lyrics) + style 입력으로 음악 생성
- Case 3: 악보(PDF/이미지) 입력으로 가사/멜로디를 추출·생성한 뒤 SunoAPI로 편곡/커버 음악 생성

본 시스템은 **CLI(커맨드)** 와 **로컬 UI** 를 모두 제공해야 하며, 생성 결과물은 **output 폴더**에 저장되어야 한다.

---

## 2. 범위 및 핵심 제약
### 2.1 필수 제약
- LLM이 필요한 모든 구간은 **Gemini `gemini-3-flash-preview`** 만 사용한다.
- API Key는 `.env`로 관리한다.
- 코드베이스는 개인용 GitHub에 업로드 가능한 형태로 구성한다.
  - 비밀정보(키/토큰) 커밋 금지
  - 재현 가능한 실행 방법(README, requirements/lock) 제공

### 2.2 지원 입력/출력
- 입력
  - 텍스트: prompt, lyrics, style
  - 파일: PDF, PNG/JPG/JPEG (악보)
- 출력
  - 오디오 파일(mp3/wav 등)
  - (가능 시) 커버 이미지
  - 실행 메타데이터(JSON)
  - (Case 3) 중간 산출물: MusicXML, MIDI, 데모 오디오, 추출 가사(txt)

---

## 3. 사용자 시나리오 / 기능 요구사항

## 3.1 Case 1: prompt(아이디어) + style로 생성
### 입력
- prompt: 아이디어/컨셉 텍스트 (필수)
- style: 장르/무드/편곡 방향 텍스트 (필수)

### 처리
- SunoAPI의 텍스트 기반 생성 기능을 호출해 음악을 생성한다.
- style은 Suno 생성 파라미터로 직접 전달할 수도 있고(가능한 경우),
  호환성 이슈가 있으면 prompt에 자연어로 합성하여 전달한다.
  - 예: `"{style} 스타일로, {prompt}"`

### 출력
- 생성된 음악(기본 2트랙) 저장
- 메타데이터 JSON 저장(입력/응답/taskId/파일경로 등)

---

## 3.2 Case 2: 가사(lyrics) + style로 생성
### 입력
- lyrics: 가사 전체 텍스트 (필수)
- style: 장르/무드/편곡 방향 텍스트 (필수)
- title: 곡 제목(선택)
  - 미입력 시 Gemini로 자동 생성할 수 있다(옵션)

### 처리
- SunoAPI의 커스텀(lyrics 기반) 생성 모드를 사용한다.
- 보컬 포함을 기본값으로 한다.

### 출력
- 생성된 음악 저장
- 최종 가사(txt) 및 메타데이터 JSON 저장

---

## 3.3 Case 3: 악보(PDF/이미지)로 생성
### 입력
- score_file: PDF 또는 이미지 파일(필수)
- style: 장르/무드/편곡 방향 텍스트 (필수)

### 처리 파이프라인(필수)
1) **PDF 처리**
   - PDF인 경우 페이지를 이미지로 변환한다(페이지별 이미지 생성).
2) **OMR로 MusicXML 생성**
   - OMR 엔진(예: oemer 등)을 사용하여 이미지에서 MusicXML을 생성한다.
   - 실패 시 원본/중간 파일을 보존하고, 실패 사유를 명확히 리턴한다.
3) **MusicXML에서 멜로디(MIDI) 추출**
   - MusicXML 파싱 후 선율을 MIDI로 변환한다.
   - 다성부인 경우 “주선율 선택 규칙”을 명시적으로 구현한다.
     - 권장: 상단 스태프/최고음 중심 휴리스틱 + 예외 처리
4) **MIDI를 데모 오디오로 렌더링**
   - MIDI → WAV/MP3 등으로 렌더링한다(로컬 렌더러 사용).
5) **가사 추출 및 구조화 (Verse 1 / Verse 2 / Chorus 필수)**
   - 1순위: MusicXML 내 lyric 태그(또는 유사 구조) 파싱
   - 2순위: 원본 페이지 이미지 기반 Gemini 멀티모달로 가사 텍스트 추출
   - 추출한 가사는 Gemini를 통해 다음 구조로 정규화한다.
     - `Verse 1: ...`
     - `Verse 2: ...`
     - `Chorus: ...`
6) **SunoAPI Upload And Cover Audio로 편곡/커버 생성**
   - 데모 오디오를 업로드한 뒤, 사용자가 입력한 style에 맞게 편곡(cover)한다.
   - 가사(정규화된 lyrics)를 함께 전달하여 보컬 포함 결과를 생성한다.

### 출력
- MusicXML, MIDI, 데모 오디오, 추출 가사(txt), 최종 커버 오디오 저장
- 전체 파이프라인 메타데이터 JSON 저장(각 단계 성공/실패, 소요시간, 경로 포함)

---

## 4. CLI 요구사항
### 4.1 커맨드 구조(필수)
- 단일 엔트리 커맨드 제공: `musicgen`
- 서브커맨드
  - `musicgen idea --prompt "..." --style "..."`
  - `musicgen lyrics --lyrics "..." --style "..." [--title "..."]`
  - `musicgen score --file "/path/to/file.pdf" --style "..."`

### 4.2 공통 옵션(필수)
- `--outdir` (기본: `./output`)
- `--poll-interval` (기본: 5초)
- `--timeout` (기본: 900초)
- `--verbose` (디버그 로그)
- `--dry-run` (외부 API 호출 없이 파이프라인/검증만 수행; 가능하면 제공)

### 4.3 CLI 출력(필수)
- 실행 시작 시: 케이스, 입력 요약, run_id 출력
- 실행 중: 단계별 상태 표시(OMR, 가사추출, 업로드, 생성, 폴링 등)
- 종료 시: 결과 파일 경로, taskId, 실패 시 에러 요약 출력

---

## 5. 로컬 UI 요구사항
### 5.1 UI 형태
- 로컬에서 실행 가능한 UI 제공(웹 기반 로컬 서버 또는 데스크탑 앱 중 선택)

### 5.2 화면 구성(최소 필수)
- 탭 3개: Idea / Lyrics / Score
- 각 탭:
  - 입력 폼(prompt/lyrics/style/file)
  - 실행 버튼
  - 진행 상태(단계별)
  - 결과 리스트(최근 실행 N개)와 output 경로 표시

### 5.3 UI/CLI 공통 로직(필수)
- UI와 CLI는 동일한 내부 서비스 레이어를 호출해야 한다.
- SunoAPI 호출/폴링/저장 로직은 공용 모듈로 분리한다.

---

## 6. 저장/출력 규칙
### 6.1 output 폴더 구조(권장)
- `output/`
  - `runs/<YYYYMMDD_HHMMSS>_<case>_<run_id>/`
    - `input.json`
    - `result.json`
    - `final_*.mp3` (또는 wav)
    - `cover_*.jpg` (가능한 경우)
    - Case 3 추가:
      - `score_original.*`
      - `pages/page_001.png` ...
      - `score.musicxml`
      - `melody.mid`
      - `melody_demo.wav`
      - `lyrics_structured.txt`

### 6.2 메타데이터 필수 필드
- run_id, case, timestamps(시작/종료), status(SUCCESS/FAILED)
- user_inputs(prompt/lyrics/style/file명)
- derived_inputs(합성 prompt, title 등)
- suno(taskId, trackIds, polling 기록, 응답 원문 일부/요약)
- gemini(모델명, 프롬프트 요약, 결과 요약)
- file_paths(생성물 상대경로)

---

## 7. 환경변수 및 설정
### 7.1 .env (필수)
- `SUNO_API_KEY=...`
- `GEMINI_API_KEY=...`
- (선택) `SUNO_API_BASE_URL=...`
- (선택) `SUNO_UPLOAD_BASE_URL=...`
- (선택) `OUTPUT_DIR=./output`

### 7.2 구성 파일(선택)
- `config.yaml` 또는 `config.json`로 기본값 관리 가능
  - 단, 비밀정보는 포함 금지

---

## 8. 오류 처리/복구 요구사항
- 모든 단계는 실패 시 다음을 보장한다.
  - 실패 사유(에러 메시지/스택/외부 응답 코드) 기록
  - 중간 산출물 보존(특히 Case 3)
  - 동일 run_id 폴더에 `error.json` 저장(권장)
- 타임아웃 발생 시:
  - taskId/run_id를 출력하여 재조회(폴링 재개)가 가능해야 한다.

---

## 9. 비기능 요구사항
- 재현성: 같은 입력으로 재실행 시 결과/로그/산출물이 일관되게 저장되어야 한다.
- 보안: API 키/토큰은 로그/출력에 노출 금지
- 유지보수성: 모듈 분리(클라이언트, 파이프라인, 저장소, UI, CLI)
- 플랫폼: macOS 우선, 가능하면 Windows도 고려(경로/서브프로세스 차이 최소화)

---

## 10. 수용 기준(최소 테스트)
### Case 1
- CLI로 실행 시 오디오 2개(또는 API 기본 트랙 수) + result.json이 output에 저장된다.
- UI에서도 동일 기능이 동작한다.

### Case 2
- 가사 기반 생성이 동작하며, style 반영 결과가 저장된다.
- title 미입력 시(옵션) 자동 생성이 동작한다.

### Case 3
- PDF/이미지 → MusicXML 생성 단계가 동작한다(성공 케이스 확보).
- MusicXML lyric 태그가 존재하면 LLM 없이 가사 추출이 된다.
- lyric 태그가 없으면 Gemini로 가사 추출 후 Verse1/Verse2/Chorus로 구조화된다.
- MIDI 및 데모 오디오가 생성된다.
- Upload & Cover로 최종 커버 오디오가 생성되어 저장된다.

---

## 11. 리포지토리 운영 규칙(GitHub 업로드 기준)
- 포함: 소스코드, README, .env.example, 라이선스(선택), 샘플 입력(비저작권/테스트용)
- 제외: `.env`, output 산출물, 대용량 모델/캐시, API 응답 덤프(민감정보 포함 가능)
- `.gitignore`에 최소 다음 포함:
  - `.env`
  - `output/`
  - `__pycache__/`, `.venv/`, `node_modules/` 등

---

## 12. 구현 선택 사항(개발자가 결정)
- OMR 엔진 선택 및 실행 방식(로컬 설치/도커/서브프로세스)
- MIDI → 오디오 렌더러 선택(품질/의존성/크로스플랫폼)
- Upload용 오디오 길이 제한 대응 방식(트리밍/하이라이트 추출/사용자 설정)

---
```
