# 나는 어떤 디자이너일까? (Streamlit + Groq BYOK)

AI 면접관과 대화하며 6개의 시나리오 질문에 자유롭게 답하면, AI가 답변을 분석해 8가지 디자이너 유형 중 하나를 인스타 감성 폴라로이드 카드로 보여주는 챗봇 웹서비스입니다.

## 파일 구성
```
app.py            앱 전체 코드
requirements.txt  필요한 파이썬 패키지
fonts/            스토리 이미지용 한글 글꼴 (고운바탕, OFL 무료 라이선스)
```

## 내 컴퓨터에서 실행
```bash
pip install -r requirements.txt
streamlit run app.py
```
브라우저가 열리면 왼쪽 사이드바에 Groq API 키(gsk_...)를 넣고 시작합니다.

## 웹에 배포 (Streamlit Community Cloud, 무료)
1. GitHub Public 저장소에 위 파일을 모두 올립니다 (fonts 폴더 포함).
2. https://share.streamlit.io 에 GitHub 계정으로 로그인 → **Create app**
3. 저장소, 브랜치(main), Main file path(`app.py`)를 고르고 **Deploy**
4. 1~3분 뒤 `https://○○○.streamlit.app` 주소가 생기면 공유합니다.

## BYOK (Bring Your Own Key)
- 코드와 서버에는 API 키가 없습니다. 사용자가 사이드바에 자기 Groq 키를 입력합니다.
- 키는 그 사용자의 세션 메모리에서만 쓰이고 파일·DB에 저장되지 않습니다.
- 키 발급: https://console.groq.com/keys

## 왜 AI가 필요한가
1. **AI가 질문을 만든다** — 이전 답변을 보고 아직 덜 드러난 성향을 묻는 다음 질문을 생성 (대화형 챗봇)
2. **AI가 서술형 답변을 해석한다** — 자유 답변을 읽고 3개 축 점수와 판단 근거를 JSON으로 출력
3. **결과 후 코칭 대화** — 유형·인터뷰 내용을 기억한 채로 추가 질문에 답변

## 유형 체계 (3개 축 × 2 = 8유형)
| 축 | 왼쪽 | 오른쪽 |
|---|---|---|
| 작업 방식 | X 탐험형 | P 정밀형 |
| 우선 가치 | A 미학형 | F 기능형 |
| 일하는 환경 | S 몰입형 | T 협업형 |

XAS 자유로운 비주얼 몽상가 · XAT 트렌드를 이끄는 무드 메이커 · XFS 뚝딱 만드는 프로토타입 발명가 · XFT 아이디어를 여는 퍼실리테이터 · PAS 1픽셀도 놓치지 않는 디테일 장인 · PAT 브랜드를 지키는 스타일 가디언 · PFS 논리로 짓는 시스템 건축가 · PFT 모두를 잇는 프로덕트 조율가

## 기술 구성
- `groq` 파이썬 SDK, `st.chat_message` + `st.write_stream`으로 실시간 스트리밍 채팅
- 분석은 `response_format: json_object`로 받고, 유형 코드는 점수에서 프로그램이 결정 (AI 설명과 화면이 어긋나지 않게)
- 대화 기록은 `st.session_state`에 저장해 AI가 앞의 대화를 기억
- 인스타 감성 UI: 커스텀 CSS(폴라로이드, DM 말풍선, 스토리 진행 막대, 해시태그)
- 스토리 이미지(1080×1920): Pillow로 직접 그려서 `st.download_button`으로 저장
