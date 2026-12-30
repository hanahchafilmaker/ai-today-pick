# 오늘 뭐 하지 — AI가 정해줌

AI 서비스 6곳이 추천한 브랜드 순위(출처: GenRank.com)로 "뭐 먹지, 카페 어디 가지,
오늘 뭐 보지" 같은 고민을 1위로 바로 정해 주는 결정 앱입니다.
"하루 통째로 정하기" 모드에서는 아침 카페부터 밤 마무리까지 하루 코스를 짜 줍니다.
GenRank 공모전 개발 트랙 제출작입니다.

## 실행 방법

- 로컬: 이 폴더에서 `python3 -m http.server 8765`를 실행하고
  `http://127.0.0.1:8765/index.html`을 엽니다.
- `index.html` 파일을 직접 열어도 내장 데이터로 동작합니다.
- 배포는 정적 호스팅(GitHub Pages, Cloudflare Pages 등)에 이 폴더를 그대로 올리면 됩니다.
  배포본은 `data.json`을 먼저 읽고, 없으면 내장 데이터로 동작합니다.

## 데이터 갱신 방법

순위는 GenRank.com API v2의 실제 데이터입니다. 측정 주는 일요일 시작이며,
새 주 측정이 나오면 아래 스크립트로 갱신합니다.

```sh
python3 ~/workspace/genrank-contest/app/scripts/refresh_data.py
```

- API 키는 브라우저와 저장소에 넣지 않습니다. 키는 Muse Secure Vault의
  `custom.genrank` 연결에 있고, 스크립트는 surrogate만 붙입니다.
- 스크립트는 `data.json`을 쓰고 `index.html`의 내장 데이터 블록을 함께 갱신합니다.
- 갱신 후 배포본을 다시 올리면 됩니다.

## 쓴 GenRank.com API 경로

- `GET /api/v2/categories?language=ko&limit=1000` — 카테고리 키 찾기
- `GET /api/v2/categories/{key}/rankings?language=ko&limit=3` — 카테고리별 1~3위와 측정 주

쓰는 카테고리 9개: 카페 및 베이커리(places-cafes), 외식 프랜차이즈(services-restaurant-brands),
사교 활동(activities-social), 라이프 이벤트 및 경험(events-life),
편의점(services-retail-convenience), K-드라마(content-tv-kdramas),
애니메이션 시리즈(content-tv-anime), 수면 용품(products-health-sleep),
사우나 및 목욕 시설(places-bathhouses).

## 동작

### 바로 정하기 (첫 화면)

1. 고민을 누릅니다: 뭐 먹지 / 카페 어디 가지 / 오늘 뭐 보지 / 애니 뭐 보지 /
   주말에 뭐 하지 / 짜릿한 거 없을까 / 편의점 뭐 사지 / 푹 쉬고 싶어.
2. 해당 카테고리 AI 추천 1위가 바로 정해집니다. 2·3위로 교체할 수 있고,
   "다른 걸로 정해줘"로 상위 3위 안에서 다시 뽑을 수 있습니다.
3. 결과 텍스트를 복사해 공유할 수 있습니다.

### 하루 통째로 정하기

1. 누구와 보내는 하루인지(데이트/혼자/친구들과/가족과), 기분(느긋하게/신나게/집에서), 지갑 사정을 고릅니다.
2. 다섯 칸(아침 카페 → 점심 → 오후 활동 → 저녁 간식 → 밤 마무리) 코스가 티켓 형태로 생성됩니다.
3. 각 칸은 카테고리 2·3위 브랜드로 바꿀 수 있고, "순위 보기" 링크가
   GenRank 브랜드 페이지(`https://www.genrank.com/ko-kr/e/{slug}`)로,
   카테고리 이름 링크가 카테고리 페이지(`https://www.genrank.com/ko-kr/c/{slug}`)로 이어집니다.
   slug는 API 응답의 실제 값입니다.
4. 다시 뽑으면 상위 3위 안에서 조합이 섞입니다.
5. 공유 카드(PNG)를 저장하고 코스 텍스트를 복사할 수 있습니다.

## 표기

- 화면과 공유 카드에 "출처: GenRank.com"과 측정 주를 표기합니다.
- 순위는 AI 추천 언급 기준이며 품질·판매 순위가 아니라고 명시합니다.
