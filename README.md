# 0원 자동 수익화 환율·해외직구 관세 계산기

코드를 수정할 필요 없이 GitHub에 올리기만 하면 매일 오전 9시(한국시간) 자동으로 사이트가 갱신됩니다.

## 3분 만에 바로 가동하는 방법

1. **GitHub 무료 저장소 생성**
   - [github.com](https://github.com) 로그인 → 새 저장소(New repository) 생성
   - 이름: `exchange-auto` (원하는 이름) / 공개 설정: **Public** → **Create repository**

2. **압축 해제 후 파일 업로드**
   - 이 ZIP 파일의 압축을 풉니다. (Windows 탐색기 상단 `보기 > 표시 > 숨긴 항목`을 켜서 `.github` 폴더가 보이는지 확인하세요.)
   - 새 저장소 화면에서 `uploading an existing file` 클릭 → `build_site.py`, `README.md`, `.github` 폴더를 통째로 드래그 후 **Commit changes** 클릭
   - 업로드하는 순간 GitHub Actions가 자동으로 1차 빌드를 시작합니다. (약 20초 뒤 `docs` 폴더 자동 생성)

3. **무료 웹사이트(GitHub Pages) 켜기**
   - 저장소 상단 **Settings → Pages** 이동
   - `Branch`를 `main`, 옆 폴더를 `/docs`로 변경 후 **Save** 클릭
   - 1~2분 뒤 상단에 표시되는 `https://본인아이디.github.io/exchange-auto/` 주소로 접속 확인

## 수익 코드 연결 (코드 수정 없이 설정)

저장소 상단 **Settings → Secrets and variables → Actions → Variables** 탭에서 아래 항목만 추가하면 다음 실행부터 모든 페이지에 자동 반영됩니다.

- `AFFILIATE_URL`: 쿠팡 파트너스·알리·트립닷컴 등 본인 제휴 링크 (즉시 사용 가능)
- `AFFILIATE_TITLE`: 버튼 문구 (예: `해외직구 필수품 최저가 보기`)
- `ADSENSE_CLIENT_ID`: 구글 애드센스 승인 후 `ca-pub-...` 입력
- `ADSENSE_SLOT_ID`: 애드센스 광고 슬롯 번호 입력
