# 새 컴퓨터 셋업 & 작업 플로우

이 저장소로 작업 환경을 새 PC에 복제할 때의 순서와, 평소 작업 흐름을 정리한다.
**이 저장소는 공개(GitHub)다.** 원격 IP·사용자명·SSH 키·개인 경로·측정 원본 등
민감값은 여기 적지 않는다. 실제 값은 비공개 `~/.ssh/config`와 로컬 AI 메모리에만 둔다.

---

## 0. 큰 그림: git에 있는 것 vs 따로 옮길 것

**git clone 하면 따라오는 것 (저장소 추적)**
- `00_Rules/` — 공통 규칙(`CLAUDE.md`, `AI_GUIDE.md`, `RESEARCH_STRATEGY.md`)
- `20_Projects/` — 프로젝트 파일, 시뮬 스크립트, `Research_Log.md`, 그림 번들
- `10_Knowledge/`, `40_Templates/` 등

**git에 없으므로 새 PC에서 따로 세팅/이전해야 하는 것**
1. Claude Code CLI 설치 + 로그인(인증)
2. 로컬 AI 메모리 폴더 (`~/.claude/projects/<repo-slug>/memory/`) — 수동 복사
3. SSH 개인키 + `~/.ssh/config` (원격 시뮬 PC 접속용) — 안전 경로로 이전, **절대 커밋 금지**
4. Python + pip 패키지 (분석·플롯·pptx 처리)
5. (ANSYS AEDT 본체는 **원격 시뮬 PC**에 있음 — 로컬 설치 불필요)

---

## 1. 새 PC 셋업 순서

### 1-1. 기본 도구
- Git, Python 3.12+ 설치 (현재 검증 환경: Python 3.12)
- OpenSSH 클라이언트 (Windows 기본 포함 — `ssh`, `scp` 사용)
- Claude Code CLI 설치 후 로그인

### 1-2. 저장소 클론
```
git clone https://github.com/HyeongjunKim00/Research.git C:\Research
```
클론하면 `CLAUDE.md`가 자동으로 `00_Rules/AI_GUIDE.md`와 규칙을 로드한다.

### 1-3. Python 패키지
분석/플롯 + pptx 처리에 필요:
```
pip install numpy matplotlib python-pptx Pillow defusedxml lxml
```

### 1-4. SSH (원격 시뮬 PC 접속) — 민감, 안전 이전
- 기존 PC의 `~/.ssh/` 에서 **개인키(`id_ed25519_remote`)·공개키·`config`** 를
  USB/보안채널로 새 PC `~/.ssh/` 에 복사. (클라우드·repo 경유 금지)
- 또는 새 키를 생성했다면, **공개키를 원격 PC의 `authorized_keys`에 수동 등록**
  (자동화 도구는 이 작업이 차단돼 있어 사람이 직접 해야 함).
- `~/.ssh/config` 에 원격 호스트 별칭(예: `shuttle`) 블록이 있어야 한다.
  실제 HostName/User/IdentityFile 값은 비공개이므로 여기 적지 않음 — 기존 config를 그대로 이전.
- 접속 확인:
```
ssh <별칭> "echo ok"
```

### 1-5. AI 메모리 이전 (선택이지만 권장)
로컬 메모리(사용자 선호·프로젝트 상태)는 git에 없다. 기존 PC에서 복사:
```
# 기존 PC:  C:\Users\<you>\.claude\projects\<repo-slug>\memory\  전체를
# 새 PC 의 같은 경로로 복사  (MEMORY.md + *.md)
```
없어도 동작하지만, 복사하면 선호(한국어 간결답변, 번들 저장, 손절 원칙 등)가 바로 적용된다.

### 1-6. 원격 시뮬 PC (변경 없음)
- ANSYS AEDT는 원격 PC에만 설치돼 있고, 새 로컬 PC는 **SSH로 접속만** 하면 된다.
- 단, **AEDT 솔브는 RDP 대화형 세션에서 수동 트리거**해야 한다(비대화형 SSH로는 솔버가
  안 뜸). 새 PC에서도 원격 데스크톱 접속 수단을 준비.

---

## 2. 평소 작업 플로우

1. **시작 읽기** — `AI_GUIDE.md` 시작 순서대로:
   `PROJECT_CONTEXT.md` → `RESEARCH_STRATEGY.md` → `TODO.md` → `AI_HANDOFF.md`
   → 해당 프로젝트 `Research_Log.md`.
2. **로컬 편집** — 모델/스크립트(`20_Projects/.../01_Simulation/...`)를 로컬에서 수정.
3. **원격 반영** — `scp` 로 원격 시뮬 PC에 스크립트·런 배치 업로드.
4. **솔브** — 원격 **RDP 세션에서 `.bat` 수동 실행**(AEDT 빌드→솔브→post).
5. **결과 회수** — `scp` 로 `.fld`/요약/`object_temperatures.csv` 등 로컬로.
6. **분석·플롯** — Python으로 계산, 그림은 **번들 폴더**(png+svg+원본CSV+스크립트+README)로 저장.
7. **기록** — `Research_Log.md`에 run 넘버와 함께 추가, `AI_HANDOFF.md` 갱신.
8. **커밋** — 사용자가 요청할 때만. **민감/비공개 데이터는 공개 repo에 커밋 금지.**

### 작업 원칙 (요약; 상세는 `00_Rules/`)
- 한국어로 간결하게, 먼저 답하고 이어서 옵션.
- 사실/출처주장/추론 구분, 출처 없는 수치 금지, 근거 등급 표기 [A]/[B]/[C]/[추론].
- 시뮬 조건 설명 시 항상 run 넘버 명시.
- 산출물(논문·학위) 기여도로 우선순위, 막다른 방향은 손절 먼저 제안.
- 터미널 답변의 수식은 LaTeX 금지, 평문+유니코드.
- 스크립트에 한글 주석 있으면 UTF-8 I/O 강제(PowerShell 기본 cp949가 깨뜨림).

---

## 3. 체크리스트 (새 PC)
- [ ] Git / Python 3.12+ / OpenSSH / Claude Code 설치·로그인
- [ ] `git clone` 완료, `CLAUDE.md` 규칙 로드 확인
- [ ] `pip install numpy matplotlib python-pptx Pillow defusedxml lxml`
- [ ] `~/.ssh/` 키·config 안전 이전, `ssh <별칭>` 접속 확인
- [ ] 로컬 메모리 폴더 복사(선택)
- [ ] 원격 RDP 접속 수단 확보 (AEDT 솔브 트리거용)
- [ ] 테스트: 작은 run 하나를 scp→RDP 솔브→scp 회수→플롯까지 1회 완주
