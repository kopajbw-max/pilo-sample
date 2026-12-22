# 필로 PILO · 홈페이지 시안 (pilo-sample)

- 배포 주소: https://kopajbw-max.github.io/pilo-sample/
- 대외 표기: 으노 스튜디오 (실명 없음)
- 대상: 김포·검단·인천·경기 · 맞춤가구·싱크대

## 업체 확인 정보 (공개 출처)

| 항목 | 내용 |
|---|---|
| 카카오톡 채널 | https://pf.kakao.com/_qyYcn (공식 채널, 친구 33 · 카테고리 인테리어 · 운영 09:00~18:00) |
| 블로그 | https://pilo-furniture.tistory.com (티스토리 · 홈페이지 없음) |
| 연락처·기타 | 전화 010-5733-5335 · 이메일 pilo90@naver.com · 주소 경기 김포시 대곶면 대곶남로107번길 114-119 |
| 최근 활동 | 블로그 최신 2026.12.14 · 12.07 (검단 완정로 상가주택 다용도실·붙박이장·신발장) · 2026.09 김포 북변동 대림아파트·검단 불로동 연진아파트 · 2026.04 김포 통진읍 주택 · 2026.02 김포 프라임빌 |

## 시안 구성

- 첫 화면(Above the fold): 라벨 1개 + 2줄 제목 + 1~2줄 설명 + CTA 버튼 2개(견적 요청서 쓰기 / 카카오톡 상담) + 기울기 0° 실사 사진 1장 (데스크톱 1280×900 · 모바일 390×844 모두 스크롤 없이)
- 본문: 시공 사례 5건 + 자재 4종 + 진행 공정 5단계
- 견적 요청서: 칩 선택·입력 → 실시간 미리보기 → [견적 요청서 정리하기] → 모달 [카카오톡 채널 열기] [문자로 보내기 sms:…] [내용 복사] [전화로 문의]
- 모든 전화번호는 휴대폰(010)이라 문자 앱으로 바로 전달됩니다. (유선번호만 있는 경우 안내 문구를 넣는 규칙은 해당 없음)

## 디자인 토큰

- 색: 흰색 #FFFFFF · 옅은 블루그레이 #F2F5F9 · 잉크 네이비 #14203A · 보조 #4C5870 · 선 #DCE2EC/#BFC9D9 · 포인트 딥 네이비 #1E2A44 (진함 #141D30 · 옅은 면 #E9EEF5), 오크 #B07A3F는 규칙선에 소량
- 글자: 제목 Gothic A1 700·800 / 본문 Pretendard 400·500·700 · 로컬 woff2 서브셋, 외부 요청 0
- 사진: 필로 티스토리 블로그 시공 사진(실사, 기울기 0°, 자체 'Pilo' 워터마크 유지). 김포 북변동 대림아파트, 김포 통진읍, 검단 구축 24평, 김포 프라임빌, 검단 불로동 연진아파트
- 사례: 김포 북변동 대림아파트(2026.09) / 김포 통진읍 주택(2026.04) / 검단 구축 24평(2025.12) / 김포 프라임빌(2026.02) / 검단 불로동 연진아파트(2026.09)
- 금지 규칙 준수: 장식·손글씨 폰트 없음, 모눈종이·기울어진 사진·테이프·점선 스티커·일러스트 없음, 그림자 없음, 반경 2~3등급.

## 검수 결과 (로컬 http 서버 + Playwright)

- `scrollWidth == innerWidth`: 320 / 360 / 390 / 430 / 768 / 900 / 1024 / 1280px 모두 OK
- above-the-fold (모바일 390×844 · 데스크톱 1280×900): h1 2줄, 라벨·설명·CTA 2개·사진 모두 화면 안 OK
- 외부 요청 0건, 콘솔 오류 0건
- 로컬 woff2 로드 확인
- 빈 제출 시 필수 항목 오류 메시지 표시, 정상 입력 시 미리보기·모달·sms 링크·복사 동작 확인
- 스크린샷: `screens/mobile-top.png`, `screens/mobile-full.png`, `screens/desktop-top.png`, `screens/desktop-full.png`, `screens/mobile-modal.png`, `screens/live-desktop-top.png`, `screens/live-mobile-top.png`

## 파일

- `index.html` (단일 페이지, CSS·JS 인라인)
- `img/` 실사 사진 + `img/og.jpg` (1200×630)
- `fonts/` 서브셋 woff2
- `.build/ttf/` 원본 폰트, `.build/build_fonts.py` 폰트 서브셋, `.build/make_og.py` OG 생성
- `screenshot.py` Playwright 검수·캡처
- `outreach-dm.md` 발송용 멘트 시안 A·B·C (수정 전 상태)

## 다시 빌드

```bash
python3 .build/build_fonts.py   # index.html 문자 기준 woff2 서브셋
python3 .build/make_og.py       # img/og.jpg
python3 screenshot.py           # overflow·fold·폼·모달 검사 + screens/ 캡처
```
