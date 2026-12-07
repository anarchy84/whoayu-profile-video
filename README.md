# 후아유 인물소개 영상 · Whoayu Profile Video

한 인물의 공개 이력을 조사하고, 실제 인물 영상으로 한국어 인물소개 영상을 만드는 **Agent Skill**입니다. 경력을 나열하기보다 그 사람이 어떤 순간에 무슨 선택을 했는지 이야기합니다. 형식을 따로 지정하지 않으면 가로 롱폼(보통 4~6분)과 세로 숏폼(보통 35~55초)을 따로 구성합니다.

> 이 사람에 대한 이력 조사해서 영상 만들어줘: [이름 또는 프로필 링크]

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
