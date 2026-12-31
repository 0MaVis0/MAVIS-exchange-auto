import datetime
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

# =========================================================
# 1. 자동 설정 영역 (별도 수정 없이 GitHub에 올리면 자동 감지됨)
# =========================================================
def detect_site_url() -> str:
    custom = os.environ.get("SITE_URL", "").strip()
    if custom:
        return custom.rstrip("/")
    gh_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if "/" in gh_repo:
        owner, repo = gh_repo.split("/", 1)
        if repo.lower() == f"{owner.lower()}.github.io":
            return f"https://{owner}.github.io"
        return f"https://{owner}.github.io/{repo}"
    return "https://your-github-id.github.io/exchange-auto"


SITE_URL = detect_site_url()
SITE_NAME = os.environ.get("SITE_NAME", "오늘의 환율 · 해외직구 관세 계산기")

# [수익화 1] 구글 애드센스 (GitHub Variables 또는 아래 직접 입력)
ADSENSE_CLIENT_ID = os.environ.get("ADSENSE_CLIENT_ID", "").strip()
ADSENSE_SLOT_ID = os.environ.get("ADSENSE_SLOT_ID", "").strip()

# [수익화 2] 제휴 마케팅 (쿠팡 파트너스, 알리, 트립닷컴 등 무료 가입 후 링크만 입력)
AFFILIATE_URL = os.environ.get("AFFILIATE_URL", "").strip()
AFFILIATE_TITLE = os.environ.get("AFFILIATE_TITLE", "해외직구·여행 필수품 특가 확인하기").strip()
ENABLE_AFFILIATE = bool(AFFILIATE_URL)

# 경로 및 공개 API 설정
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "rates_history.json"
DOCS_DIR = BASE_DIR / "docs"
POSTS_DIR = DOCS_DIR / "posts"
RATE_API_URL = "https://open.er-api.com/v6/latest/USD"
KST = datetime.timezone(datetime.timedelta(hours=9))


# =========================================================
# 2. 데이터 수집 및 JSON 누적 관리
# =========================================================
def fetch_public_rates() -> dict:
    req = urllib.request.Request(
        RATE_API_URL,
        headers={"User-Agent": "ZeroCostAutoSite/1.0"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if data.get("result") != "success":
        raise RuntimeError("공개 환율 API 응답 오류")

    rates = data["rates"]
    krw = float(rates["KRW"])
    return {
        "usd_krw": round(krw, 2),
        "jpy100_krw": round((krw / float(rates["JPY"])) * 100, 2),
        "eur_krw": round(krw / float(rates["EUR"]), 2),
        "cny_krw": round(krw / float(rates["CNY"]), 2),
        "updated_utc": data.get("time_last_update_utc", ""),
    }


def load_history() -> dict:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return {}


def save_history(history: dict) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(history, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )


def format_diff(current: float, previous: float | None) -> str:
    if previous is None:
        return "<span class='muted'>첫 기록</span>"
    diff = round(current - previous, 2)
    pct = round((diff / previous) * 100, 2) if previous else 0.0
    if diff > 0:
        return f"<span class='up'>▲ {diff:,.2f}원 (+{pct:.2f}%)</span>"
    if diff < 0:
        return f"<span class='down'>▼ {abs(diff):,.2f}원 ({pct:.2f}%)</span>"
    return "<span class='muted'>보합 (0.00원)</span>"


# =========================================================
# 3. 공통 수익화 블록 및 스타일
# =========================================================
COMMON_CSS = """
:root { --bg:#f5f7fb; --card:#ffffff; --text:#1e293b; --muted:#64748b; --primary:#2563eb; --border:#e2e8f0; }
* { box-sizing:border-box; }
body { margin:0; font-family:-apple-system,BlinkMacSystemFont,'Malgun Gothic',sans-serif; background:var(--bg); color:var(--text); line-height:1.65; }
.wrap { max-width:860px; margin:0 auto; padding:24px 16px 48px; }
header { margin-bottom:24px; }
header h1 { margin:0 0 6px; font-size:1.65rem; }
header p { margin:0; color:var(--muted); font-size:0.95rem; }
.card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:20px; margin-bottom:20px; box-shadow:0 2px 8px rgba(15,23,42,0.04); }
.card h2 { margin:0 0 14px; font-size:1.2rem; border-bottom:2px solid #f1f5f9; padding-bottom:8px; }
.grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; }
.rate-box { background:#f8fafc; border:1px solid var(--border); border-radius:10px; padding:14px; }
.rate-box .label { font-size:0.85rem; color:var(--muted); }
.rate-box .val { font-size:1.35rem; font-weight:700; margin:4px 0; }
.up { color:#dc2626; font-size:0.85rem; font-weight:600; }
.down { color:#2563eb; font-size:0.85rem; font-weight:600; }
.muted { color:var(--muted); font-size:0.85rem; }
.calc-row { display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-bottom:12px; }
@media (max-width:600px) { .calc-row { grid-template-columns:1fr; } }
label.field { display:flex; flex-direction:column; font-size:0.85rem; color:var(--muted); gap:6px; }
input, select { padding:10px 12px; border:1px solid #cbd5e1; border-radius:8px; font-size:1rem; background:#fff; }
.result-box { background:#eff6ff; border:1px solid #bfdbfe; border-radius:10px; padding:16px; margin-top:10px; }
.result-main { font-size:1.45rem; font-weight:800; color:#1d4ed8; }
.badge-ok { display:inline-block; background:#dcfce7; color:#166534; padding:4px 10px; border-radius:99px; font-size:0.82rem; font-weight:700; margin-top:8px; }
.badge-warn { display:inline-block; background:#fee2e2; color:#991b1b; padding:4px 10px; border-radius:99px; font-size:0.82rem; font-weight:700; margin-top:8px; }
table { width:100%; border-collapse:collapse; font-size:0.95rem; }
th, td { border:1px solid var(--border); padding:10px; text-align:left; }
th { background:#f8fafc; }
td.num { text-align:right; font-variant-numeric:tabular-nums; }
.ad-slot { margin:20px 0; padding:16px; background:#f8fafc; border:1px dashed #cbd5e1; border-radius:10px; text-align:center; color:var(--muted); font-size:0.85rem; }
.aff-box { margin:20px 0; padding:16px; background:#fffbeb; border:1px solid #fde68a; border-radius:10px; }
.aff-btn { display:inline-block; margin-top:8px; padding:10px 16px; background:#ea580c; color:#fff; text-decoration:none; border-radius:8px; font-weight:700; }
.archive-list { list-style:none; padding:0; margin:0; }
.archive-list li { padding:8px 0; border-bottom:1px solid #f1f5f9; }
.archive-list a { color:var(--primary); text-decoration:none; font-weight:600; }
footer { margin-top:28px; font-size:0.82rem; color:var(--muted); text-align:center; }
"""


def build_adsense_head() -> str:
    if not ADSENSE_CLIENT_ID:
        return ""
    return (
        f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
        f'?client={ADSENSE_CLIENT_ID}" crossorigin="anonymous"></script>'
    )


def build_adsense_slot() -> str:
    if ADSENSE_CLIENT_ID and ADSENSE_SLOT_ID:
        return f"""
        <div style="margin:20px 0; text-align:center;">
          <ins class="adsbygoogle" style="display:block"
               data-ad-client="{ADSENSE_CLIENT_ID}"
               data-ad-slot="{ADSENSE_SLOT_ID}"
               data-ad-format="auto" data-full-width-responsive="true"></ins>
          <script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>
        </div>
        """
    return '<div class="ad-slot">광고 슬롯 영역 (구글 애드센스 승인 후 ID 등록 시 자동 표시)</div>'


def build_affiliate_box() -> str:
    if not ENABLE_AFFILIATE:
        return ""
    return f"""
    <div class="aff-box">
      <strong>추천 쇼핑 정보</strong><br>
      <a class="aff-btn" href="{AFFILIATE_URL}" target="_blank" rel="noopener noreferrer sponsored">{AFFILIATE_TITLE}</a>
      <p style="margin:10px 0 0; font-size:0.78rem; color:#64748b;">
        ※ 이 링크는 제휴 마케팅 활동의 일환으로, 구매 시 일정액의 수수료를 제공받을 수 있습니다.
      </p>
    </div>
    """


# =========================================================
# 4. 페이지 생성 (메인 계산기 + 일일 SEO 아카이브)
# =========================================================
def render_daily_post(date_str: str, rates: dict, prev_rates: dict | None) -> str:
    title = f"[{date_str}] 오늘의 주요 환율(달러·엔화·유로·위안) 및 직구 계산표"
    desc = f"{date_str} 기준 1달러 {rates['usd_krw']:,.2f}원, 100엔 {rates['jpy100_krw']:,.2f}원. 해외직구·여행 환전 계산표."

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} | {SITE_NAME}</title>
  <meta name="description" content="{desc}">
  {build_adsense_head()}
  <style>{COMMON_CSS}</style>
</head>
<body>
  <div class="wrap">
    <p><a href="../index.html" style="color:#2563eb; text-decoration:none;">← 실시간 환율·관세 계산기로 돌아가기</a></p>
    <header>
      <h1>{title}</h1>
      <p>데이터 기준(UTC): {rates['updated_utc']}</p>
    </header>

    {build_adsense_slot()}

    <section class="card">
      <h2>1. 주요 4개국 통화 기준 환율</h2>
      <table>
        <thead>
          <tr><th>통화</th><th>기준 환율</th><th>직전 기록 대비</th></tr>
        </thead>
        <tbody>
          <tr><td>미국 달러 (1 USD)</td><td class="num">{rates['usd_krw']:,.2f} 원</td><td class="num">{format_diff(rates['usd_krw'], prev_rates['usd_krw'] if prev_rates else None)}</td></tr>
          <tr><td>일본 엔화 (100 JPY)</td><td class="num">{rates['jpy100_krw']:,.2f} 원</td><td class="num">{format_diff(rates['jpy100_krw'], prev_rates['jpy100_krw'] if prev_rates else None)}</td></tr>
          <tr><td>유럽 유로 (1 EUR)</td><td class="num">{rates['eur_krw']:,.2f} 원</td><td class="num">{format_diff(rates['eur_krw'], prev_rates['eur_krw'] if prev_rates else None)}</td></tr>
          <tr><td>중국 위안 (1 CNY)</td><td class="num">{rates['cny_krw']:,.2f} 원</td><td class="num">{format_diff(rates['cny_krw'], prev_rates['cny_krw'] if prev_rates else None)}</td></tr>
        </tbody>
      </table>
    </section>

    <section class="card">
      <h2>2. 실전 환전·해외직구 기준 금액표</h2>
      <table>
        <thead>
          <tr><th>외화 금액</th><th>원화 환산액</th><th>참고 용도</th></tr>
        </thead>
        <tbody>
          <tr><td>100 USD</td><td class="num"><strong>{rates['usd_krw'] * 100:,.0f} 원</strong></td><td>미국 직구 / 구독 결제</td></tr>
          <tr><td>150 USD</td><td class="num"><strong>{rates['usd_krw'] * 150:,.0f} 원</strong></td><td>일반 해외직구 면세 기준선</td></tr>
          <tr><td>10,000 JPY</td><td class="num"><strong>{rates['jpy100_krw'] * 100:,.0f} 원</strong></td><td>일본 여행 1일 경비 기준</td></tr>
          <tr><td>100 EUR</td><td class="num"><strong>{rates['eur_krw'] * 100:,.0f} 원</strong></td><td>유럽 직구 / 여행 결제</td></tr>
          <tr><td>500 CNY</td><td class="num"><strong>{rates['cny_krw'] * 500:,.0f} 원</strong></td><td>중국 직구 소액 기준</td></tr>
        </tbody>
      </table>
    </section>

    {build_affiliate_box()}
    {build_adsense_slot()}

    <footer>
      출처: ExchangeRate-API 공개 기준율 | 정보 제공 목적이며 실제 환전·결제 시 금융사 고시 환율 및 수수료를 확인하세요.
    </footer>
  </div>
</body>
</html>
"""


def render_index(latest_date: str, history: dict) -> str:
    sorted_dates = sorted(history.keys(), reverse=True)
    rates = history[latest_date]
    prev_rates = history[sorted_dates[1]] if len(sorted_dates) > 1 else None

    recent_links = "\n".join(
        f'<li><a href="./posts/{d}.html">[{d}] 달러 {history[d]["usd_krw"]:,.2f}원 · 100엔 {history[d]["jpy100_krw"]:,.2f}원 리포트</a></li>'
        for d in sorted_dates[:14]
    )

    calc_script = """
    <script>
      const RATES = __RATES_JSON__;
      function recalc() {
        const amount = parseFloat(document.getElementById('amount').value) || 0;
        const cur = document.getElementById('currency').value;
        const feePct = parseFloat(document.getElementById('fee').value) || 0;

        let unitKrw = RATES.usd_krw;
        if (cur === 'JPY') unitKrw = RATES.jpy100_krw / 100;
        if (cur === 'EUR') unitKrw = RATES.eur_krw;
        if (cur === 'CNY') unitKrw = RATES.cny_krw;

        const baseKrw = amount * unitKrw;
        const totalKrw = baseKrw * (1 + feePct / 100);
        const usdEq = baseKrw / RATES.usd_krw;

        document.getElementById('resTotal').textContent = Math.round(totalKrw).toLocaleString('ko-KR') + ' 원';
        document.getElementById('resSub').textContent =
          '기준 환산 ' + Math.round(baseKrw).toLocaleString('ko-KR') + '원 + 카드/환전 수수료 약 ' +
          Math.round(totalKrw - baseKrw).toLocaleString('ko-KR') + '원 (약 $' + usdEq.toFixed(1) + ' USD)';

        const badge = document.getElementById('dutyBadge');
        if (usdEq <= 150) {
          badge.className = 'badge-ok';
          badge.textContent = '해외직구 일반 면세 한도(150달러) 이내';
        } else if (usdEq <= 200) {
          badge.className = 'badge-warn';
          badge.textContent = '미국 목록통관(200달러)만 면세 / 기타 국가 관부가세 대상';
        } else {
          badge.className = 'badge-warn';
          badge.textContent = '관부가세 과세 대상 (200달러 초과)';
        }
      }
      ['amount', 'currency', 'fee'].forEach(id => {
        document.getElementById(id).addEventListener('input', recalc);
        document.getElementById(id).addEventListener('change', recalc);
      });
      recalc();
    </script>
    """.replace("__RATES_JSON__", json.dumps(rates))

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{SITE_NAME} ({latest_date} 자동 업데이트)</title>
  <meta name="description" content="매일 자동 갱신되는 달러, 엔화, 유로, 위안 실시간 환율 계산기 및 해외직구 관부가세 면세 한도 자동 판독기.">
  {build_adsense_head()}
  <style>{COMMON_CSS}</style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>{SITE_NAME}</h1>
      <p>최근 자동 업데이트: <strong>{latest_date}</strong> (매일 오전 9시 자동 갱신)</p>
    </header>

    <section class="card">
      <h2>실시간 해외결제 · 직구 관세 계산기</h2>
      <div class="calc-row">
        <label class="field">결제 금액
          <input id="amount" type="number" value="100" min="0" step="any">
        </label>
        <label class="field">통화 선택
          <select id="currency">
            <option value="USD">미국 달러 (USD)</option>
            <option value="JPY">일본 엔화 (JPY)</option>
            <option value="EUR">유럽 유로 (EUR)</option>
            <option value="CNY">중국 위안 (CNY)</option>
          </select>
        </label>
        <label class="field">해외결제 수수료 (%)
          <input id="fee" type="number" value="1.2" min="0" max="10" step="0.1">
        </label>
      </div>
      <div class="result-box">
        <div class="muted">예상 원화 청구 금액</div>
        <div id="resTotal" class="result-main">-</div>
        <div id="resSub" class="muted" style="margin-top:4px;"></div>
        <div id="dutyBadge" class="badge-ok"></div>
      </div>
    </section>

    {build_adsense_slot()}

    <section class="card">
      <h2>오늘의 주요 4개국 환율 ({latest_date})</h2>
      <div class="grid">
        <div class="rate-box">
          <div class="label">미국 달러 (1 USD)</div>
          <div class="val">{rates['usd_krw']:,.2f}원</div>
          <div>{format_diff(rates['usd_krw'], prev_rates['usd_krw'] if prev_rates else None)}</div>
        </div>
        <div class="rate-box">
          <div class="label">일본 엔화 (100 JPY)</div>
          <div class="val">{rates['jpy100_krw']:,.2f}원</div>
          <div>{format_diff(rates['jpy100_krw'], prev_rates['jpy100_krw'] if prev_rates else None)}</div>
        </div>
        <div class="rate-box">
          <div class="label">유럽 유로 (1 EUR)</div>
          <div class="val">{rates['eur_krw']:,.2f}원</div>
          <div>{format_diff(rates['eur_krw'], prev_rates['eur_krw'] if prev_rates else None)}</div>
        </div>
        <div class="rate-box">
          <div class="label">중국 위안 (1 CNY)</div>
          <div class="val">{rates['cny_krw']:,.2f}원</div>
          <div>{format_diff(rates['cny_krw'], prev_rates['cny_krw'] if prev_rates else None)}</div>
        </div>
      </div>
    </section>

    {build_affiliate_box()}

    <section class="card">
      <h2>날짜별 환율 리포트 아카이브</h2>
      <ul class="archive-list">
        {recent_links}
      </ul>
    </section>

    {build_adsense_slot()}

    <footer>
      출처: ExchangeRate-API 공개 기준율 ({rates['updated_utc']}) | 실제 은행 환전 및 카드사 청구 환율과 차이가 있을 수 있습니다.
    </footer>
  </div>
  {calc_script}
</body>
</html>
"""


# =========================================================
# 5. 검색엔진 최적화 파일(sitemap, robots, ads.txt) 생성
# =========================================================
def build_seo_files(sorted_dates: list[str]) -> None:
    base = SITE_URL.rstrip("/")
    urls = [f"  <url><loc>{base}/</loc><lastmod>{sorted_dates[0]}</lastmod></url>"]
    for d in sorted_dates:
        urls.append(f"  <url><loc>{base}/posts/{d}.html</loc><lastmod>{d}</lastmod></url>")

    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (DOCS_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    robots = f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n"
    (DOCS_DIR / "robots.txt").write_text(robots, encoding="utf-8")

    if ADSENSE_CLIENT_ID:
        pub_id = ADSENSE_CLIENT_ID.replace("ca-", "")
        ads_txt = f"google.com, {pub_id}, DIRECT, f08c47fec0942fa0\n"
        (DOCS_DIR / "ads.txt").write_text(ads_txt, encoding="utf-8")


# =========================================================
# 6. 메인 빌드 파이프라인
# =========================================================
def main() -> None:
    today_str = datetime.datetime.now(KST).strftime("%Y-%m-%d")
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    POSTS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[1/4] {today_str} 공개 환율 데이터 수집 중...")
    today_rates = fetch_public_rates()

    print("[2/4] 누적 데이터 업데이트 중...")
    history = load_history()
    history[today_str] = today_rates
    save_history(history)

    print("[3/4] 메인 계산기 및 일일 리포트 HTML 생성 중...")
    sorted_dates = sorted(history.keys(), reverse=True)
    for idx, d in enumerate(sorted_dates):
        prev_r = history[sorted_dates[idx + 1]] if idx + 1 < len(sorted_dates) else None
        post_html = render_daily_post(d, history[d], prev_r)
        (POSTS_DIR / f"{d}.html").write_text(post_html, encoding="utf-8")

    index_html = render_index(sorted_dates[0], history)
    (DOCS_DIR / "index.html").write_text(index_html, encoding="utf-8")

    print("[4/4] sitemap.xml · robots.txt 생성 중...")
    build_seo_files(sorted_dates)
    print(f"[완료] SITE_URL={SITE_URL} | 총 {len(sorted_dates)}일치 페이지 빌드 완료")


if __name__ == "__main__":
    main()
