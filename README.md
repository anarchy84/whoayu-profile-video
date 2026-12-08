# 후아유 인물소개 영상 · Whoayu Profile Video

한 인물의 공개 이력을 조사하고, 실제 인물 영상으로 한국어 인물소개 영상을 만드는 **Agent Skill**입니다. 경력을 나열하기보다 그 사람이 어떤 순간에 무슨 선택을 했는지 이야기합니다. 형식을 따로 지정하지 않으면 가로 롱폼(보통 4~6분)과 세로 숏폼(보통 35~55초)을 따로 구성합니다.

> [이름] 이력 조사해서 영상 만들어줘. 데뷔부터 지금까지 보고, 연예 기자가 썰 푸는 느낌으로. 롱폼이랑 숏폼 둘 다.

### v1.3: 원본이 일부 막혀도 시사 영상까지

- 한 클립 때문에 멈추지 않습니다. 사용 가능한 실제 영상으로 편집을 진행하고, 대체할 수 없는 컷만 **원본 필요**로 표시해 내레이션·자막이 들어간 시사 MP4를 만듭니다.
- 실제 영상 사이에 **순위 캡처·유튜브 스틸·당시 사진**을 근거 화면으로 배치합니다. [자료화면 가이드](whoayu-profile-video/references/visual-evidence.md)
- [Claude에 붙여 넣을 프롬프트](whoayu-profile-video/references/copy-prompt.ko.md) · [제작 순서](whoayu-profile-video/references/review-workflow.md)

### v1.2: 유튜브·쇼츠·공식 영상 소싱

- 유튜브 본편·쇼츠·공식 클립에서 인물의 실제 장면을 검색하고, 원본 URL과 사용할 구간을 컷별로 기록합니다.
- 참고 링크, YouTube 앱 내 리믹스 전용, 외부 편집에 사용할 수 있는 원본을 분리합니다. 권리와 원본 확보 경로가 확인된 파일만 렌더에 넣습니다. 자세한 절차는 [영상 소싱 가이드](whoayu-profile-video/references/footage.md)에 있습니다.

### v1.1: 인물 취재와 기자 말투

- 나무위키와 공개 커뮤니티에서 단서와 반응을 찾고, 본인 인터뷰와 당대 기사·공식 기록으로 사실을 검증합니다. 데뷔 전 공개 활동부터 전환점과 최신 근황까지 조사하되, 대본은 시청자가 기억할 장면을 골라 씁니다.
- 기본은 **연예 기자 썰**. “좀 더 구어체로, 과장은 없이”, “담백한 다큐로”, “숏폼 말투만 바꿔줘”라고 바로 조절할 수 있습니다.
- 대본과 근거를 분리해 남깁니다. 당시 반응과 최근 재평가를 섞거나, 몇 개 댓글을 전체 여론처럼 쓰지 않습니다.

## 설치

이 저장소의 `whoayu-profile-video/` 폴더 하나를 사용합니다.

| 앱 | 설치 |
| --- | --- |
| Claude Code | 폴더를 `~/.claude/skills/`에 복사합니다. 명시적으로 실행하려면 `/whoayu-profile-video`를 입력합니다. |
| Claude / Cowork | [스킬 ZIP](https://github.com/anarchy84/whoayu-profile-video/releases/latest/download/whoayu-profile-video.zip)을 내려받아 **Customize → Skills → + → Upload a skill**에서 추가합니다. |
| Codex | 폴더를 `.agents/skills/`(프로젝트) 또는 `~/.agents/skills/`(개인)에 복사합니다. 명시적으로 실행하려면 `$whoayu-profile-video`를 입력합니다. |

설치 뒤 새 대화에서 위와 같이 요청하세요. 편집 형식을 직접 지정할 수도 있습니다. 설치 경로는 [Claude Code](https://code.claude.com/docs/en/skills), [Claude/Cowork](https://support.claude.com/en/articles/12512180-use-skills-in-claude), [Codex](https://developers.openai.com/codex/skills) 공식 가이드를 참고하세요.

## 렌더링

기본 렌더러에는 Python 3, Pillow, FFmpeg/ffprobe 및 한글 글꼴이 필요합니다. 매니페스트 예시와 출력 조건은 [렌더 가이드](whoayu-profile-video/references/render.md)를 참고하세요.

```sh
python3 -m pip install -r whoayu-profile-video/requirements.txt
python3 whoayu-profile-video/scripts/render.py manifest.json
```

렌더러는 준비된 클립·내레이션을 편집해 MP4와 SRT를 생성합니다. 조사, 영상 소스 확보, 음성 합성, 게시를 자동 실행하는 독립 앱이 아닙니다. 호스트가 웹·파일·렌더 도구를 제공하는 경우에만 각 작업을 실행할 수 있습니다.

실존 인물의 사진·영상·음원은 포함하지 않습니다. 해당 미디어는 프로젝트마다 출처와 사용권을 직접 확인하세요. 이용 가능한 실제 영상이 없다면 AI 얼굴이나 사진만으로 대체한 결과를 완성본으로 부르지 않습니다.

---

**만든 사람: 인디해커 제스토코스트** · 기획부터 개발·영상·마케팅까지 AI로 혼자 다 하는 1인 개발자

[유튜브 @jesto_cost](https://www.youtube.com/@jesto_cost) · [jestocost.kr](https://jestocost.kr/?utm_source=github&utm_medium=readme&utm_campaign=whoayu-profile-video) · [다른 무료 스킬](https://github.com/anarchy84)
