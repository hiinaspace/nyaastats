"""Configuration for ETL pipeline."""

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

from whenever import Instant


@dataclass
class SeasonConfig:
    """Configuration for a specific anime season."""

    name: str
    season: str  # "FALL" or "WINTER" for AniList query
    year: int
    start_date: Instant
    end_date: Instant


_SEASON_NAMES = ["WINTER", "SPRING", "SUMMER", "FALL"]

# First season with complete torrent data
_FIRST_SEASON = (2025, 3)  # (year, 0-based quarter)


def seasons_through(today: date) -> list[SeasonConfig]:
    """Every anime season from Fall 2025 up to the calendar quarter of `today`."""
    seasons = []
    year, quarter = _FIRST_SEASON
    while (year, quarter) <= (today.year, (today.month - 1) // 3):
        next_start = date(year + (quarter == 3), (quarter + 1) % 4 * 3 + 1, 1)
        end = next_start - timedelta(days=1)
        seasons.append(
            SeasonConfig(
                name=f"{_SEASON_NAMES[quarter].title()} {year}",
                season=_SEASON_NAMES[quarter],
                year=year,
                start_date=Instant.from_utc(year, quarter * 3 + 1, 1),
                end_date=Instant.from_utc(end.year, end.month, end.day),
            )
        )
        year, quarter = next_start.year, (next_start.month - 1) // 3
    return seasons


# All seasons to process for MVP
MVP_SEASONS = seasons_through(datetime.now(UTC).date())


# Manual title overrides for fuzzy matching
# Maps normalized torrent title to specific AniList IDs
# Use scripts/anilist_lookup.py to find IDs for new overrides
TITLE_OVERRIDES: dict[str, int] = {
    # Oshi no Ko Season 3 (guessit parses as "Oshi no", correction to "Oshi no ko"
    # doesn't match well enough to "[Oshi no Ko] 3rd Season")
    "oshi no ko": 182587,  # [Oshi no Ko] 3rd Season (Winter 2026)
    # Yuusha Kei ni Shosu - Long subtitle prevents fuzzy match (score 49 < 85)
    "yuushakei ni shosu": 167152,  # Sentenced to Be a Hero (Winter 2026)
    # Spy x Family - "spy x family" scores 73 vs "Spy x Family Season 3" (below 85)
    "spy x family": 177937,  # Spy x Family Season 3 (Fall 2025)
    # Jujutsu Kaisen - "jujutsu kaisen" scores 55 vs long AniList S3 title (below 85)
    "jujutsu kaisen": 172463,  # Jujutsu Kaisen S3: The Culling Game Part 1 (Winter 2026)
    # Jigokuraku S2 - normalized "jigokuraku" doesn't match "Jigokuraku 2nd Season"
    "jigokuraku": 166613,  # Jigokuraku 2nd Season (Winter 2026)
    # Mushoku no Eiyuu - long subtitle on AniList prevents fuzzy match
    "mushoku no eiyuu": 169969,  # Hero Without a Class (Fall 2025)
    # Mikata ga Yowasugite... - extremely long AniList title
    "mikata ga yowasugite hojo mahou": 188487,  # Banished Court Magician (Fall 2025)
    # Akujiki Reijou - extremely long AniList title
    "akujiki reijou to kyouketsu koushaku": 183291,  # Pass the Monster Meat (Fall 2025)
    # Enen no Shouboutai S3 - guessit drops episode number, season=3 episode=null
    "enen no shouboutai": 179062,  # Fire Force S3 Part 2 (Winter 2026)
    # Kaguya-sama - subtitle stripping matches this but override is more reliable
    "kaguyasama wa kokurasetai": 194884,  # Kaguya-sama: Otona e no Kaidan (Fall 2025)
    # Kizoku Tensei - subtitle stripping would help but "Kizoku Tensei" alone is ambiguous
    "kizoku tensei": 185993,  # Noble Reincarnation (Winter 2026)
    # --- Spring 2026 ---
    # Kanteishi (Kari) - guessit drops "(Kari)" leaving bare "Kanteishi"; long AniList title
    "kanteishi": 200769,  # Saikyou no Shokugyou wa... Kanteishi (Kari) (Spring 2026)
    # Honzuki no Gekokujou S4 - short title scores ~65 vs long subtitle-heavy AniList title
    "honzuki no gekokujou": 171110,  # Ascendance of a Bookworm S4 (Spring 2026)
    # Dr. Stone Cour 3 - "dr stone" scores ~35 vs "SCIENCE FUTURE Cour 3" AniList title
    "dr stone": 199221,  # Dr. STONE SCIENCE FUTURE Cour 3 (Spring 2026)
    # Shunkashuutou Daikousha - guessit drops subtitle; English-only title scores 0
    "shunkashuutou daikousha": 190143,  # Agents of the Four Seasons: Dance of Spring (Spring 2026)
    # Dorohedoro S2 - "dorohedoro" scores ~67+10 with season bonus, still below 85
    "dorohedoro": 173172,  # Dorohedoro Season 2 (Spring 2026)
    # Re:Zero S4 - English title "Re:ZERO -Starting Life in Another World- Season 4" scores 0
    "re zero kara hajimeru isekai seikatsu": 189046,  # Re:ZERO Season 4 (Spring 2026)
    # Kirei ni Shite Moraemasu ka - space vs no-space in "Shite moraemasu" may tank score
    "kirei ni shite moraemasu ka": 194028,  # Kirei ni Shitemoraemasu ka. (Winter 2026)
    # --- Winter 2026 ---
    # Vigilante S2 - guessit title "Vigilante" scores ~30 vs full franchise name
    "vigilante": 195322,  # Vigilante: Boku no Hero Academia ILLEGALS 2nd Season (Winter 2026)
    # JoJo Steel Ball Run - guessit gives franchise name "JoJos Bizarre Adventure" (S6 label)
    "jojos bizarre adventure": 190327,  # JoJo no Kimyou na Bouken: Steel Ball Run 1st STAGE (Winter 2026)
    # Golden Kamuy Final - "golden kamuy" scores ~71 vs "Golden Kamuy: Saishuushou"
    "golden kamuy": 166521,  # Golden Kamuy Final Season (Winter 2026)
    # Toumei Otoko - subtitle "Sonouchi Fuufu ni Naru Futari" tanks fuzzy score
    "toumei otoko to ningen onna": 185039,  # Toumei Otoko to Ningen Onna (Winter 2026)
    # MF Ghost S3 - AniList classifies as ONA; "mf ghost" scores ~67 vs "3rd Season" title
    "mf ghost": 185753,  # MF Ghost 3rd Season (Winter 2026)
    # --- Fall 2025 ---
    # Kingdom S6 - "kingdom" alone scores ~52 vs "Kingdom 6th Season"
    "kingdom": 190840,  # Kingdom 6th Season (Fall 2025)
    # Ranma 1/2 S2 - guessit mangles "Ranma 1/2" to bare "Ranma"; 1/2 → "12" after normalize
    "ranma": 185731,  # Ranma 1/2 (2024) 2nd Season (Fall 2025)
}

# Episode-to-season mappings for continuing series with continuous numbering
# Maps normalized title -> list of (min_ep, max_ep, anilist_id) tuples
# Used for shows like "Spy x Family" where ep 38 needs to map to Season 3
EPISODE_SEASON_MAPPINGS: dict[str, list[tuple[int, int, int]]] = {
    "spy x family": [
        # Some release groups use continuous numbering across seasons
        # Only mapping Season 3 (Fall 2025) since earlier seasons aren't tracked
        (26, 50, 177937),  # Season 3 (Fall 2025) - eps 26+ map to S3
    ],
    "jujutsu kaisen": [
        # Continuous numbering across seasons
        # Only mapping Season 3 (Winter 2026) since earlier seasons aren't tracked
        (48, 75, 172463),  # Season 3: The Culling Game Part 1 (Winter 2026)
    ],
}

# Titles to exclude from the unmatched report (normalized).
# These are intentionally untracked — not bugs in matching.
IGNORED_TITLES: set[str] = {
    # Summer 2025 shows — scraper started mid-June so data is incomplete
    "gachiakuta",  # Gachiakuta (Summer 2025, AniList 178025)
    "silent witch",  # Secrets of the Silent Witch (Summer 2025, AniList 179966)
    "secrets of the silent witch",
    # Ongoing long-running series outside tracked seasons
    "one piece",  # ONE PIECE (ongoing since 1999, AniList 21)
}

# --- Movie tracking configuration ---

# Date range for movie tracking (covers entire scraping period)
MOVIE_DATE_RANGE = (Instant.from_utc(2025, 6, 1), MVP_SEASONS[-1].end_date)

# AniList format types to query for movies
MOVIE_FORMATS = ["MOVIE", "ONA", "SPECIAL"]

# Manual title overrides for movie fuzzy matching
# Maps normalized torrent title to AniList ID
MOVIE_TITLE_OVERRIDES: dict[str, int] = {
    # Demon Slayer: Infinity Castle trilogy
    "demon slayer kimetsu no yaiba infinity castle": 178788,  # Kimetsu no Yaiba: Mugen Shiro-hen Movie 1
    "kimetsu no yaiba": 178788,  # Movie releases parsed without "Infinity Castle"
    # Chainsaw Man: Reze Arc movie
    "chainsaw man the movie reze arc": 171627,  # Chainsaw Man Movie: Reze-hen
    "gekijouban chainsaw man reze hen": 171627,
    "chainsaw man movie rezehen": 171627,
    "chainsaw man the movie": 171627,
    # Cosmic Princess Kaguya (ONA format on AniList)
    "cosmic princess kaguya": 201903,
}

# AniList IDs to exclude from movie results.
# These pass the format/episodes filter but aren't standalone movies.
MOVIE_EXCLUDED_IDS: set[int] = {
    191205,  # Okiraku Ryoushu no Tanoshii Ryouchi Bouei — episodic ONA (seasonal anime)
    185993,  # Kizoku Tensei — episodic ONA (tracked in TV pipeline as Winter 2026)
    185753,  # MF Ghost 3rd Season — tracked in TV pipeline via "mf ghost" override (Winter 2026)
    190327,  # JoJo no Kimyou na Bouken: Steel Ball Run 1st STAGE — ONA, tracked in TV pipeline (Winter 2026)
    133007,  # Mahou Shoujo Madoka Magica: Walpurgis no Kaiten — not yet released
    177687,  # Hyakuemu. — episodic ONA (seasonal anime)
}

# Fuzzy matching threshold (0-100)
# This will be tuned during implementation by inspecting match results
FUZZY_MATCH_THRESHOLD = 85

# Post-airing cutoff: track downloads for N weeks after final episode
POST_AIRING_WEEKS = 4

# AniList API configuration
ANILIST_API_URL = "https://graphql.anilist.co"
ANILIST_RATE_LIMIT_PER_MINUTE = 90

# Jikan (unofficial MyAnimeList) API configuration
JIKAN_API_URL = "https://api.jikan.moe/v4"
# Jikan v4 caps: 3 req/s and 60 req/min. Sleep 1s between requests to stay
# comfortably under both limits.
JIKAN_RATE_LIMIT = 1.0  # seconds between requests
# Re-fetch cached external ratings older than this many days.
EXTERNAL_RATING_TTL_DAYS = 7

# Niconico per-episode survey (公式アンケート) data is sourced from the fan-run
# database at nicolive-anime-survey.info, which offers a full CSV export of every
# catalogued broadcast survey (5-point satisfaction scale).
NICONICO_SURVEY_CSV_URL = "https://nicolive-anime-survey.info/index.php?export=all"
# The CSV is one HTTP request for the whole archive; cache it this long between
# downloads (it only grows by a handful of rows per day).
NICONICO_CSV_TTL_DAYS = 1
# Minimum fuzzy score (0-100) for matching a Niconico Japanese title to an AniList
# native title. Japanese strings match near-exactly when they're the same show.
NICONICO_MATCH_THRESHOLD = 90

# AniList season name -> Niconico season-code suffix letter. Niconico codes look
# like "2026B" (year + quarter): A=winter, B=spring, C=summer, D=fall.
NICONICO_SEASON_LETTERS = {
    "WINTER": "A",
    "SPRING": "B",
    "SUMMER": "C",
    "FALL": "D",
}


def niconico_season_code(season: str, year: int) -> str | None:
    """Build the Niconico season code (e.g. "2026B") for an AniList season/year."""
    letter = NICONICO_SEASON_LETTERS.get(season.upper())
    return f"{year}{letter}" if letter else None


# Manual mapping from a Niconico series title to an AniList id, for survey rows
# whose Japanese title doesn't fuzzy-match an AniList native title (mirrors
# TITLE_OVERRIDES). Populated as mismatches are discovered.
NICONICO_TITLE_MAP: dict[str, int] = {
    # AniList uses the original Chinese title for this Japanese-distributed
    # donghua, while the survey DB uses the Japanese title and season number.
    "不死身な僕の日常 シーズン4": 156110,  # Xian Wang De Richang Shenghuo 4
    "盗掘王": 184356,  # Dogul Wang / Tomb Raider King
}
