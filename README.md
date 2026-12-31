# 처음 만나는 Muse: 개인 AI 에이전트 사용과 기술 이해

![Muse 공식 사이트에서 제공한 앱 아이콘](assets/muse-official-icon.png)

![처음 만나는 Muse 표지: 손을 흔드는 공식 마스코트 졸리와 Muse 로고](assets/muse-book-cover-jolly.png)

*표지에는 Meta가 공개한 [공식 마스코트 졸리(Jolly)](https://about.fb.com/ko/news/2026/12/meta-muse-launch-in-korea/)와 공식 Muse 로고를 사용했습니다. 졸리의 모습은 [Meta 2026년 결산의 공식 애니메이션](https://about.fb.com/news/2026/12/meta-2026-highlights-ai-glasses-data-centers-muse-youth-well-being/)에서 가져왔고, 책 표지의 제목과 배치는 저자가 구성했습니다. 이 책은 비공식 한국어 안내서입니다.*

*앱 아이콘 출처: [Muse 공식 사이트](https://muse.ai/favicon.ico).*

Meta의 개인 AI 에이전트 **Muse(뮤즈)**를 한국에서 처음 접하는 사람을 위한 비공식 안내서입니다. 동네 독서모임의 겨울 모임을 준비하는 하나의 사례로 시작해 자료 연결, 조사, 계획, 승인, 결과 확인을 차례로 다룹니다. 뒷부분에서는 Secure VM, Sentinel, 자격 증명 분리, 관심사 공유를 공개 자료에 근거해 분석합니다.

**[위키독스에서 책 읽기](https://wikidocs.net/book/22782)**

> **자료 확인일: 2026-12-26.** Meta는 Muse의 [한국 출시](https://about.fb.com/ko/news/2026/12/meta-muse-launch-in-korea/)를 2026년 12월 10일 발표했습니다. 이 책의 제품 설명은 [Muse 공식 사이트](https://muse.ai/)와 Meta의 공개 자료를 기준으로 합니다. 실제 계정에서 모든 기능을 실행한 사용 후기는 아닙니다. 기능의 제공 여부와 화면은 계정·기기·시점에 따라 확인해야 합니다.

## 이 책이 답할 질문

| 독자의 질문 | 읽을 곳 | 직접 확인할 결과 |
| --- | --- | --- |
| Muse에게 처음 무엇을 맡길까? | 01~04장 | 읽기 전용 작은 과제와 완료 기준 |
| 계정 연결과 웹 작업은 어디까지 허용할까? | 05~08장 | 연결 범위, 승인 카드, 외부 서비스 기록 |
| 기억·제안·반복 작업은 어떻게 관리할까? | 09~12장 | 목표와 활동 기록의 구분 |
| 개인 정보와 보안 구조는 무엇을 보장할까? | 13~16장 | 공식 설명, 공개 구현 근거, 남은 불확실성 |
| 실패했거나 제품이 바뀌면 어떻게 할까? | 17~19장 | 복구 순서와 갱신 확인표 |

이 책은 [피클 매뉴얼](https://wikidocs.net/book/21970)과 같은 깊이를 목표로 하지만, 제품의 실제 기능을 시험한 결과와 회사가 설명한 기능을 섞어 쓰지 않습니다. 12월 15일 카카오페이 제휴 발표의 적용 예정 상태, 12월 18일 Interests Connector 발표와 12월 22일 이후 가입자 설정도 본문에서 각각 시점과 조건을 붙여 다룹니다. [공식 출처 대장](docs/SOURCE_LEDGER.md)을 함께 읽으세요.

[들어가며](pages/00.md) · [목차](TOC.md) · [시리즈 길잡이](SERIES.md) · [이미지 대장](docs/IMAGE_LEDGER.md)

## 함께 읽는 개인 AI 에이전트 시리즈

같은 일을 여러 제품에 작은 단계로 맡겨 보고 실행 환경과 승인, 완료 증거를 비교할 수 있습니다.

| 책 | 다음에 살펴볼 내용 |
| --- | --- |
| [처음 쓰는 피클 AI](https://wikidocs.net/book/21970) | 웹·전화 위임, 작업 카드, Vault와 접근 기록 |
| [처음 만나는 Claude Duet](https://wikidocs.net/book/22855) | 업무 브리핑, Tasks, 루틴, 연결 앱 및 클라우드 컴퓨터 |
| [처음 만나는 네이버 버드(Bird)](https://wikidocs.net/book/22856) | 네이버 서비스 API, 생활·매장 관리 및 최종 승인 |

[네 권의 시리즈 길잡이](https://github.com/hae02y/muse-ai-manual/blob/main/SERIES.md)에서 공통 실습과 선택 기준을 살펴보세요. [처음 만나는 하네스](https://wikidocs.net/book/21451)와 [처음 만나는 MCP](https://wikidocs.net/book/21745)도 함께 읽을 수 있습니다.

## 독자 오픈채팅방

[카카오톡 오픈채팅방](https://open.kakao.com/o/glN01iXi)에서 책의 예시를 자기 상황에 맞게 바꾸어 이야기할 수 있습니다. 이 방은 Meta의 공식 고객지원이 아닙니다. 비밀번호·인증번호·카드 정보·타인의 개인정보를 공유하지 마세요.
