"""Forward-capture source list (RESEARCH_RULES.md v6 §9; IDs from reports/ledgers/SOURCE_REGISTRY.md).

Each source: src_id, name (file name in the raw store), url (str or callable(now_utc) -> str),
every_min (minimum minutes between checks). Only sources that are free, reachable and allowed
are listed. Parsing is separate: raw capture comes first so no day is lost.
"""
from datetime import datetime

KALSHI = "https://api.elections.kalshi.com/trade-api/v2/markets?status=open&limit=200&series_ticker="


def _treasury(now: datetime) -> str:
    y = now.year
    return ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
            f"{y}/all?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv")


SOURCES = [
    # Central-bank and statistics-office feeds: each item carries its publication time
    dict(src_id="SRC-10", name="fed_press_all.xml", url="https://www.federalreserve.gov/feeds/press_all.xml", every_min=15),
    # Fed events calendar (upcoming speeches with scheduled times, captured BEFORE they happen: forward test of FXI-7,
    # Review 2 step 1) and the after-the-fact speech/testimony indexes (what actually took place)
    dict(src_id="SRC-10", name="fed_calendar.json", url="https://www.federalreserve.gov/json/calendar.json", every_min=60),
    dict(src_id="SRC-10", name="fed_speech_index.json", url="https://www.federalreserve.gov/json/ne-speeches.json", every_min=360),
    dict(src_id="SRC-10", name="fed_testimony_index.json", url="https://www.federalreserve.gov/json/ne-testimony.json", every_min=360),
    # upcoming-event schedules for the daily risk calendar (Review 3 step 2): ECB Board weekly schedule (times CET),
    # FRED release calendars (upcoming US release dates with times, US Central), GDT auction calendar (12:00 UTC)
    dict(src_id="SRC-26", name="ecb_weekly_schedule.html", url="https://www.ecb.europa.eu/press/calendars/weekly/html/index.en.html", every_min=360),
    dict(src_id="SRC-58", name="gdt_calendar.html", url="https://www.globaldairytrade.info/en/gdt-events/calendar?hsLang=en", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_cpi.html", url=lambda now, r=10: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_employment.html", url=lambda now, r=50: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_ppi.html", url=lambda now, r=46: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_retail.html", url=lambda now, r=9: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_gdp.html", url=lambda now, r=53: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_pce.html", url=lambda now, r=54: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_jolts.html", url=lambda now, r=192: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_adp.html", url=lambda now, r=194: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_newhome.html", url=lambda now, r=97: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-9", name="fred_release_calendar_philly.html", url=lambda now, r=351: f"https://fred.stlouisfed.org/releases/calendar?rid={r}&y={now.year}", every_min=1440),
    dict(src_id="SRC-26", name="ecb_press.xml", url="https://www.ecb.europa.eu/rss/press.html", every_min=15),
    dict(src_id="SRC-41", name="boe_news.xml", url="https://www.bankofengland.co.uk/rss/news", every_min=15),
    dict(src_id="SRC-53", name="boc_press.xml", url="https://www.bankofcanada.ca/content_type/press-releases/feed/", every_min=15),
    dict(src_id="SRC-34", name="boj_whatsnew.xml", url="https://www.boj.or.jp/en/rss/whatsnew.xml", every_min=15),
    dict(src_id="SRC-50", name="snb_pressrel.xml", url="https://www.snb.ch/public/en/rss/pressrel", every_min=15),
    dict(src_id="SRC-40", name="ons_releasecalendar.xml", url="https://www.ons.gov.uk/releasecalendar?rss", every_min=60),
    dict(src_id="SRC-20", name="eurostat_euro_indicators.html", url="https://ec.europa.eu/eurostat/news/euro-indicators", every_min=60),
    dict(src_id="SRC-52", name="statcan_daily_index.html", url="https://www150.statcan.gc.ca/n1/dai-quo/index-eng.htm", every_min=60),
    dict(src_id="SRC-30", name="statjp_cpi_index.html", url="https://www.stat.go.jp/english/data/cpi/index.htm", every_min=360),
    dict(src_id="SRC-58", name="gdt_results.html", url="https://www.globaldairytrade.info/en/product-results/", every_min=360),
    # Nowcasts (each update is a vintage)
    dict(src_id="SRC-4", name="cleveland_nowcast_month.json", url="https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_month.json", every_min=60),
    dict(src_id="SRC-4", name="cleveland_nowcast_quarter.json", url="https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_quarter.json", every_min=60),
    dict(src_id="SRC-5", name="gdpnow_tracking.xlsx", url="https://www.atlantafed.org/-/media/Project/Atlanta/FRBA/Documents/research-and-data/data/gdpnow/GDPTrackingModelDataAndForecasts.xlsx", every_min=180),
    # Market-implied expectations (prediction markets: prices only exist at the moment they are captured)
    dict(src_id="SRC-62", name="kalshi_cpi.json", url=KALSHI + "KXCPI", every_min=15),
    dict(src_id="SRC-62", name="kalshi_fed.json", url=KALSHI + "KXFED", every_min=15),
    dict(src_id="SRC-62", name="kalshi_payrolls.json", url=KALSHI + "KXPAYROLLS", every_min=15),
    # Official data files
    dict(src_id="SRC-31", name="mof_interventions.csv", url="https://www.mof.go.jp/english/policy/international_policy/reference/feio/foreign_exchange_intervention_operations.csv", every_min=720),
    dict(src_id="SRC-12", name="treasury_yield_curve.csv", url=_treasury, every_min=360),
    dict(src_id="SRC-2", name="fred_icsa.csv", url="https://fred.stlouisfed.org/graph/fredgraph.csv?id=ICSA", every_min=360),
    dict(src_id="SRC-1", name="fred_payems.csv", url="https://fred.stlouisfed.org/graph/fredgraph.csv?id=PAYEMS", every_min=360),
    dict(src_id="SRC-3", name="fred_cpiaucsl.csv", url="https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL", every_min=360),
]
